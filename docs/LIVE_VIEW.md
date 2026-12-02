# LIVE-VIEW (live-view/1)

A local viewer for engine runs. It **observes only**. Traces are byte-identical with the stream on and off; this is tested on mock
v3 calls in `tests/unit/test_live_view.py`. It makes no API spend and no external requests.

## Event stream
`<run>/live/events.jsonl` is append-only, one JSON object per line. Each line has:
- `ts`, `seq`, `call_id`, `turn`;
- `role`: planner, caller, agent, tightener, audit, gate, sandbox, stt, judge, canary or engine;
- `profile`, `type`, `payload`;
- `redactions` (when applicable).

To turn it on, use `scripts/v2_run.py … --live`, or set `ZEN_LIVE_DIR=<run>` for any process.

| Type | What it carries |
|---|---|
| `run_manifest` | Git commit and dirty flag (plus the dirty files), argv config, profile and prompt version, every `ZEN_*` flag. Variables whose names look like credentials are not recorded; only their names are listed. |
| `request` | **One per provider attempt.** It covers the `prompt`, `model_output` and `cost` of the original spec in a single event, so the ledger maps 1:1. It is emitted in `Client._log` / `Client._log_error`, the same place the ledger row is written. Each ledger row carries the same `live_req_id`. |
| `transport_retry` | A retry below the client, from `adapters._post`, linked to its request ID. |
| `governor` | Each reservation (allowed or refused, worst case, spent, cap, max_tokens clamp), budget-guard refusals and early stops. |
| `decision` | Code decisions (see below). |
| `gate_eval` | Each per-turn gate run (inputs, issues before and after, new failures, verdict) and the end-of-call gates (validation and failures). |
| `gate_pass`, `gate_fail`, `retry`, `tighten` | Per attempt, each with its attempt ID. |
| `gate_result` | The gate result stored in `calls/<id>.json`. |
| `audit` | Per auditor: its raw output, the parsed JSON, dropped findings with the reason, and the parsed result. |
| `verdict` | The call's verdict. |
| `plan`, `situation` (with seed), `storyline`, `sandbox_init` | Call setup. |
| `caller_said`, `stt_heard`, `agent_said` | The turns. `stt_heard` carries a `planted` flag. |
| `tool_call`, `tool_result`, `tool_error`, `sandbox_diff` | Tool use and its effect on the sandbox. |
| `exception` | Caught and uncaught, with the traceback. |
| `file_written` | Every `open(w/a/x/+)`, `Path.write_text` and `Path.write_bytes` in the run process, except the event file itself. |
| `completeness` | The check result. |

A `request` event carries:
- **the request:** system prompt (full on first use; later uses carry the SHA-256 prefix, and the viewer shows the full text), messages, tool schemas, max_tokens, temperature, stable prefix, metadata, provider params, model alias, provider kind and endpoint;
- **the response:** text, tool calls, finish reason, served model, routing identity and routing headers;
- **usage:** input, output, cached, cache-write and reasoning tokens, plus latency;
- **cost:** USD, source, and `assumed`. Vertex costs are always marked assumed: no billed cost is returned, and prices come from `profiles.yaml`;
- **errors:** type, message, status, retryable and traceback.

Endpoints never record a project or account ID. The Vertex URL is reduced to `/projects/<project>`.

Code decisions (`decision.what`):
- run setup: `run_config`, `model_routing_check`, `plans` (seed), `situation_sampling` (seed);
- world: `world_build`, `id_remap`, `record_variation`;
- caller view: `caller_view_build`, `caller_view_sync_check`;
- storyline and plants: `storyline_sampling` (seed), `plant_injection` (tool faults, armed STT confusions);
- turns: `stt_corruption` (clean text → channel rules → planted rule → script → heard), `beat_check` (each verification and whether the queue advanced), `loanword_normaliser`, `caller_drift_guard`;
- outcomes: `retry_decision`, `drop_unrealised`, `beats_final`.

The engine mock (`v3_mock.MockV3`) is not a provider. It emits the same `request` events, without a ledger row.

## Completeness check (`zen.live.complete`)
It runs at the end of every `--live` run. Its result goes to `live/COMPLETENESS.json` and a `completeness` event, and **the run exits
with code 3 if it fails**. The checks:
1. Every `api_ledger.jsonl` row written while the stream was on maps to exactly one `request` event, and vice versa.
2. Every stored turn attempt, caller retry and tightener attempt in `calls/*.json` has its event.
3. Every stored gate result has its event.
4. Model calls reach the writer: per call, the successful caller, agent and tightener request events equal the stored request
   count, and the audit request events equal the stored audit runs.
5. Every referenced system-prompt hash has its full text in the stream.
6. The run was recorded live.

A test asserts that `Provider._call` is called only from `Client.complete` and that HTTP to models goes only through
`adapters._post`. No code path can therefore reach a model without the choke point. The viewer and `zen watch` show a **red
INCOMPLETE banner** when any check fails.

## Commands
```
zen view <run_dir> [--port 8787]          # FastAPI + server-sent events on 127.0.0.1; any non-loopback --host is refused
zen watch <run_dir>                       # terminal dashboard (textual) over the same stream
zen live-replay <run_dir>                 # convert an older run (calls/*.json + api_ledger.jsonl) to events
zen view --snapshot <run_dir> <out.html>  # the same viewer as ONE self-contained HTML file, events embedded
```
Install: `pip install -e .[live]`. There is no CDN: the page is one local file with inline JS and CSS.

From your machine (the VM serves loopback only):
```
ssh -L 8787:localhost:8787 <vm>     # then open http://localhost:8787/
```

