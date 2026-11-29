# Zen context snapshot, 2026-11-24

Read-only. No API calls, no repo changes. Tests were NOT run. Tags: **V** = VERIFIED (source given), **I** = INFERRED, **U** = UNKNOWN.
Repo = `~/zen_dev/Zen_Eval_Data_Engine`; EXP = `~/zen_experiments`. Cost = ledger value (Sonnet list price, Gemini from proxy-header rates), not invoices.
Exchange rates shown: ₹100/$ (planning) and ₹93.51/$ (`experiments/economics/assumptions.yaml`, 2026-11-19).

## A. Repository
- **V** Branch `dev/api-engine`, HEAD `d781f01`; no commits since; no stash (`git log`, `git stash list`).
- **V** Modified, uncommitted: `configs/providers/profiles.yaml` (Gemma profile), `src/zen/providers/adapters.py` (`output_cap`, one line). Untracked: `scripts/gemma_author_run.py`, `scripts/gemma_c_run.py`, `metadata_proposals/`, `Zen_Automotive_Metadata_v2_REVISED.zip`. All from before this session's snapshot task.
- **V** Last recorded tests: 389 passed, 6 skipped (`docs/engine/REJECTION_FIXES_2026-11-23.md`, commit message `1ffd32a`; `d781f01` only added YAML). No result covers the uncommitted changes.
- **I** Suite looks offline (mock profiles, monkeypatched providers; no live client construction found by grep), but nothing enforces it (no network block in `tests/conftest.py`). Not run for that reason.

## B. Runs and reconciliation
### Run inventory (**V**, stored records; "ev" = has conversation events)
| Run (EXP) | Engine | Written / ev | Generation commit | Date |
|---|---|---|---|---|
| screening-v1 / v2 / v3 | A,B,C | 10/9, 9/9, 9/9 | c777738+ed1ab95 / 8b519ff / 8c8587e | 11-19 |
| screening-diag1 | C | 3/3 | e6259e6 | 11-20 |
| screening-q1 | A 3/3, C 7/6 | 10/9 | a43a778 | 11-20 |
| screening-q2-control / -treatment | C | 7/6, 8/8 | ee90976+0d44070 / ee90976+0b48398 | 11-20 |
| screening-q3-agated | A | 8/8 | 5b76a58, 246413d | 11-20 |
| screening-q4-acts / q4fresh | C | 8/8, 2/2 | f916d22+300ed92 / 300ed92 | 11-20 |
| screening-q5-realize / q5fresh | C | 8/8, 2/2 | f6ff00d+d994d8b / d994d8b | 11-22 |
| screening-q6-structural / q6fresh | C | 8/8, 2/2 | 14a75e6+da2f99f / da2f99f | 11-22 |
| screening-verify5 / verify-opening | C | 5/5, 4/4 | 542ba3d / b331da4 | 11-22 |
| screening-fresh-hi-r3 | C | 9/9 | 47f7ea8 | 11-22 |
| screening-final-hi / final-smoke | C | 10/10, 3/2 | eb90ff3+3bd8820 / eb90ff3+13756fa | 11-22 |
| screening-hi10 | C | 10/10 | e1bc1c1, 6479cb7 | 11-22 |
| author-pilot | W | 8/8 | author-mode/1 | 11-23 |
| engine-w-mc10 | W | 10 planned, 2 setup failures, 8/8 | 3042388 | 11-23 |
| screening-register-verify | C | 10/10 | dbee419 (5d49f76 landed mid-run) | 11-23 |
| gemma-w-20261124 / -2 | W | 8/0 (setup failure), 8/8 (7 realised) | d781f01 + uncommitted | 11-24 |
| screening-v1/v2/v3-mock, q1-mock | mock | 28 (not evidence) | – | – |

- **V** Dates are file modification dates. Simulation version is simulation/1 for v1 and v2, simulation/2 from v3 on. Config SHA is in each screening record's notes (`run_screening.py`).
- **V** Transcript format: only the gemma-w-2 records carry a format note ("/2"). **I** Earlier records are v1 or unformatted by the code default (`transcript_format.format_version_of` defaults to "1"); they carry no note.
- **V** Validators have no single version number; re-gates use current code. Discovery is discovery/2 unless `ZEN_DISCOVERY_EXHAUSTIVE=1` (`orchestrator.py:161`); proposal-completion/1 is on by default since 11-23.
- **U** Per-run prompt version IDs as one table: they are spread over record notes and env settings. Settled by parsing notes run by run.

