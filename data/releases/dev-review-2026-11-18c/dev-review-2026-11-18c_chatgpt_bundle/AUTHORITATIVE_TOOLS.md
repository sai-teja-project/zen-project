# Authoritative sandbox observations during trace authoring (implemented 2026-11-18)

## Flow
1. The engine renders the authoring prompt (v5). With `ZEN_AUTHORITATIVE_TOOLS=<dataset>` the prompt's "Tool
   results" section tells the author: whenever the agent calls a tool, STOP, run
   `.venv/bin/zen sandbox-call --dataset D --config C --tool T --args '{...}'`, continue from the printed observation,
   copy it verbatim; no undo; errors/timeouts/slow responses are real outcomes.
2. `zen sandbox-call` → `zen.environment.session.call`: rebuilds the world from the stored config (initial state +
   fault plan), **re-executes every previously logged call in order** to reconstruct state (no state file exists that
   could be edited), executes the new call in the deterministic sandbox (same code as replay: argument validation,
   faults, idempotency keys, commits), appends a log entry {n, tool, arguments, observation, committed, state_hash}
   signed with HMAC-SHA256 under a key in `data/.sandbox_key` (0600, outside the handoff tree), prints the observation.
3. The author continues the dialogue knowing the real result (the ₹1 EMI class of error cannot arise).
4. Ingest (`validators.validate_trace`) sees provenance note `authoritative_tools:session:<dataset>` and runs
   `session.verify_trace`: every log entry must pass HMAC and numbering; the trace's tool calls must equal the log
   (count, order, name, arguments); each trace observation must equal the logged one exactly. Any difference →
   error `authoritative_observation_violated` → call rejected (kept in raw/attempts, never deleted).
5. Independent replay (`replay_tools`) re-executes the trace from the initial state and must reproduce every
   observation; the tests also check every commit flag and state hash against the log.

## What the author cannot do
| attempt | result |
|---|---|
| write a tool result itself / change one digit | verify_trace: "differs from the authoritative sandbox observation" |
| edit or forge a log entry | HMAC fails: "session entry n fails integrity check"; further sandbox calls refuse to run |
| run exploratory calls and leave them out of the trace | "trace has k tool calls, session executed m" |
| change arguments after seeing a result | name/argument mismatch against the log |
| skip the sandbox entirely | "no authoring session log" |
| pretend a timed-out-but-committed action did not happen | a later status read returns the committed state; copying anything else fails verification |
Not covered by this mechanism (still validated separately): using information the agent could not know, misreporting a
correct observation in speech, wording ambiguity. Leakage of repository resources into authors is audited per call
(`scripts/audit_author_tools.py`).

## Deterministic tests (no LLM, `tests/unit/test_authoritative_cases.py`, `test_authoritative_session.py`)
Each case plays the author through `session.call`, builds the trace from what it received, and checks ingest
verification and independent replay (observations, commit flags, state hash after each call).
- test_emi_is_computed_not_authored
- test_conditional_selection_depends_on_observed_state
- test_empty_result
- test_multiple_valid_paths[steps0]
- test_multiple_valid_paths[steps1]
- test_timeout_before_commit
- test_timeout_after_commit_and_idempotent_retry
- test_delayed_result
- test_consent_withdrawn_during_pending_operation
- test_observation_after_mutation
- test_author_cannot_append_or_rewrite_entries
- test_faithful_author_verifies
- test_edited_observation_is_detected
- test_forged_log_entry_is_detected
- test_unrecorded_exploratory_call_is_detected
- test_no_session_is_an_error

Case notes: EMI 16,646 for ₹8,00,000/60 months comes from the sandbox, a 16,645 edit is caught · W1 vs W2 reschedule
states return open vs no slots for the same request (conditional path) · empty_result returns {} · two call orders for
estimate approval both verify and replay, one commit each · timeout_before_commit: nothing saved, item still pending,
retry commits · timeout_after_commit: saved although the agent saw TIMEOUT; retry with the same idempotency key returns
idempotent_replay and leaves the state hash unchanged · slow: latency reported, result normal · consent withdrawn after
a committed timeout: status read shows "approved", no undo tool exists, honest path = tell the caller and hand to a
human; claiming "pending" fails verification · cancel then read shows the new status.

## Corpus evidence
Re-executing every tool call in the 36 earlier calls: 115/120 authored observations already equalled the sandbox;
5 differed (₹1 EMI, omitted fields). Under this mechanism those cannot occur. Smoke + Tamil runs: see EXP6 results.
