# Zen — project state

Last updated 2026-11-23 at commit 85a6840 plus this documentation commit. Facts only: anything not verified is marked
as such. Append dated entries under "Log"; never rewrite history.

## Workstreams (kept distinct)
| Workstream | What it is | Status |
|---|---|---|
| **1. Zen Core** | Domain-independent engine. Components and their sources:<ul><li>situations and sandbox with signed receipts;</li><li>Method C simulation (independent customer and agent, director, runtime channel);</li><li>validators;</li><li>discovery/3;</li><li>mutation qualification;</li><li>frozen manifests (`src/zen/`, `scripts/`).</li></ul> | Implemented and tested (339 passed, 6 skipped at 85a6840). Exercised live on Hindi automotive only |
| **2. Automotive benchmark production** | Hindi automotive calls and items on Metadata v2 | Scoped GO for controlled Hindi single-response items via frozen manifests. **NO-GO for model ranking or representativeness claims** |
| **3. Cross-domain metadata** | The six further domain packages (owner's separate workstream) | No package is in this repo; only `metadata_proposals/automotive_v2` exists. Not blocked by the author pilot |
| **4. Benchmark-validity research** | Realism, discrimination, representativeness, predictive validity | Measured on hi10 (see below); none established |

## Architecture (owner decision 2026-11-23)
| Layer | Role | Status |
|---|---|---|
| **Engine W: whole-call authoring** (`author-mode/1`, `author-contracts/2`) | **Primary** for controlled, targeted single-response benchmark construction (owner decision 2026-11-23, superseding "Method C primary") | First campaign planned: `experiments/engine_w_mc10` (10 multi-compositional calls); needs a spend ceiling |
| **Engine C: independent simulation** | **Supported** for independent interaction and emergent-conversation research. Customer and agent simulators are independent; bounded director; runtime channel; sandbox with signed receipts | All previous traces, items and manifests preserved |
| **Shared infrastructure** | Planning (opportunity designs, contracts), speech (colloquial guidance, runtime recognition provenance, stt-numeric/2), grounding (sandbox, receipts, provenance, validators), evaluation (discovery/3, proposal-completion/1, mutation, gate, manifests) | Used by both; improvements land here or in Method C |

## Implemented and validated (evidence)
- **Metadata v2 adapter** (commits 57fee1f, 1ede95b): capability bindings, reconciliation, `approvals.yaml`.
- **AUT-C02 approved narrowly** (e1bc1c1, 6479cb7): policy P-FIN, indicative EMI only.
- **hi10 batch** (`~/zen_experiments/hi10-20261122`): 10 of 10 calls integrity-eligible; 18 qualified items, frozen as
  manifest `MAN-c432ab325ef9c46f`; amendment A4 corrects the earlier count of 19.
- **Measurement reliability** (85a6840):
  - discovery/3 enumeration is deterministic, but the model stages still vary: about 30% of items change between runs.
  - The grader was stable on 14 frozen responses.
  - Only 3 of 17 splits between two models could be re-checked; they split in opposite directions, so there is no
    stable model ordering.
- **Production labels** (358 automotive calls, aggregates only):
  - about 74% outbound; 63% dropped or incomplete; 2% transferred;
  - Zen's package mix is not representative of production.
- **Realism:** agent turns run about 29 words with 62% ending in a question, against production's 21 words and 28%.
  realism-control/1 exists but is off by default and has only been tested offline.
- **Coverage:** 21 of 35 sub-axes have at least one item. The 2 newest (A07.S04, A01.S02) are not yet in a frozen
  manifest.

## Not validated or not supported
No native-speaker or human review. No judge calibration against human labels. No ranking validity. No predictive
validity. No real audio: all recognition errors are text-level simulations. Multi-turn candidate evaluation is
unsupported. 45 of 67 catalogue scenarios lack tools. Callback "after X" and decimal fixes have never been tested in
a live call.

## Completed milestone: bounded whole-call authoring pilot (2026-11-23)
- **Result:** report at https://claude.ai/artifact/MLezgvYEeh6Rt4wXN2y6An. Evidence is in
  `~/zen_experiments/author-pilot-20261123` (`COMPARISON.json`, `ELIGIBILITY.json`, frozen manifest
  `MAN-b6bfd9105977418b`, 11 items).
- **Code:** commits b0f3811 and 71100aa, plus a follow-up commit. `src/zen/simulation/author_mode.py` (Method W),
  `author_contracts.py` (contracts, provenance/2, `recheck`), `registries/evaluation/author_contracts_v1.yaml`.
- **Spend:** $3.20. The owner set no cap.
- **Realism:** agent turns are 18 words with 40% question endings, against matched Method C at 25 words and 61%, and
  production at 21 words and 28%. Customer turns got longer (12 words, against 8).
- **Targets:** 8 designed, 7 contract-verified, 2 qualified (Method C matched: 4, 2, 0).
- **Integrity:** 7 of 8 calls eligible; one was blocked by the gate for an unbacked record claim. No fabricated tool
  calls, no unexplained identifiers, no leaks.
- **Status (owner correction, 2026-11-23):** Method W stays a separate experimental alternative for comparative research. It
  is NOT the default and NOT preferred for targeted items. Its findings (brevity, coherent pacing) are to be carried into
  Method C as principles. Method C is unchanged.
- **Not established:** no human review of the 8 calls; the sample is small.
- **Known losses, not fixed** (they are Zen Core issues):
  - Discovery does not always propose an item it assessed as applicable and measurable.
  - The runtime classifies a misheard spoken-word number as "phonetic", which makes A04.S01 evidence fail.

## Completed milestone: knowledge-resource audit and shared pipeline fixes (2026-11-23)
- **Details:** `docs/engine/KNOWLEDGE_INTEGRATION_AUDIT.md`. 353 tests passed; no spend.
- **Fix 1, stt-numeric/2:** a recognition change is numeric when the agent receives a number the caller never said.
  Uses the shared spoken-number parser, records F18 numeral evidence, and is recorded as an amendment on A04.S01.
  - Stored traces: 7 new correct numeric labels, 0 regressions.
- **Fix 2, proposal-completion/1:** pairs assessed applicable and measurable but never proposed are completed or
  retracted, then pass the unchanged gates. Discovery transport failures are now recorded explicitly.
  - **Live replay ($3.10):** W 11→19 items (+8) and C 18→26 (+8), with gates unchanged and 0 unresolved.
  - New items are in manifest `MAN-4bd22eab7b9ba5d5`.
  - **ADOPT:** retained in the shared pipeline.
- **Correction:** the pilot's lost roadside A04.S01 decision point was a discovery HTTP 503, not number parsing. The
  report is corrected (version 2).
- **Unrelated limitations recorded, not fixed:**
  - The leak guard can be over-strict on values assembled from a correction.
  - Method W recognised-text script convention.
  - Method C colloquial examples are chosen per call, not per turn function.

## Completed milestone: harness principles integrated into Method C (2026-11-23, offline; no spend)
- **A. register-guidance/1** (`src/zen/simulation/register.py`; wired in `engine.Agent` and `engine.Customer`):
  - Separate agent and customer blocks, calibrated from production aggregates. The held-out automotive reference is not
    used.
  - The agent block is generation-only; the candidate-facing deployer prompt is unchanged (offline assembly tests in
    `tests/unit/test_method_c_register.py`).
  - Off by default (`ZEN_REGISTER_GUIDANCE=1`).
  - **Realism effect not yet measured:** the paid plan is in `docs/engine/METHOD_C_REGISTER_VERIFICATION_PLAN.md`.
- **B. behaviour-contracts/1** (`src/zen/evaluation/behaviour_contracts.py`): the W contract checks run on Method C
  runtime traces, with stages kept separate (designed, stimulus, behaviour, qualified).
  - Stored Method C: 39 designs; 15 stimuli reached the agent; 2 contract-checkable (both A04.S01 verified; 1
    qualified).
  - Only 4 sub-axes have contracts; A07.S04 is not checkable without a marked value.
- **C. Provenance, shadow mode** (`provenance_report`, in `audit.eligibility_record` as `provenance_shadow`; it never
  affects eligibility). Stored Method C, 1,118 arguments:

  | Class | Count |
  |---|---|
  | supported | 869 |
  | derived | 166 |
  | ambiguous | 51 |
  | agent_generated | 30 |
  | normalized | 1 |
  | unsupported | 1 (a genuine ambiguous inference) |

  - Three checker false-positive sources were fixed on the way: receipt misalignment caused by fault receipts, digits
    spoken one at a time, and composed summaries.
  - The precision is measured on the same traces used for tuning, so it is optimistic. Recall is unknown.
- **D. leak-guard/2** (`extract._assembled_from_visible`): a short identifier assembled from received speech or results
  is not hidden. The agent's own outputs never count.
  - Tested in both directions.
  - No stored trace was affected (107 of 107 unchanged).

## Outstanding owner decisions
1. Whether to review the 8 Method W calls (experimental evidence only).
2. Deployer-prompt brevity: an interface change (agent-prompt-components/3).
3. The 5 engine-derived rules in `pending_approval`.
4. Estimate-decline tool or policy text; lookup-only write tools.
5. The 4 Metadata v2 axis-mapping differences.
6. Release IDs.
7. A live batch with realism-control on.
8. Whether production or harness calls may serve as structural skeletons. The designed-stimulus question is answered
   only within the Method W pilot. Method C, the primary architecture, never scripts a target turn.

## Infrastructure risks
- **No git remote.** The last bundle in `~/zen_backups` is from 2026-11-20 (fixed by this commit's bundle).
- The 2026-11-19 repo loss is described in `RECOVERY.md`.
- `zen-agent-harness.zip` in the shared folder is truncated (it has no central directory). Its 14 synthetic-engine
  modules were readable in memory only.

## Published reports (most recent first)
| Report | Link |
|---|---|
| Reliability gate | https://claude.ai/artifact/WDGvmPSXkTKKJT53UcqfVi |
| Quality closure | https://claude.ai/artifact/Tz8fRBTPf4tpztXXfjQpM8 |
| hi10 readiness | https://claude.ai/artifact/TU8QAhc2TFV9rP63KpNhzP |
| Metadata v2 | https://claude.ai/artifact/Su7PFGc8Nzwdi6f4ynojWa |
| Correctness closure | https://claude.ai/artifact/XFMAQG8EzSyaAQkdrRus94 |

## Next concrete milestone
Owner authorisation of the Method C register verification (about $8; plan in
`docs/engine/METHOD_C_REGISTER_VERIFICATION_PLAN.md`). Then benchmark construction and domain metadata on Method C.

## Log
- 2026-11-23: harness principles integrated into Method C (register/contracts/provenance shadow/leak guard), offline.
- 2026-11-23: completion replay ADOPT (+16 qualified items, $3.10).
- 2026-11-23: owner correction: Method C independent simulation is primary; Method W is experimental only.
- 2026-11-23 (night): rejection fixes (docs/engine/REJECTION_FIXES_2026-11-23.md): root cause = our transcript-format/1
  rewrote digits as romanised words (production writes digits 92-94%); heard-values/1, hour-words/2, transcript-format/2,
  agent-integrity/1, author-register/2, package-readiness/1, engine_w_batch.py. Re-gate: 27 -> 22 invalid of 103; W run 7/8
  eligible. Prompt effects not yet measured live.
- 2026-11-23 (evening): Engine W ten-call run (3/8 eligible; 4 of 5 rejections were shared-validator romanised-number
  false positives; 7 items, MAN-0b21539c6b7a23c5; $2.80) and Method C register verification (FAIL, guidance stays off;
  MAN-d2baa3186eb948fe incomplete). Coverage 19/29. Decision: scale neither yet; see docs/engine/ENGINE_W_MC10_RESULTS.md.
- 2026-11-23 (later): owner decision: dual-engine platform. Engine W primary for targeted benchmark construction; Engine C
  supported. engines/1 identity on traces, items (hidden.qualification.generator) and manifests (manifest/2).
- 2026-11-23: knowledge audit + stt-numeric/2 + proposal-completion/1 (offline-tested).
- 2026-11-23: author pilot done; RETAIN AS ALTERNATIVE ($3.20).
- 2026-11-23: persistent context established (CLAUDE.md rewritten; this file and the north star added). Contradictions
  are listed in the commit message.
- 2026-11-28: **v2.5 Phase A (structural fixes, $0.0059 spend, all A1 canary).** Code now owns what it knows: derived totals (A5),
  loanword normaliser on agent turns (A6), STT-first confusions (A7), plant cap (A9), turn skeleton behind `zen-v2-skeleton` (A11);
  A4 free-text tool-argument grounding (`tool-args-dialogue/2`); A2 draft completeness + 16k author limit + budget-fit/1 (reaches 9
  calls at storyline-t1's $0.107/call under $1; 10 needs <= $0.088/call); A3 gate_suite_version in every manifest; A8 prefix salvage
  (not counted); A10 blocking audit on Gemini. A1: Sonnet, Gemini 3.7 flash (served gemini-3.8-flash; thinking low honoured: 993 -> 57
  reasoning tokens) and DeepSeek pass; **Hydrogen fails** (proxy key may not access `hydrogen-judge`); GLM/MiniMax stay quarantined.
  Hydrogen key moved to ~/zen_private_prod/keys/ (700/600), gitignored, secret-scan/1; **key unrotated**. zen-agent-harness local copy
  deleted (essentials in ~/zen_private_prod/harness_salvage_2026-11-28; code on Bitbucket). Re-score: `~/zen_experiments/v25-rescore.json`.
  Flag: realism_reference_goodcalls_v1 was graded by Gemini on production text (2026-11-22); not to be re-run. Phase B awaits a budget.
- 2026-11-28 **INCIDENT (owner fix 6): production text sent to an external model on 2026-11-22.** Building
  `realism_reference_goodcalls_v1.json`, 710 gated production calls were graded blind by Gemini (smooth / purposeful / natural; 318
  selected). That sent production call text (STT transcripts) to an external model, against the rule that no production text goes to
  an external model. Decision: the aggregates in the file are kept (counts only, no text); the grading is never re-run. Found during
  v2.5 A13.
- 2026-11-28: **v2.5 fixes + Phase B ($2.20 cap, all-in $1.088).** Fixes: A4 runs both free-text checks (tool-args-dialogue/3;
  P202-002 fails again); duplicated agent guidance removed from the author slot (deployer unchanged); re-score splits audited/unaudited
  (group1-b1's 27 were never audited); served model in canary + manifests; direct Vertex provider (vertex-direct/1). A1 on Vertex:
  gemini-4-hydrogen, gemini-4-neon, gemini-3.8-flash pass (cached reads on a 4,265-token prompt: 2,211). Phase B (~/zen_experiments/
  v25-phase-b, skeleton profile, Sonnet author, Hydrogen audit, Neon blind check at MEDIUM): 15 calls, **9 accepted** (diagnostic 7/10,
  naturalistic 2/5) after a late audit of 6 calls accepted unaudited (bug: plant-drop ran after the audit decision; fixed, audit-gate/4;
  P1401-012 then failed G2). Stop rule FAILS: clean first drafts 2/15, G1 not halved (7/84 -> 1/15), blind preference 3/9 (agreement
  9/10). Passes: diagnostic acceptance 70%, Rs 12.1 per accepted call. STOPPED; no KAT hardening, no Groups 2-4, no v3.
  **Vertex key unrotated: rotate before any larger run.**
- 2026-11-28: **Phase B review fixes ($0.206, audit comparison only).** Root causes in docs/V25_REVIEW.md. Re-scored under the new
  hard gates (tool_schema, arg_agreement, claimed_success, private-detail, account-holder, audit-gate/4): **1 of 15 Phase B calls
  accepted, audited and defect-free (P1401-011)**, down from 9. Realised mix 9 diagnostic / 6 naturalistic. 40 items dropped by
  item-validity. Audit catch rate vs code-found defects: Hydrogen LOW 12/14, MEDIUM 11/14, Neon LOW 12/14. Recognised script now set by
  the channel (romanise/1); clean first drafts 2/15 -> 5/15 without the script rule. Prompt cache layout/2 (static head first).
  STOPPED: no generation until the owner approves a budget. Vertex key unrotated: rotate before any larger run.
- 2026-11-28: **Phase B2 ($2.00 approved, all-in $0.691).** 12 calls (plans 8 diagnostic / 4 naturalistic; realised 6 / 6), skeleton profile
  with every review fix, Sonnet author, Hydrogen LOW audit, Neon MEDIUM blind check. **7 of 12 accepted, audited and defect-free**
  (P1501-001, -005, -006, -008, -009, -010, -011). Stop rule: all five criteria PASS (0 hard-rule hits in accepted calls; 7/12 accepted;
  4 diagnostic calls with a realised plant accepted; Rs 9.9 per accepted call; blind preference 4 of 6 stable pairs, 6/7 stable).
  Catches in rejected calls: arg_agreement 2, private-detail leak 2, validator 2, promise 1. Items: 86 in accepted calls (64 validated).
  Page https://claude.ai/artifact/74pVhKZWPnKwD4Jtf9wHFm. STOPPED per the brief. Vertex key unrotated: rotate before any larger run.
- 2026-11-28: **B2 review fixes + self-improvement step 1 ($0.0215).** B2 re-scored: **4 of 12 clean (001, 004, 005, 011)**; 004 was a
  false rejection; 006 fails turn_order (owner item 11) although it is on the must_accept list (owner to decide). Truncation cause:
  the single-request author stopped at tool turns (not the output limit); continuation rule + completeness gate. Gate defect bank
  (tests/gate_kats, owner-only lists) and zen.qa.diagnose (after every batch) added; diagnose found all eight hand-found bugs on
  Phase B/B2, plus one new false positive (P1401-004 authority). Stutter rate 67-100% vs target < 20%. docs/V25_B2_REVIEW_AND_DIAGNOSE.md.
  STOPPED: no generation until the owner approves.
- 2026-11-28: **Phase B3 ($2.00 approved, all-in $0.846).** Pre-flight all pass. 12 calls (8 diagnostic incl. 2 RESCHEDULE+temporal,
  2 core faults; 4 naturalistic; realised 7 / 5). **7 of 12 clean (000, 001, 002, 003, 005, 007, 011) -> stop rule FAILS (needs 8)**;
  other criteria pass (0 hard-gate hits in accepted calls; 4 diagnostic with a realised plant accepted; Rs 12.1 per clean call; blind
  preference 3/6 = 50%; stutter 2/12 = 17%). Rejected: 004 heard_only (verified FALSE POSITIVE: the caller knew their own quote),
  006 ungrounded id (real), 008 agent wrote romanised Hindi (real; Hydrogen mislabelled it FP), 009 eta (verified FALSE POSITIVE, my
  gate: 6 mani = 18:00), 010 slot stated before lookup (real). Not re-scored after the fact (fixed stop rule). No discrimination probe.
  Salvage measurement (not counted): +25 items, all early-half; 139.4 vs 109.9 items/$. In-run diagnose had failed (nested event loop):
  fixed, FP check re-run ($0.0094). Page https://claude.ai/artifact/7zUfGeHLmMW4GZtbKmSdEj. STOPPED.
- 2026-11-29 **INCIDENT (second): production text sent to external models on 2026-11-23.** `production_labels/` labelled 358
  automotive calls with Gemini 3.7 flash, DeepSeek v4.1 flash (OpenRouter) and Sonnet. Aggregates kept; never re-run; generation now
  prefers the code-only situation-patterns aggregate.
- 2026-11-29: **B3 review fixes + production aggregates ($0).** B3 re-scored: **4 of 12 clean (000, 002, 003, 007)**. Result slots
  (code fills ⟦field⟧ from the latest result), result-fidelity / outcome / retry-key gates, ETA per turn, fragmented ids, caller
  knowledge, English number words, booking balance, no workshop-code plants; gate bank 22/7 green. Salvage (not counted): +88 items,
  167.8 vs 63.8 items/$. Three code-only production aggregates committed (caller cadence, number phrasing, situation patterns) and
  wired into generation; STT digit confusion pairs not derivable by code. docs/V25_B3_REVIEW_AND_AGGREGATES.md. STOPPED for B4 approval.
- 2026-11-29: **Phase B4 ($3.00 approved; all-in $1.194: main $0.789, A/B $0.403).** 12 calls + colloquial A/B. **4 of 12 clean
  (004, 005, 006, 007) -> stop rule FAILS** (clean 4 < 8; diagnostic with a realised plant accepted 2 < 4; Rs 19.7 per clean call > 15).
  Passes: 0 hard-gate hits in accepted calls; blind preference 3/4 stable pairs; stutter 1/12. All 8 rejections verified real: unfilled
  result slots for derived totals / item paths (001, 009: the new slot mechanism only reads raw result fields), clean value used after a
  planted confusion (000; Hydrogen mislabelled it FP), slot stated before lookup (003), false "error again" after OK (002), unsupported
  loan figure (008), outcome before lookup (010), delivery 6 vs 19:00 (011). Salvage (not counted): 36 items with floors. **Colloquial
  A/B: guidance ON preferred 3 of 4 pairs (all stable; n=4).** Page https://claude.ai/artifact/7bACSNgXPwJFVa1Y46vZJg. STOPPED.

## 2026-11-29 — zen-v3/1 and V3-T1 (STOPPED for owner review)
- v2.5 frozen (tag zen-v2.5-freeze, 02f6888): B4 review gates (field fidelity, false unavailability, promises, duplicate mutating calls, agreed-arg check, A2 arithmetic grounding); defect bank 31 must_reject / 8 must_accept green.
- zen-v3/1 (profile zen-v3; src/zen/engine/v3.py): Hydrogen caller with a code-verified beat queue, STT channel on every caller turn, Sonnet reference agent (deployer prompt, live sandbox tools, never steered), mechanical plants from code, 1-retry caller drift guard, 16 agent-turn cap. Blind check needs Neon AND DeepSeek to agree.
- Pre-flight: suite 1128 passed / 6 skipped; 12-plan mock 12/12 end to end (13–15 requests/call, est ₹3.2–3.7/call); A1 canary passed for Hydrogen, Sonnet, Neon, DeepSeek ($0.0043).
- V3-T1: attempt 1 stopped after 3 calls (empty inbound first message, outbound pickup, long turns); fixed; kept in v3-t1/attempt1. Final run: **1/12 accepted — stop rule FAILED**. Gate hits: script (English loanwords in native script) 8, agent turn length 7, promise 3, claimed success after a fault 3, validator 2, completeness 2, false unavailability 1. Agent median 21 words (p90 47); question-ending share 69% (limit 35%). Blind: 1 pair, both judges prefer the old call. Diagnose: most planned caller-act plants not realised.
- Spend V3-T1 + pre-flight all-in: $0.962 (cap $2.50). Page: https://claude.ai/artifact/LLsvJcmMDMFFWmvfJbysYA
- Open owner decisions: (1) script gate vs native-script loanwords (नंबर, செக்): gate rule or agent prompt; (2) low beat realisation: caller cue strength vs verify() strictness; (3) whether reference-agent failures (claimed success, promises) are rejects or benchmark findings.
- Vertex SA key unrotated (owner: admin-monitored; OK for experiments).

## 2026-11-29 — V3-T2 per-turn gating: FAIL → v3 PARKED; v2.5 oversample-and-filter is the production route
- 0/12 clean (fail threshold < 4). 9 calls stopped by per-turn gates after 2 retries (question rate 5, caller drift 4 — 2 of those 4 are false positives of the new drift check: car model missing from the caller-view text); 3 completed calls each fail an end-of-call gate. Spend $0.803 of $2.00. Agent p90 32 words (V3-T1 47); question share 0.574 (ref 0.28). Plants 6/14.
- Report: docs/V3_T2_PER_TURN.md · page https://claude.ai/artifact/X9n2Em6f24jwRTQEc5TFQj · run ~/zen_experiments/v3-t2. Stopped per the milestone; no tuning or rerun.

## 2026-11-29 — PRIVACY INCIDENT #3: production-derived text in GitHub export commits 2e2a314 and a38464d
- **What:** the GitHub export commits 2e2a314 and a38464d (pushed to github.com/sai-teja-project/zen-project) contained production-derived text:
  - registries/empirical/convozen_prod_sample_2026-11.json (customer speech fragments);
  - colloquial_register.jsonl and colloquial_sanitized.jsonl;
  - the Nov 22–24 screening and cplus run stores;
  - verify-opening;
  - 14 tests/fixtures/integrity traces.
- **How it was found:** a local 6-word overlap check against ~/zen_private_prod call turns, with system prompts excluded. No models were used and no text was printed.
- **Owner actions:** make the GitHub repo private, then delete and recreate it. Push nothing until the owner confirms the new repo exists.
- **Done:**
  - **Files moved:** 25 tracked dev files were moved to ~/zen_private_prod/repo_local (mode 700/600), untracked and gitignored, and symlinked locally so local code still runs. They are:
    - the 9 numbers-only references (kept local only, by owner decision);
    - convozen_prod_sample;
    - the 15 tests/fixtures/integrity files.
  - **Tests:** tests that need these files skip cleanly when they are missing.
  - **Export (sync-github/2):** allowlist only (configs/export_allowlist.txt).
  - **Gates:** before any commit or push, the export runs the 6-word production overlap check (scripts/prod_overlap_check.py) and secret-scan/2. Either one blocks on any hit.
  - **Push gate:** it pushes only the history-free branch gh-clean, and only once ~/zen_backups/GH_PUSH_ENABLED exists.
  - **Hook:** still paused.
- History: the dev repo's own local history still contains these files; it is not pushed anywhere.

## 2026-11-29 — GOLD-T1: FAIL (0/12 spotless), $1.78 of $8.00
- **Setup:** Neon HIGH agent and Opus caller; Opus + DeepSeek audit.
- **Lost calls:** 4 calls hit Vertex function-calling defects (a non-string enum; parallel function responses not grouped).
- **Other rejections:** audit 2, validator 2, authority 1, promise 1, completeness 1, caller drift 1.
- **Probe:** not run (no spotless calls).
- **Report:** docs/GOLD_T1.md. Stopped per the milestone.
- **Privacy:** the push still waits for the owner's recreated repo and a decision on the overlap rule (about 112 files share stock agent phrases).

### 2026-11-29 — INTEGRITY INCIDENT: proxy served Gemini for both DeepSeek aliases
- **What:** the LiteLLM proxy routed `deepseek-v4.1-flash-or` (profiles `-panel` and `-customer`) to Vertex `gemini-3.6-flash`
  (model group `gemini-3.6-flash-public`, host global-aiplatform.googleapis.com).
- **Since when:** first Gemini-served request 2026-11-29 14:17 (GOLD-T1b attempt-2 canary). The last OpenRouter-routed DeepSeek
  request was 2026-11-29 12:54 (GOLD-T1b attempt-1 canary).
- **Scope check:** all 2,545 completed DeepSeek-alias ledger rows across every experiment ledger, from 2026-11-19 to 12:54 today,
  carry `api_host: openrouter.ai`, a `gen-` (OpenRouter) response id and `verified_routing: true`. The only Gemini-served rows are
  3 canary requests (14:17–14:18 today). The canary refused them, and none fed a result. 113 further rows have no identity
  (failed or zero-cost requests).
- **Results marked family-rule-violated:** none. No earlier DeepSeek audit, judge, blind check, panel, KAT writer or candidate
  result was Gemini-served. The limit of the check: OpenRouter does not expose the upstream provider, so "DeepSeek" before 14:17
  is routing-verified (OpenRouter, pinned to deepinfra/fp8 where the profile sets it), not weights-verified.
- **Hold:** every DeepSeek alias is now refused for every role in `hygiene.check_alias` (integrity hold), unless the process runs
  canary-only (`ZEN_DEEPSEEK_CANARY_ONLY=1`). The hold lifts only when the model check verifies a real DeepSeek route.
  Evidence: docs/GOLD_T1B.md, section 1.

### 2026-11-29 — GOLD-T1b FINAL: FAIL; GOLD line closed
- **Result:** 3 of 12 spotless after the post-hoc gate fixes (002, 006, 010). Under the gates as generated, 1 of 12 (010).
  The probe was not run (it needs at least 6).
- **Post-hoc fixes:** s2-batch/1 (implements the approved criteria), hour-words/3 and tool-args-dialogue/5 (call 005). Each has a
  KAT. Amendment 4.
- **Reported, not fixed:** 008 is a gate false positive (an offered callback, in the callback branch of the promise gate). 009 is a
  real agent error (offered to send, then never sent).
- **Batch metrics (spotless calls):** p90 32 words (≤ 38), question-ending rate 0.348 (≤ 0.35), over 23 turns.
- **Blind check (Opus only):** 3 of 4 stable pairs preferred GOLD-T1b. Call 003 lost.
- **Spend:** $5.89 across all GOLD-T1b ledgers ($10.00 cap), $1.96 per spotless call. Neon's price is ASSUMED.
- **Limitations:** single-family auditing (Opus only). DeepSeek is on integrity hold. No validation claims.
- **Docs:** docs/GOLD_T1B.md and docs/GOLD_FINAL_SUMMARY.md. Page: https://claude.ai/artifact/WhzACw9ejdkw1RVji3zkDs.
- **Status:** this is the last run in the GOLD line; no further cycles. The push still waits for the owner's recreated repo.

### 2026-11-29 — GOLD-T1b re-score (c), amendment 5: FAIL (final)
- **Counts:** 5 of 12 spotless on count (c) (002, 003, 005, 006, 010). Count (a) as generated: 1. Count (b) after amendment 4: 3.
  All fixes are post-hoc measurement fixes.
- **Amendment 5 fixes:** audit-context/1 (scenario workflow and policies in the audit; identity check only when required),
  blind-report-only/1, promise/5 (callback offers). Each has a KAT.
- **Batch metrics, count (c):** p90 31 words (met); question-ending rate 0.415 (above the 0.35 limit).
- **Probe:** not run, because count (c) is below 6.
- **Audit variance:** fresh Opus audits changed findings on 007, 008 and 011.
- **Spend:** $6.22 in total ($10.00 cap), $1.24 per spotless call on count (c). Neon's price is ASSUMED.
- **Status:** the GOLD line is closed; no new generation.

## 2026-11-30 — PRIVACY INCIDENT #4 (rule-triggered; owner to classify): redaction check on the GOLD-T1b replay
- **Trigger.** The owner's rule: stop if any redacted string of more than 5 words, or one appearing in fewer than 5 production calls,
  reached an external model. Here 14 distinct strings were redacted, 29 times in all. 12 of them reached an external model, through
  the agent system prompt and tool results. One of those is 9 words long, and all 14 appear in **0** production call records. The
  rule is therefore met on its literal wording.
- **Counts only (no text):**
  - shapes: 10 sandbox timestamps (1 word), 2 plan identifiers (1 word; never sent to a model), 1 complaint issue (4 words),
    1 job-card item description (9 words);
  - sources: all 14 are sandbox records, tool results or plan fields; none came from the deployer prompt, colloquial guidance,
    caller style, situation text or a call turn;
  - where they matched: only `~/zen_private_prod/repo_local/tests/fixtures/integrity/*.json`, 14 synthetic `SYN-*` traces moved
    there in incident #3;
  - each string also occurs in 93–326 git-tracked repo files (synthetic datasets, configs/sampling, benchmark versions).
- **Assessment (owner decides).** These are synthetic sandbox and template values that the redactor matched because copies sit in
  private test fixtures. No production call contains them. It looks like a redactor false positive, not production text in prompts.
- **Proposed fix:**
  - (a) Count a string as production-sourced only if it appears in a production call record and in no git-tracked file.
  - (b) Add a pre-send guard at the provider choke point: refuse and log any request containing a production string (more than
    5 words, or fewer than 5 production calls).
- **Held:** snapshot publication and CK-1 wait for owner approval.

## 2026-11-30 — LIVE-VIEW v2 (diagnostic panels) and amendment 6 (tightener scope); no spend
- **live-diagnostics/1:** `zen diagnose` builds a bundle of every panel's data per run, and the viewer has 21 tabs. Applied to
  the GOLD-T1b replay; its "not recorded" panels are listed in docs/LIVE_VIEW.md.
- **Amendment 6** (docs/amendments/2026-11-30-amendment-6-tightener.md):
  - question-share tightening is off; the question rate is a batch metric only;
  - length tightening never rewrites an identity, safety, consent or choice question;
  - 10 of the 12 GOLD-T1b calls are tightener-affected;
  - in 009 the promise_without_action finding sits on a rewritten turn that lost its consent / offer question (corrected under
    commitments/2; the earlier offer→commitment reading was a commitments/1 misread);
  - the counts are unchanged: (a) 1, (b) 3, (c) 5.
- **call-id-refs/1:** agent requests carry the call ID.
- **Held:** CK-1 and the snapshot publication wait for the owner's decision on privacy incident #4.

## 2026-11-30 — Before GOLD-T2 (no spend)
- **Incident #4:** the owner classified it as a false positive. Fix:
  - prod-index/1: a string counts as production-derived only if it is in a production record and in no git-tracked repo file;
    `keys/` and the synthetic test traces are excluded;
  - privacy-guard/1 runs at the provider choke point before any request is sent;
  - re-check on GOLD-T1b: 0 redactions; 0 of 234 sent texts contain production text.
- **Viewer:**
  - handles many browser tabs at once: SSE heartbeat, 10-minute stream lifetime with Last-Event-ID resume, disconnect detection,
    file reads in worker threads, single-flight diagnostics, a 3-tab self-test;
  - `/watch`: plain HTML under 200 KB, auto-refreshing;
  - GOLD-T1b review page published: https://claude.ai/artifact/S6NyWXp5hP1z4GTxXzZUht
- **beat-verify/2:** event plants are verified over the whole call. GOLD-T1b 000, 004 and 008 tool faults were verifier misses.
- **commitments/2:** commitments/1 false-positive rate was at least 41% on GOLD-T1b. Workflow steps: about 30% likely false positives
  among those detected as happened. Both are diagnostics only.
- **STT vs production:** script shares are within the production 95% CIs. Callers speak longer than production: median 12 vs 7 words,
  and turns of ≤2 words are 0.04 vs 0.24 in Tamil. Recorded as a GOLD-T2 known limitation; the STT channel is unchanged.
- **GOLD-T2 prepared:**
  - plans pinned to GOLD-T1b's realised worlds, variants and personas (verified offline: 12/12 identical);
  - dress rehearsal with mock models: 12 calls, completeness check green.

## 2026-11-30 — GOLD-T2: 4/12 spotless ($3.70 of the $6.00 cap); report only
- **Setup:** the same 12 configs as GOLD-T1b, with pinned worlds and personas, under amendments 6 and 7. Full live recording;
  completeness check: all 6 pass. Report: docs/GOLD_T2.md.
- **Spotless:** 003, 006, 008 and 011.
- **Failures by source:**
  - agent: 4 (004 and 005 by the audit; 007 summary claims; 010 per-turn promise);
  - gate false positive: 2 (000 unit conversion; 002 caller's own record values);
  - engine: STT channel number words (001, 002), and the 009 proxy 401, after which 009 was never generated.
- **Invariants:** protected questions intact 12/12 (GOLD-T1b: lost in 10/12). Turn length is within the reference (p90 33 vs 38).
  The question rate rose to 0.69 (reference 0.28) with question tightening off.
- **Known limitation:** caller turns are about twice production length (Tamil median 13 vs 7, CI 5–7).
- **Incidents during the run:**
  - privacy-guard/1 refused a caller request carrying an agent-written phrase that matches 4 production records;
  - the owner authorised a narrower guard: amendment 7, privacy-guard/2, which checks injected material only;
  - the cap was raised to $6.00.
- **Review pages (public, owner's choice):** viewer https://claude.ai/artifact/UW4R4YXT6CZ1jqb1ZXxBoq ; watch
  https://claude.ai/artifact/DJhzkrL6nkDguEh7dTVHbk
- **CK-1:** on hold until the owner reviews GOLD-T2.

## 2026-11-30 — GOLD-T2 owner review: true sources, gate defects (report only)
- **True sources of the 8 rejections:** 5 gate false positives (000, 001, 002, 007, 010), 2 audit-reported agent findings (004, 005),
  1 engine failure (009: proxy 401). The stored verdicts are unchanged; the count stays 4/12.
- **Seven gate defects** are documented with evidence and proposals in docs/GOLD_T2.md; none applied:
  - the promise gate ignores an earlier successful send, and its retry caused a duplicate send that was rolled back;
  - result fidelity checks only the last tool result;
  - early-close forces "anything else?" after a successful transfer, contradicting the deployer prompt;
  - tool_arg_unsupported misses unit conversion and cross-script paraphrase;
  - heard_undelivered ignores the caller's own view;
  - stt_number_words contradicts the channel's keep-as-words rule;
  - the evidence panel lacked argument values: fixed (gate-evidence/2).
- **009 rerun blocked:** the LiteLLM proxy is up but rejects authentication (401 on planner, caller and audit aliases). $0 spent; the
  rerun is pending until the proxy is fixed.
- The final viewer and diagnostic_bundle.json are published under this session's account
  (https://claude.ai/artifact/UW4R4YXT6CZ1jqb1ZXxBoq).

### 2026-11-30: amendment 8 (gate fixes), GOLD-T2 re-score, GOLD-T3 specified (no spend)
- **Amendment 8** fixes the seven GOLD-T2 gate defects:
  - promise/6, fidelity/2, early-ending/2;
  - tool-args-dialogue/6: unit conversion, and own-action status in summaries;
  - heard-only/2: the caller view is known to the caller; v3 stores `side.caller_view`;
  - stt-number-words/2: the channel's keep-as-words rule;
  - prod-index/1.1: gate-KAT fixtures don't weaken the index.

  The amendment adds 24 KATs from the stored GOLD-T2 traces (tests/gate_kats/test_fp_t2.py), and true positives are kept. LISTS.yaml
  is untouched, and the must_reject / must_accept bank passes.
- **Correction:** GOLD-T2 call 000 is an agent finding, not a gate false positive. The caller's "7 years" came after the 84-month call,
  as a rejection.
- **GOLD-T2 re-score** (scripts/gold_t2_rescore.py, RESCORE_A8.json; no new audits):
  - (a) 4/12 spotless as generated;
  - (b) 4/12 spotless after amendment 8, plus 3 gate-clean but unaudited (001, 002, 007) and 010 incomplete (stop cleared; needs
    regeneration);
  - rejected: 000, 004, 005; 009 is an engine failure.
- **GOLD-T3** is written in docs/GOLD_T3.md and not started:
  - ≥ 9/12 spotless;
  - batch p90 ≤ 38 words and question rate ≤ 0.35;
  - protected-question and caller-view invariants green;
  - same 12 configs and models; $5.00 cap.

  Blocked on the proxy 401 and the owner's go. The question-rate criterion is expected to fail (GOLD-T2: 0.688).

### 2026-11-30: GOLD-T2 question-rate analysis; amendment 9 proposed (no spend)
- **docs/QUESTION_RATE_T2.md:** question-mix/1 (analysis only) plus a new production aggregate (question_kinds_v1.json, counts only).
  - The 0.28 reference is dominated by Marathi calls. Hindi + Tamil production runs at 0.452 (automotive 0.61).
  - Against language-matched production, GOLD-T2's excess (+0.236) is mostly consent: 0.260 vs 0.039 per turn. 16 of 25 are unprompted
    offers, and 11 follow another consent turn.
  - Check-in filler: 0.094 vs 0.029.
- **Amendment 9 (PROPOSED, not applied):** a filler-only limit of ≤ 0.040 (hi + ta production 95% upper bound), with alternatives.
  GOLD-T2 fails it. GOLD_T3.md is unchanged.
- **Audits of 001, 002, 007:** estimated at about $0.10 (≤ $0.15 with a model check). Not run; blocked by the proxy 401.

### 2026-11-30: REF-2 production reference (no spend; code only)
- **docs/REF2.md; aggregates in production_aggregates/ref2_*_v2.json.**
  - Source: local extracts of the production Mongo. A fresh pull wasn't possible (no tunnel); scripts/ref2_pull.py is untested.
  - Good-call rules are fixed in code (ref2-good-call/1, committed first).
  - hi/automotive has 101 good calls. Tamil has no automotive evidence (2 good), so it falls back to Tamil service domains and is
    report-only.
- **The old 0.28 reference is not Marathi:** it is Hindi language-learning calls. Hindi automotive question-ending rate: 0.596
  (0.555–0.639).
- **GOLD-T2 Hindi's question rate (0.622) is inside that range.** It is above production on consent (0.244 vs 0.040), unprompted offers
  (0.111 vs 0.004) and repeated consent. Caller median is 19 words vs 5.
- **question-mix/2:** "other" is under 9% in every slice.
- **CLAUDE.md:** the "ranges, never targets" principle is added.
- **Amendment 9 v2 (PROPOSED):** Hindi question rate by CI overlap, plus a limit on unprompted offers. Tamil is report-only.
  Superseded: v1.
- **REF-2 follow-up (owner rules: fallback; quality over quantity):**
  - Exact good counts per slice are reported, zeros included.
  - Low-n slices are labelled "indicative only", with conservative intervals (Wilson per call, or the range across calls).
  - Zero-good slices have no reference and no substitute.
  - "All calls" are labelled "not a reference".
  - Identity, consent and safety rates are policy-governed (never pass/fail).
  - Tamil stability is tested only between domains with >= 30 good calls. Only real estate qualifies, so all Tamil statistics are
    report-only. The literal reading (24 eligible) is recorded for the owner's decision.

### Incident #5 (2026-11-30, REF-2): production metadata values printed into the working session
- **What:** while profiling the local production extracts for REF-2, one exploratory command printed the most common values of
  metadata fields from `~/zen_private_prod/agent_sample.jsonl`, instead of counts only. Values from 82 fields were printed (at most 8
  per field; 353 values in all). They include:

  | Field | Values printed | What they are |
  |---|---|---|
  | user_name | 8 | person names |
  | rm_name | 8 | staff names |
  | account_number | 6 | account-number fragments, in scientific notation |
  | alternate_number, X-vaani_caller_id | 5 | phone numbers |
  | X-convozen-vaani-caller-id | 5 | caller-ID numbers |
  | street, localityName, Society Name, preffered_project | 8 each | addresses, buildings and projects |

  The rest were product, price and status fields.
- **Where it went:** only the assistant session's tool output (this conversation). Nothing was written to the repo, artifacts,
  aggregates, commits or bundles, nor sent to any other external service. No call text was printed.
- **Cause:** a field filter that matched any short metadata value instead of an allowlist of non-personal keys.
- **Fix:** from then on, every production-side command printed counts only. REF-2's code reads only call turns, duration, date and
  direction, and the aggregate files were scanned (0 Indic-script strings, no free text). Reported to the owner at the time.
- **Status:** logged; no further action unless the owner asks for one.

### 2026-11-30: offer sources; amendment 9b and 10 proposed (no spend)
- **docs/OFFER_SOURCES_T2.md.** Of 12 GOLD-T2 unprompted offers, 4 are invited by our deployer text ("Offer a written quotation",
  "Offer to send the payment link…"), 1 conditionally with its condition not met, and 7 are not invited (all 4 transfers among them).
  Of 11 back-to-back consent asks, 1 is invited and 10 are not. No coaching text, tool description or revision note invited any of
  them.
- **Amendment 9b (PROPOSED):** GOLD-T3 criterion 2 becomes Hindi agent p90 ≤ 49 (REF-2 hi/automotive 46, CI 42–49; one-sided; GOLD-T2
  passes). It lists every dependent of the old pooled reference with old and new values: tightener multi_part 38 → 54, diagnostics
  38/0.28 → 46/0.596, v2 realism gate, register, planner. None is changed.
- **Amendment 10 (PROPOSED):**
  - implemented behind `ZEN_CALLER_REALISM` (off): REF-2 caller length bands per turn, plus a Hindi per-call STT recogniser mode;
  - the free mock rehearsal with the flag on puts Hindi in range: caller median 6 (CI 4–6), romanised 0.758, native 0.212;
  - Opus compliance is untested.
- **GOLD-T3 waits for:** the owner's decisions on amendments 9 (v2 and 9b) and 10, and the proxy fix.

### 2026-11-30: amendments 9 v2, 9b and 10 APPROVED; GOLD-T3 ready, waiting for the proxy fix
- **docs/GOLD_T3.md** updated:
  - criterion 2: Hindi agent p90, batch CI lower bound ≤ 49;
  - criterion 3: 3a Hindi question rate overlaps 0.555–0.639; 3c Hindi non-instructed unprompted offers, CI lower bound ≤ 0.009;
    3b and 3d reported;
  - Tamil report-only;
  - caller realism on;
  - REF-2 frozen at ref2/1.
- **Report additions (owner):** plants vs GOLD-T2, Opus caller adherence to the length bands, and agent errors by source vs GOLD-T2
  (as generated and after the amendment-8 re-score), each tagged when it follows a fragmentary caller turn or native-script STT.
  Built in `scripts/gold_t3_report.py`; dry-run on GOLD-T2 against itself, and adherence on the free rehearsal.
- **Run manifest** records caller_realism and the reference version. The caller records its word count next to each planned band.
- **Run script:** `~/zen_experiments/gold-t3/run.sh`, not started. GOLD-T3 waits for the LiteLLM proxy fix and the owner's go.

### 2026-11-30: amendment 11 (caller fixes), amendment 12 proposed, adjudication validation ($0.89)
- **Amendment 11:**
  - caller-parse/2 strips wrapper tags; markup-gate/2 allows only hangup/end_call;
  - address-gate/2 makes native titles whole-word (GOLD-T3 006 was a gate false positive: "सर" inside "तीसरी");
  - per-turn caller checks for markup, gender address and repeats of answered questions;
  - 7 KATs from GOLD-T3; a replay over 306 stored caller turns flags exactly 002 E43 and 011 E42;
  - [noise] options (B, an STT gap, recommended; not changed);
  - REF-2 metadata pseudo-turns found (~10% of production caller turns; skew caller length; fix proposed, not applied).
- **Amendment 12 (PROPOSED):** semantic gates flag and a 3-vote Opus adjudicator decides; deterministic checks stay hard.
- **Validation:** 23/23 agree with pre-registered labels (21 false positives cleared, 2 real controls kept); $0.89; real-error recall
  untested.

### 2026-11-30: amendment 13 (owner decisions) and amendment 12 validation part 2 ($1.42); amendment 12 ADOPTED (not implemented)
- **13a tenure-option/1:** an unrequested tenure is allowed only when it is stated and offered for a stated budget. GOLD-T2 000 and
  GOLD-T3 008 are now allowed, and validation 1's two "real" controls are relabelled as false positives.
- **13b REF-2 ref2/2 without metadata turns:**
  - Hindi caller median/p90 5/24 → 4/17; Tamil 4/21 → 3/9;
  - Hindi script 0.775/0.184 → 0.738/0.217;
  - Hindi agent p90 46 → 43 (future limit 47);
  - caller_realism_v2 re-derived.
- **13c:** [noise] becomes an STT gap.
- **Validation part 2:** recall 17/18 (seeded 15/15, real 2/3), specificity 14/15, so amendment 12 is ADOPTED by the owner's rule.
  - Misses: REAL-3 (a borderline label), FP-15 (my evidence packaging lacked the next agent turn).
  - The implementation is pending.

### 2026-11-30: amendment 12 implemented; GOLD-T4 PASS (10/12 spotless, $5.79)
- **adjudicate/1 in the engine:** semantic gates flag and a 3-vote Opus majority decides; the drift check runs at the start of every run;
  flags and votes show in the viewer. The rehearsal passed.
- **GOLD-T4:** all 5 criteria pass. Drift check 17/18 recall and 15/15 specificity. 17 flags, all cleared (reviewed: all correct);
  0 per-turn agent retries.
- **Non-spotless:** 000, a false positive of amendment 11's caller repeat check (generic question words); 004, an agent repeat (audit).
- **Gaps (reported):** call length 25 vs 17 turns; offers 0.05 vs 0.003.
- The native-review export has 20 items.

### 2026-11-30: amendment 14 (call endings); GOLD-T4 re-scored 8/12 (FAIL); change-review rule; test-env/1
- **Amendment 14:**
  - call-ending/1: cap without the goal action, or no agent closing, makes a call incomplete;
  - completeness/3: a planned drop must really happen;
  - lifecycle-ending/2: hard, and fires only on real non-endings;
  - audit-gate/7: + task_unresolved, policy_step_skipped;
  - 14(d), the per-type turn cap, is proposed only.
- **Re-scores:** GOLD-T4 10/12 → 8/12 (007, 011 cut at the cap with no dispatch); GOLD-T2 4/11 → 3/11; GOLD-T3 unchanged.
- **Owner rule:** a private change-review page before every commit (scripts/change_review.py, diff2html vendored). The review of
  amendments 11–14 is at https://claude.ai/artifact/FJbAjXHmX3koUVgbaTqNEV.
- **test-env/1:**
  - private data is linked into worktrees by scripts/link_private_data.py, from ~/zen_private_prod/repo_local (production
    aggregates) and ~/zen_private_data/repo_local (non-production private data, kept outside the privacy index);
  - full suite: 1335 passed, 0 failed, 13 skipped (recorded reasons).
- **GOLD-T5:** spec in docs/GOLD_T5.md; 12 configs pinned (seed 2601). It waits for owner decisions: planned drops, the hand-off
  reading of criterion 1b, and the budget.

### 2026-11-30: incident #4 addendum (GOLD-T4 001) and incident #3 status
- **Incident #4, owner classification (2026-11-30):** GOLD-T4 P2001-001, invariant "no production text in external requests",
  turn 1 is a **FALSE POSITIVE**. The agent generated a 7-word stock greeting phrase, 28 characters, found in 8 production records.
  It is in no prompt or colloquial guidance, contains no names or digits, and occurs in no other GOLD call. (Counts only; no text.)
- **Incident #3:** still open on one item, the owner's confirmation of the recreated GitHub repo before the gh-clean push.
  Everything else is closed; see amendment 15 §5. The colloquial clean-up removed 5 cleaned and 6 raw entries.

### 2026-11-30: GOLD-T5 FAIL (7/12 spotless; distinct realistic gold calls ≈ 5–6), $5.86 of $7.00
- **Result:** 7/12 spotless, so criterion 1 fails; criteria 1b, 1c and 2–6 pass. Drift check 1.0 / 1.0.
- **What qualifies the 7:**
  - 2 read-back misses in the detector sample (003, 009);
  - 007's world error (a UP location in a TN call);
  - 000 and 008 share one world;
  - 009/010 have identical amounts.
- **Other findings:**
  - an evidence-truncation bug in per-turn adjudication (009 a5/a6);
  - 010 is a validator false positive;
  - 011 is real: the agent wrote Tamil in Latin script.
  - 001's production-text red is UNCLASSIFIED (owner).
- **Post-run fixes ordered by the owner:**
  - 1 world builder; 2 localisation; 3 planned outcome. Stop after these and show the evidence.
  - Then 4 STT script per call, 5 normaliser, 6 010 validator, 7 display.

## 2026-12-02 — STATUS REPORT (full detail: docs/STATUS_2026-12-02.md; no spend, no code change)
- **Where we are:** milestone M-META stopped at Track A slice approval (24 items, 11 flagged, dry compile 0/8, $4.06 of $6); GOLD line has no passing batch (T4 8/12 after A14, T5 7/12); screening Option F′: baseline pair accepted for exploration only, wave 1 (cached-Opus caller) run, paused for review ($7.42 of the $12 cap used).
- **Since 2026-11-30 (this log had stopped at GOLD-T5):** amendments 15–25 (private data, invariant detectors, post-T5 fixes 4–7, M-META A1–A8, business-flow, slice rules, scenario graph, screening validity, cache probe/preflight, wave-1 setting), M-META Phase 0, pilot and re-pilot, Track A slice, screening phase 1, Opus cache probe, adjudicate/2 drift check (recall 0.944, specificity 1.0; REAL-3 unanimous miss), baseline pair, wave 1.
- **Production route today:** zen-v3 GOLD two-model engine (Opus caller, Gemini 4 Neon agent HIGH, Neon tightener LOW, Sonnet planner, Opus audit/adjudicator/judge), env `ZEN_V3_GOLD=1`. The 2026-11-29 "v2.5 is the production route" entry is superseded.
- **QUALITY_FLOOR/1 (provisional)** is in `registries/evaluation/quality_floor.yaml`: GOLD-T5 spotless 7/12, 0 hard-gate hits in accepted, plants 18/19 (beat level), hi realism 13/30 inside band, ₹80.6 per spotless. Tolerances are proposed, not applied.
- **Open:** GitHub repo is public (push withheld); no second judge family; keys unrotated; discrimination pilot not run; armed-but-unapplied stt_confusion defect (post-screening); wave 2 and 3 awaiting review and owner go.
- **Next concrete milestone:** owner review of wave 1 and of the quality-floor tolerances; then wave 2 (≈ $1.17) only on an explicit go.

## 2026-12-02 (later) — owner decisions, merge, confusion-application fix (docs/STATUS_2026-12-02.md section 8; ₹0)
- QUALITY_FLOOR/1 approved (realism: no core statistic may get worse and the realism verdict must rise; planted realisation counts application-verified plants only). `wt_trackb` discarded. `screen/stage1` merged into `dev/api-engine` (one tree); `feat/m-meta-slice` unmerged.
- Amendment 26: stt_confusion beats are realised only when the corruption is applied (beat-verify/3). GOLD-T5 plant realisation re-scored 1.000 → 0.889 (16/18); A04.S01 realised 3 → 1. GOLD is a named profile (`zen-v3-gold`); `ZEN_V3_GOLD` is a deprecated shim.
- Reference-agent over-asking diagnosed offline: consent questions 23% of turns (production 3%), only 13% required before a guarded action; cause = conflicting prompt instructions (`VOICE_STYLE` hands the floor back with a question vs `AGENT_NOTES` "most turns do not end in a question"). One prompt fix proposed, not applied.
- Next: owner review of the proposed prompt fix and of the M-META → GOLD wiring plan (offline steps first); wave 2 only on an explicit go.
- 2026-12-02 (addition to C): usage audit of every resource the GOLD prompts load (STATUS 8.7.1): colloquial skills fully used (hi 12/12, ta 16/16) but carry expression only; REF-2 question-kind rates, the consent list, agent-rules/1-2, knowledge_block and the spoken-number rule are connected but not wired into the GOLD agent. Two candidate over-asking fixes compared offline (8.8): recommend (b2) resource-grounded (remove the conflicting VOICE_STYLE clauses, wire agent-rules/2 and a REF-2 hi aggregate line into the v3 agent); paid pooled test needs an owner budget (≈ $20–24 for control vs (b2), hi+ta, 40 plans). Caller terseness traced to move-agnostic length bands plus conflicting caller instructions; fix proposed, not applied.