### 1. 103 vs 107
- **V** 103 = `EXP/screening-*/SYN-*__a*.json` plus `EXP/*/calls/SYN-*__a*.json` with events, before the Gemma runs: 81 C, 6 A, 16 W. Excludes `SIT-*` situations (including all of screening-v1 to v3), `verify-opening`, mocks.
- **V** Gate results on those 103: 27 invalid before, 22 after the fixes; 0 script errors (stored `gate_before.json`/`gate_after.json` in the session scratchpad).
- **V** 107 is cited in `KNOWLEDGE_INTEGRATION_AUDIT.md:7,88` and the state doc. The script ran before the register run and the mc10 run, and globbed `screening-*/S*__C__a*.json` (SYN and SIT, C only) plus the W pilot.
- **I** That definition gives 106 non-mock traces with events today (98 C + 8 W), one short of 107. The likeliest cause is how one failed or mock record was counted. **U** exactly which record; it needs the original output list.
- The two counts are different populations, so they must not be compared.

### 2. Two "7/8" results
| | Pilot (71100aa era) | mc10 |
|---|---|---|
| Date | 2026-11-23 | **2026-11-23**, not 24 Nov (the 24 Nov W run is Gemma) |
| Result when run | 7 of 8 eligible | **3 of 8** |
| 7 of 8 obtained by | full gate including agent view | offline re-gate with fixed validators; only 3 of the 7 have agent-view evidence |
| Rejected | SYN-ACD044E4 (unbacked claim) | SYN-47B3755F (unbacked claim) |
**V** (`ELIGIBILITY.json` in both; gate_after.json.)

### 3. Funnel per run (**V**: DOWNSTREAM_SUMMARY.json, COMPARISON.json, export line counts)
| Stage | Pilot W (8) | mc10 W (3 traces qualified) | hi10 C (10) |
|---|---|---|---|
| Targets designed | 8 | 19 (15 in authored calls) | see REALISATION.json |
| Author contract realised | 7 by recheck (the original sidecar check says 4) | 13 (4 structural only) | n/a |
| Shortlisted pairs | 331 | 156 | 441 |
| Proposed | 16 | 9 | 23 |
| Deterministically verified | 16 | 8 | 23 |
| Mutation-qualified | 14 | 7 | 18 |
| Exported | **11** | **7** | **18** |
| Planned target qualified | **2** | 4 | matched subset: 0 of 4 |
- "11 exported" and "2 targeted" are both the **pilot**; "7 qualified" is **mc10**. The pilot's 14→11 drop is items not exported by the source-trace gate (the ineligible call). **I** for that cause: the gate in `measure_downstream.py` blocks export; not traced item by item.
- Completion replay added 16 items (8 W, 8 C); register-verify exported 10 (5 of 10 traces).
- The mc10 planned-target figure of 4 is taken from the earlier report; its item list (A07.S05, A06.S01, A03.S01 ×2, A08.S01, A07.S04, A05.S04) is **V**.

### 4. The 9 unbacked-record-claim calls (**V**, gate_after.json)
- W (2): author-pilot SYN-ACD044E4; mc10 SYN-47B3755F.
- C (7): final-hi SYN-17D42F25, SYN-8C126D18; final-smoke SYN-D12CAF39 (attempts 2 and 3); fresh-hi-r3 SYN-368BA6F0; q1 SYN-414605FD; verify5 SYN-523513F7.
- Rate: W 2/16, C 7/81. These come from deterministic phrase rules (`record_claims.py`), so false positives are possible; no human labels.

### 5. Newly eligible, unqualified W calls (**V**)
SYN-2140405A, SYN-2170CEAD, SYN-3C66897A, SYN-B947BF5F (all mc10). "Eligible" means validator gate only; agent view has not run on them. The fifth cleared trace is C (q6-structural SYN-414605FD).