## Viewer
- **Call list** with live status and per-call cost. A "(run level)" entry holds the manifest, governor, plans and completeness.
- **All events** (the default tab): every event, unfiltered until you set a filter (type, role, this call or all calls, full-text
  search). Each event expands to its full payload, never truncated.
- **Turn timeline:** caller → STT heard (planted confusions highlighted) → agent, with tool calls inline.
- **Setup:** plan, situation, storyline beats, sandbox records.
- **Prompts:** each request in full (system, messages, tool schemas, parameters, routing, response, usage, cost, error).
- **Sandbox:** initial records, then each tool call with its result and diff.
- **Gates & retries:** every rejected attempt beside the accepted one (agent gates, caller gates, caller drift-guard retries),
  tightener before and after, audits, verdicts.
- **Cost:** by role and profile, including request errors, reasoning tokens, and whether the price is assumed.

## Privacy
- The live server binds to loopback only. It makes no external requests.
- **Redaction applies only to data from `~/zen_private_prod`.** A string is redacted if it mentions that path, or if it matches a
  line (24 characters or more) of any file there. Matching runs in memory; nothing from that directory is written.
- Each redaction is replaced by `[redacted: <reason>]` and listed in the event's `redactions` (JSON path, reason, length). The
  viewer marks it in red.
- Nothing else is filtered.
- **Snapshots:** the owner added `--snapshot` (2026-11-30) so that a finished run can be published as a *private* artifact page for
  review. This is the only route by which viewer content leaves the VM, and it only happens on the owner's request. A snapshot
  contains the run's full synthetic conversation text and prompts (after the redaction above).

## Replay of older runs
Fields that older runs never stored appear as "not recorded":
- the situation;
- prompts and responses (ledger rows are shown instead);
- per-turn gate passes;
- code decisions.

Model calls without a call ID in their ref are assigned to calls by time window, and marked that way. A replay therefore **fails
the completeness check by design**: it shows the red banner and names what is missing.

## live-view/2: diagnostic panels (`zen diagnose <run_dir>`)
`src/zen/live/diagnostics.py` builds `<run>/live/diagnostic_bundle.json` in code, with no model calls. It works from the stored call
records, `RESCORE_*.json`, `api_ledger.jsonl` and the event stream. Every panel states its source:
- **recorded:** stored, or streamed as it happened;
- **derived:** recomputed by code from stored records;
- **not recorded.**

A panel that cannot be built reports its error, and the other panels still build. `zen view` builds the bundle when it is missing or
stale. `zen view --compare <run2> …` loads more runs for Compare mode, and `zen view --snapshot` embeds every loaded bundle.

| Tab | Content |
|---|---|
| Invariants | Run-level and per-call, red or green: caller view = sandbox; ledger rows map to events; commitments fulfilled or declined; workflow steps present; no rewrite removed an identity, safety, consent or choice question; the audit received the workflow and policies; no production-derived text in external requests. Clicking a red item jumps to the turn or tab. |
| Provenance | Each turn's versions in order: model raw output → normaliser → gate attempts with reasons → tightener → final. Word diffs between versions; a badge for model, tightener, normaliser or code-inserted. |
| Context | The agent system prompt by section (workflow, policies, records on screen, tool schemas); history and private retry notes per turn. For the caller: view, beat queue, style and nudges. |
| Workflow steps | workflow-steps/1 parses the scenario's workflow and policies into identity confirmation, safety check, consent before a chargeable action and read-back before an action. Shows whether and when each happened, and whether a rewrite removed it. |
| Commitments | commitments/1: send, callback, transfer and approval offers and commitments; the caller's reply; the matching tool call or "unfulfilled"; offer↔commitment changes made by rewrites. |
| World | Caller records vs sandbox field by field (live runs); state changes; every ID or number said, with its source, or "NOT in own records". |
| Plants & beats | Planned plants and beats, the turn each landed on or "never", the advance rule, dropped plants with the reason. |
| STT | Said vs heard, with a diff; the rule applied; whether the agent used the misheard value. |
| Gate evidence | Rule versions; each decision's input, matched span, verdict, attempt ID and turn; end-of-call gates and re-scores. |
| Audit | The exact audit input, with and without workflow and policies; raw output (live runs); findings side by side across runs, with agreement. |
| Requests | Per request: role, model, served model, endpoint, tokens, latency, cost (assumed marked), attribution and errors. |
| Tightener impact | Rewrites with protected questions removed and offer/commitment changes; findings that touch a rewrite; the gate-code counterfactual. |
| Run aggregates | Failures by source; tightener rewrites by reason and turn index; agent words and question rate vs the production reference; cost by role. |
| Compare | Two calls (from any loaded runs): plan, conditions, prompt section SHAs, generators, served models, gate suite, tightener and outcomes. |

The "no production-derived text" invariant uses the current redaction rule. Its hits on GOLD-T1b and the mock run are the strings
covered by privacy incident #4, whose classification the owner has not yet decided.

**GOLD-T1b replay: not recorded.**
- **1, provenance:** model raw output when the normaliser changed nothing; the normaliser changes on tightener rewrites.
- **2, context:** the caller view and style guidance; the agent messages exactly as sent. History is rebuilt from trace events.
- **5, world:** the caller's records field by field. Only the sync result was stored.
- **7, STT:** the channel rule that changed each turn. Planted confusions are recorded.
- **8, gates:** per-turn passes and the inputs of end-of-call gates.
- **9, audit:** raw auditor output. Re-score findings carry no turn number; they are located by word overlap.
- **10, requests:** request and response text (ledger rows only). Agent requests are attributed to calls by time window.

New runs record all of these. Agent requests now carry the call ID (`<plan_id>-agent-<k>-<round>`).