## C. Cost and token forensics
Columns: served model; n = logged requests; tokens are run totals. cr = cached read, cw = cache write, rs = reasoning tokens, which are inside the output count (cost reproduces from output alone).
Served models (**V**, ledger identity): Sonnet alias = Anthropic deployment `20b3efef…`, version not visible; `gemini-3.7-flash` = Gemini 3.8 Flash; "Fl" below.

### W mc10 (8 authored; 3 qualified). Retries 0.
| Stage | Model | n | input | cr | cw | output | rs | $ | $ per call in denominator |
|---|---|---|---|---|---|---|---|---|---|
| Situation | Sonnet | 20 | 70,842 | 0 | 0 | 50,060 | 4,533 | 0.642 | 0.064 (/10) or 0.080 (/8) |
| Author | Sonnet | 24 | 327,783 | 212,899 | 105,761 | 63,049 | 45,676 | 0.934 | 0.117 (/8) |
| Validators | code | 0 | | | | | | 0 | 0 |
| Agent view | Fl | 40 | 123,584 | 0 | 0 | 12,641 | 12,165 | 0.140 | 0.047 (/3) |
| Discovery | Fl | 3 | 46,092 | 0 | 0 | 33,288 | 11,623 | 0.159 | 0.053 |
| Completion | Fl | 1 | 9,909 | 0 | 0 | 14,572 | 12,639 | 0.062 | 0.021 |
| Mutation | Sonnet | 14 | 55,125 | 0 | 0 | 27,841 | 7,228 | 0.389 | 0.130 |
| Judge | Fl | 147 | 123,275 | 0 | 0 | 82,266 | 65,979 | 0.401 | 0.134 |
| Repair | Fl | 6 | 14,725 | 0 | 0 | 17,181 | 12,673 | 0.075 | 0.025 |
| **Total** | | 255 | | | | | | **2.803** | **≈0.59–0.61** (₹59–61 at ₹100; ₹55–57 at ₹93.51) |
**The ₹57–59 figure is a composite**, not a measured average: generation is averaged over 8–10 calls, qualification over 3. Actual spend per attempted call was $0.28.

### C hi10 (10 calls). Retries 0.
| Stage | Model | n | input | cr | cw | output | rs | $ | $/call |
|---|---|---|---|---|---|---|---|---|---|
| Situation | Sonnet | 20 | 68,271 | 0 | 0 | 47,033 | 1,948 | 0.607 | 0.061 |
| Agent turns | Sonnet | 113 | 823,214 | 176,935 | **535,555** | 23,727 | 5,107 | 1.815 | 0.182 |
| Customer turns | Sonnet | 88 | 669,760 | **0** | **618,030** | 36,055 | 12,584 | 2.009 | 0.201 |
| Customer listen | Sonnet | 115 | 718,157 | 555,593 | 53,664 | 4,934 | 325 | 0.457 | 0.046 |
| Customer realise | Sonnet | 88 | 83,455 | 0 | 0 | 2,489 | 0 | 0.192 | 0.019 |
| Recognition | Sonnet | 92 | 59,840 | 0 | 0 | 11,693 | 331 | 0.237 | 0.024 |
| Self-check (agent view) | Fl | 117 | 366,205 | 0 | 0 | 36,330 | 35,009 | 0.411 | 0.041 |
| Logic review | Fl | 10 | 39,651 | 0 | 0 | 6,595 | 5,666 | 0.054 | 0.005 |
| **Generation** | | 643 | | | | | | 5.782 | **0.578** (0.518 without situations, the "$0.52") |
| Discovery | Fl | 10 | 145,174 | 0 | 0 | 133,337 | 68,858 | 0.609 | 0.061 |
| Mutation | Sonnet | 38 | 151,254 | 0 | 0 | 62,109 | 7,195 | 0.924 | 0.092 |
| Judge | Fl | 364 | 323,316 | 0 | 0 | 158,584 | 123,019 | 0.837 | 0.084 |
| Agent-view gate | Fl | 119 | 372,621 | 0 | 0 | 35,944 | 34,718 | 0.414 | 0.041 |
| Repair | Fl | 15 | 38,959 | 0 | 0 | 31,136 | 19,596 | 0.146 | 0.015 |
| **Generation + first qualification** | | | | | | | | 8.712 | **0.871 (₹87)** |
Excludes hi10's later re-anchored qualification of 4 traces ($1.38 extra) and the separate completion replay. Director made 0 logged requests.

### Explicit answers
- **Caching, Sonnet:** yes for W author (65% of input read from cache) and C customer_listen (77%). **Broken for C customer_turn: 0 reads, 618k tokens written**, at a 25% surcharge. Agent turns: 21% read, 65% written. Cause (**V**): the whole system string is one cached block (`adapters.py`, AnthropicProvider), and per-turn text is appended to it (`engine.py` `react`, `act`); every customer_turn system string is unique in hi10.
- **Caching, Gemini:** effectively none (0 in all these stages except 12,256 tokens in pilot discovery). Short prompts, and our code makes no cache request. **Gemma:** none reported.
- **Reasoning tokens:** billed as output. Share of output: author 72%, judge 80% (W) / 78% (C), agent view 96%, completion 87%, discovery 35–52%, C agent 22%, C customer turn 35%. Per request: author ≈1,900; W judge ≈449; agent view ≈304.
- **Prompt sizes** (**V**, median characters; tokens not logged by component). Static = common prefix within a call:

| Role | System | Static prefix | Messages |
|---|---|---|---|
| C customer turn | 19,073 | 15,799 (83%) | 1,239 |
| C agent | 13,012 | 10,411 (80%) | 2,217 (plus tool schemas not in this count) |
| C customer listen | 14,706 | ~all | 1,770 |
| C self-check | 17 | 17 | 12,095 (resends prompt + history in the user message) |
| W author | 31,445 | all | 655 |
- **Granularity:** discovery 1 request per trace (all pairs together; chunked only in exhaustive mode). Completion 0–1 per trace. Mutation 1 per item, plus 1 after repair, plus a parse retry. Judge is called per candidate answer per test: 49 per W trace (18–96), 36 per C trace. Agent view is per agent step: 13 per W trace, 12 per C trace, plus another 12 as a C self-check.
- **Batch API:** not used (no batch code in `src/zen/providers`).
- **Gate order (cost defect):** `measure_downstream.py` runs the paid agent view and the trace gate *after* discovery and mutation. The validator pre-gate in `engine_w_batch.py` catches validator failures only.
- **Top three savings** (estimates):
  1. C: move per-turn text after a stable cached prefix, and move the customer to Flash. ≈₹20–30 per call.
  2. Batch judge requests per item and limit reasoning. ≈₹6–10 per trace.
  3. W/C: one situation proposal and half-price batch for offline stages ≈₹8–15 (proxy support unknown). Next: one agent-view call per trace, ≈₹3–8.

## D. Pipeline facts
1. **Event log: partly.** **V** One event list per call (`runtime.py` `Runtime.events`); agent messages come from `checkpoints/interface.render(events)`; visibility flags per event type. But the customer keeps its own `heard` list (`engine.Customer.heard`), not a view of the log. Item identity hashes the candidate payload, sandbox and assertions (`evaluation/identity.py:6-7`); the three views are **not** hashed separately (**I**: no view hash found).
2. **Customer hears** played text only (`engine.Customer.listen`, `Runtime.agent_speech`). Barge-in is modelled at clause boundaries, max 2 decisions per line, truncated at a word; timing = 380 ms per word, no audio. Backchannels never cut; false barge-in is withdrawn (`runtime.py:193`).
3. **Channel** (`Runtime.customer_speech`): model realiser (text) → numeric/phonetic label → format v1/v2 → `stt_final`. Error, dropout and endpoint-split rates are hand-set tables (`_p*`), not production-calibrated. Endpoint splits exist: random, ≥6 words, cut at the midpoint, both parts delivered as consecutive `stt_final` events. Not across agent turns. Text-level only.
4. **Designs** (`opportunity_design.py`): `realised()` uses deterministic evidence. Intentions carry `what/why/when` and may be declined by the customer (`engine.intention_tail`), so they are contingent in prose, not executable conditions. No forced turns. The channel designs do force a phenomenon.
5. **Discovery / completion / verification / mutation:** input is the trace; discovery outputs opportunities and assessments (1 LLM call). Completion: 0–1. `verify_proposal`: 0 (code). Mutation: ~1 generation + one judge request per candidate that needs semantics; repair ≤1 plus a fresh retest (`mutation.py:136`, `harden.py:75`). `completion_replay.py` is a replay script; the live code is `orchestrator.py:191`.
6. **Policy:** prose policies per scenario (`id, kind, text, synthetic`), plus 25 tools with `mutating` (11), `requires_confirmation` (7), `depends_on` (4). Sandbox/authorization/consent/record-claim checks exist as code. **Not** an executable policy graph: preconditions and claim→receipt rules are in code and phrase lists, confirm-before-commit is a tool flag rather than field-level.
   - **Blocked packages: 7; blocked rules on them: 4** (AUT-04-S8 get_job_card, AUT-04-S11 get_delivery_estimate, AUT-05-S4 create_rsa_request towing, AUT-05-S5 get_rsa_request_status). A fifth pending rule, AUT-01-S15 (send_quotation), blocks none of the seven. All are engine-derived evidence rules awaiting owner approval (`realization.yaml`, `package_ready`).
7. **Contracts on C:** not `author_contracts.recheck` as is (it needs a W sidecar). `behaviour_contracts.trace_turns/stage_report/provenance_report` adapts C traces and has run on stored C, but with few contract-checkable cases (2 of 15 reached stimuli, before v2).
8. **Leak guard:** leak-guard/2 in `extract.py:81`; corrected registrations assembled from received text are exempt. Its test exists (`test_leak_guard_corrected_identifier.py`); over-strictness elsewhere is **U**. The separate author check `_leaks` (substring, case-insensitive "target") is crude.
9. **Situations:** pre-generated YAML files, reusable, one per planned slot. Normal runs use one call per situation; register-verify reused hi10's.
10. **Production metrics:** "turn" = one stored `chat_history` message of role user/assistant (`extract_prod_interactions.py:28`); ASR segment vs merged turn is **U**. Tokeniser = whitespace `split()`.

| Figure | Cohort |
|---|---|
| 6 words, 39% ≤3 | 555 calls / 3,022 turns, multi-domain (`turn_shape_2026-11-18.json`) |
| 7 words, 26% ≤3; agent 18 | 228 automotive-like calls, 17 agents, agent-balanced |
| ~21 words, 28% questions | good-call agent-turn functions; 318 calls; the comparison figures are in `realism_control.py:4` (**I** that this is the weighting) |
| Good calls overall | customer 4 words, agent 17 |
| Held-out | 81 calls, 6 agents: customer 6, agent 13.5 |
| 99% Latin, 94% digits | 358 automotive calls, 2,157 customer turns (digit share is of numeric turns) |
| 83–84% Latin, 92% digits | 128 Hindi good calls (83% / 92%); 84% is an older Hindi measurement |

   The targets for customer words (4, 6, 7) and agent words (13.5–21) depend on the cohort; pick one before setting a gate.
11. **Production orchestrator code/config access: No** (none found in the repo or run folders). `registries/empirical/interruption_calibration_2026-11.json` is aggregate evidence only.

## E. Model pool
- **V (2026-11-18 checks, profiles.yaml):** verified `claude-sonnet-anthropic`, `gemini-3.7-flash` (3.8 Flash), `deepseek-v4.1-flash-or` (OpenRouter). Mislabelled, all served Gemini 3.6 Flash: claude-sonnet-5, deepseek-v4-flash-fireworks, minimax-m3-fireworks, glm-5p3-flash-fireworks. Banned: smart-router, Opus. Listed live on 2026-11-24 without a record here: claude-fable-anthropic, deepseek-v4-flash-isoquant, text-embedding-model.
- **Gemma:** `google/gemma-4-26B-A4B-it`, vLLM 0.29, 32,768 context (**V**, earlier endpoint responses). GPU, hourly cost, throughput under load: **U**. No routing check is configured for it.
- **The 11 "failed tool calls" are not failures of execution by the server.** **V:** all 8 author requests were single-step, finish reason `stop`, 0 native tool calls, output a fenced JSON call containing 11 authored tool turns, no tool-token text. The one-shot probe returned a correct native tool call. **I:** model behaviour under an author prompt that shows tool turns in its JSON format, not a template/parser fault. **U:** whether it reliably calls tools in agent mode; the earlier C run crashed before any request.
- **OpenRouter pinning:** not configured (only a `openrouter.ai` host check).

## F. Offline re-pricing (arithmetic; estimates)
Scope: generation plus qualification, per fully processed trace. Assumed ₹100/$; ₹93.51 in brackets.

| | C hi10 tokens | W mc10 tokens |
|---|---|---|
| Actual model mix, actual charges | ₹87 (81) | ₹61 (57) |
| (a) proposed assignment, as logged, no cache | ₹60.4 (56.5) | ₹56.3 (52.6) |
| (b) + caching | ₹43.9 (41.1) | ₹52.9 (49.5) |
| (c) + batch + once-per-call judging + one situation | **₹26.5 (24.8)** | **₹28.5 (26.7)** |
| (d) (c) after Flash doubles | ₹40.1 (37.5) | ₹39.2 (36.6) |
| Audio channel | UNKNOWN | UNKNOWN |
| Gemma (integrity, customer 2, co-panel) | UNKNOWN, counted as 0 | UNKNOWN, counted as 0 |

Assumptions: Sonnet $2/$10, cache read $0.10, write $2.50; Flash $0.75/$3.75, cached $0.075; logged token counts unchanged when the model changes; 70% (C agent and customer) or 75% (W author) of input is stable, written once per call; mutation requests split 50/50 Sonnet (valid variants) / Flash (distractors); once-per-call judging keeps 40% of input and 50% of output tokens; situations halved to one proposal; discovery already once per call; batch 50% on situations, discovery, completion, logic review, mutation, judge, but not repair, interactive turns or authoring; Flash doubling applies to every Flash token price including cached; text recognition removed (audio replaces it) and agent view moved to Gemma. New lane costs (item review, interactive tasks with pass^4, branches, judge co-panel, rejects) are NOT included, so true cost will be higher.
**Conclusion: ₹25 is reachable only in scenario (c), narrowly, with no audio or Gemma cost, and fails by ~₹15 in scenario (d) from 1 Jan 2027.**

## G. Gaps, contradictions, decisions
### Not found / not readable
Provider invoices; proxy price/route info (key not allowed); Gemma GPU and cost; production orchestrator; human or native-speaker labels; per-component token counts; the exact 107 list; per-run prompt-version table; DOWNSTREAM_SUMMARY for register-verify and completion-replay (exports exist).

### Handoff claims the repo contradicts
1. "24 Nov 10-call run": it was 23 Nov; its original gate result was 3/8, 7/8 is a later re-gate.
2. "7 blocked rules": 7 blocked **packages**, 4 rules (5 pending overall).
3. "Method C stays primary": repo records Engine W primary for targeted construction since 23 Nov (`ZEN_PROJECT_STATE.md`). Owner must confirm the reversal.
4. "11 tool calls failed": they were never issued as tool calls.
5. "Gemma / W trial gate" vs earlier Claude statements: two earlier statements need correcting. (a) SYN-2E7A3ED5 "leak": the agent's line contains the ordinary substring "target" (event E27); **I** likely a checker false positive, unreviewed. (b) Its third tool call, `transfer_to_human`, was authored but not executed during writing; the replay did execute it (`replay_results_match` true), so the trace holds a real result. Those 4 items need review, not automatic removal.
6. "Discovery per checkpoint or pair": it is per trace.
7. "Agent inline checks before the customer hears": already partly exists as self-check/1 (one re-decision), not new.
8. ₹57–59 "per trace" is a composite, not a run average.

### Needs owner decision
| Decision | Estimated cost |
|---|---|
| Confirm C+ replaces the W-primary decision | none |
| Define ₹25: attempted or fully processed; audio, Gemma, rejects included? | none |
| Routing check for claude-fable / deepseek-isoquant | under $0.05 per alias (estimate) |
| Gemma native tool-call test (about 10 short turns) | GPU cost unknown |
| Batch support check (proxy or direct key) | docs: none; test: <$0.10 |
| Qualify 4 pending W calls (agent view first) | ≈ $1.60 |
| Review the 4 items from SYN-2E7A3ED5 | none (human time) |
| Approve 4 (or 5) catalogue rules | none |
| Production orchestrator config / endpointer settings | none |
| Audio TTS/ASR pilot to price the channel | unknown |
| Cost-acceptance batch (10 calls) | ≈ $3–6 |
| Rotate the Gemma key pasted in chat; commit or drop the uncommitted Gemma files | none |
