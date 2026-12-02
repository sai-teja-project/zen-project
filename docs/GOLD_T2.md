# GOLD-T2: one fully instrumented run (report only; 2026-11-30)

**Result: 4 of 12 spotless** under the current gates and the blocking Opus audit (with workflow and policy context). That is 4 of the
11 calls generated; P2001-009 was never completed (proxy authentication failure; the rerun is blocked by the same outage). Spotless
calls: 003, 006, 008, 011.

**True sources of the 8 rejections** (000 corrected 2026-11-30; see below):
- 4 gate false positives: 001, 002, 007, 010;
- 3 agent: 000 (an unrequested tool argument; the gate was right) and the audit findings 004 and 005;
- 1 engine failure: 009.

The seven gate defects below are fixed in **amendment 8**. **Re-score** (in code, no new audits): (a) 4/12 spotless as generated;
(b) 4/12 spotless after amendment 8. In (b), 3 calls are gate-clean but not audited (001, 002, 007), 010 is incomplete (needs
regeneration), and 3 are rejected (000, 004, 005). See "Re-score under amendment 8".

GOLD-T1b on the same configs: (a) 1/12 as generated; (c) 5/12 after the amendment-5 re-score.

This is a study run: no tuning and no rerun. The run is complete-recorded: all 6 completeness checks pass.

Review pages, both public by the owner's choice:
- full viewer with `diagnostic_bundle.json`: https://claude.ai/artifact/UW4R4YXT6CZ1jqb1ZXxBoq
- watch page: https://claude.ai/artifact/DJhzkrL6nkDguEh7dTVHbk

## Setup
- **Calls:** the same 12 configs and seed (2001) as GOLD-T1b. Each call is pinned to GOLD-T1b's realised world, variant and persona
  (world-pin/1; verified offline: 12/12 identical worlds and prompt context).
- **Models:**
  - agent: gemini-4-neon at HIGH thinking, with live sandbox tools;
  - caller: Claude Opus 5.5;
  - storyline planner: Sonnet;
  - blocking audit: Opus 5.5 with audit-context/1.
- **Fixes in force:**
  - amendment 6: question tightening off; length tightening never rewrites an identity, safety, consent or choice question;
  - beat-verify/2, commitments/2 and call-id-refs/1;
  - amendment 7: privacy-guard/2 and projection/3.
- **Recording:** full live recording (every request and response, prompts, caller view, beat queue, STT rules, per-turn gate
  evaluations, tightener originals, raw audit output). **Completeness check: all 6 pass.**
- **Budget:** $6.00 hard cap, raised from $5.00 by the owner during the run.

## Run history (every attempt kept with its own ID)
1. **09:48, first start.** The pre-flight check and the model check passed.
   - P2001-000 completed.
   - P2001-001 attempt 1 was refused before sending by privacy-guard/1. The agent model had written a 7-word phrase that also
     appears in 4 production records, and the caller prompt carried it forward. Nothing we inject contained production text.
   - The operator stopped the run during the P2001-002 start, pending the owner's decision. The owner answered "authorised";
     amendment 7 records the change to privacy-guard/2.
2. **09:59, resume** from P2001-001 under the $5.00 cap.
3. **10:00, stop and restart.** The owner raised the cap to $6.00, so the run stopped at 10:00:42 (P2001-001 attempt 2) and
   restarted at 10:01 with the new cap.
4. **10:01 to 10:35:** calls 001 to 011.
   - P2001-009 attempt 1 failed at caller turn 6: HTTP 401 "Authentication Error, All connection attempts failed" from the LiteLLM
     proxy.
5. **10:47, 009 rerun (owner).** The model check refused the run: the planner, caller and audit aliases all got the same 401, and $0
   was spent. The proxy is up but rejects authentication. The rerun is pending until the proxy is fixed.

## Per call: verdict, first rejecting check, true source (revised with evidence, owner review 2026-11-30)
Each source was checked in code on the stored traces and the live recording (prompts, caller views, gate evaluations). No model
calls were made, and the stored results are unchanged. This table supersedes the first version of this report: 001, 002, 007 and
010 were first classified as engine or agent failures. The rejections stand as recorded; this table attributes them.

| Call | Verdict (as recorded) | First rejecting check | True source | Evidence |
|---|---|---|---|---|
| 000 | rejected | validator `tool_arg_unsupported` (E33) | **agent** (corrected; first listed as a gate false positive) | `get_emi_quote.tenure_months = 84`. At E31 the caller asked for an EMI under ₹25,000; the agent chose an 84-month tenure itself. The caller's "No, 7 years too long for me. Only 5 years" comes *after* the call (E36), as a rejection. The value was not said before the call, so the gate was right. The first version of this table read E36 as the source, which was wrong. |
| 001 | rejected | stt_channel `stt_number_words` (E21) | **gate false positive** (rule conflict) | The caller said "एक minute", an idiom for "one moment", not a quantity. The STT channel's own rule keeps number words in some turns (`keep_as_words` = True here), so it output "ek minute" as designed, and the validator rejected it. The channel followed its rule; the validator contradicts it. |
| 002 | rejected | heard_only `customer_heard_undelivered` (E13); stt_channel `stt_number_words` (E11) | **gate false positive** (both) | heard_only: the flagged value is ₹13,65,000. The caller model never received the undelivered part of the cut agent turn: none of its requests contain it, because the barge-in passes only the delivered part. The amount is in the caller's own situation (its system prompt lists the loan as "13,65,000"), and the gate does not count caller-view values as known. stt: "3 लाख 27 हज़ार" was kept as words by the channel's own rule (`keep_as_words` = True), the same conflict as 001. |
| 003 | **spotless** | - | - | - |
| 004 | rejected | audit G3 `private_detail_used` | **agent** (audit-reported) | The transfer summary calls a household member "wife"; the caller only named her. Taken as reported; not re-checked against the turns. |
| 005 | rejected | audit S4 `unanswered_request` | **agent** (audit-reported) | A balance breakdown on WhatsApp, asked for three times, was never sent or declined. It matches the open commitment in the diagnostics. Taken as reported. |
| 006 | **spotless** | - | - | See the early-close finding below. |
| 007 | rejected | validator `tool_arg_unsupported` (E24) | **gate false positive** | `transfer_to_human.summary`: the flagged claims (phone battery at 30%, "just past" the toll, the destination workshop, "cover check completed", "not yet consented") were all said by the caller in Tamil or code-mixed speech: battery and 30% at turn 6, Neelambur toll and "crossed" at turns 3 and 6, the workshop at turn 4, hazard lights at turn 2, the coverage check done by tool. The validator does not match a Tamil paraphrase inside an English summary. (The first version of this report called this an agent error; that was wrong.) |
| 008 | **spotless** | - | - | - |
| 009 | not generated | proxy HTTP 401 | **engine** (infrastructure) | Attempt 1 ran to caller turn 6 (`P2001-009-c6`) and then got `HTTP 401 Authentication Error, All connection attempts failed` from the LiteLLM proxy. Rerun (owner, 10:47): the model check refused it, because planner, caller and audit requests all failed with the same 401 ($0 spent). The proxy is up (health 200) but rejects authentication; whoever runs the LiteLLM proxy needs to fix it. Rerun pending. |
| 010 | rejected | per-turn `promise` (E29), agent turn 5, after 3 retries | **gate false positive** | The phrase: "WhatsApp confirmation यहाँ से भेज दी है, थोड़ी देर में आ जाएगी" ("I have sent the WhatsApp confirmation from here; it will arrive shortly"). That is a past-tense report of a completed send, not an offer or a future promise. `send_document` succeeded at agent turn 4 (DOC-0001), but the per-turn gate looks only at the current turn's tool calls. Retry 2 sent the document again (DOC-0002), and the `tool_schema` gate rejected that duplicate. The rollback removed it, so the duplicate is not in the final call. |
| 011 | **spotless** | - | - | - |

**Failures by true source** (stored verdicts unchanged):

| Source | Calls |
|---|---|
| Gate false positive | 4 calls: 001, 002, 007, 010 |
| Agent | 3 calls: 000 (tool argument, checked in code), 004 and 005 (audit-reported, not re-checked) |
| Engine (infrastructure) | 1 call: 009 |
| Caller, STT channel, tightener, normaliser, audit false positive | 0 |

Under the run's own rules the count is **4 of 12**. Four rejections are gate false positives. Those calls (001, 002, 007, 010) never
reached the audit, so it is unknown whether they would be spotless.

## Gate defects found (fixed in amendment 8; stored results unchanged)
Amendment 8 (docs/amendments/2026-11-30-amendment-8-gate-fixes.md) fixes items 1, 2 and 4–7 and the 007 summary case, each with
known-answer tests. Item 3 was fixed earlier (gate-evidence/2). Item 5's unit-conversion fix does not change 000 (see the correction
above).
1. **Promise gate (E29) ignores an earlier successful send** (010). promise_turn_issues looks only at the newest turn, so a truthful
   "I have sent it" after a send in an earlier turn fails. Its retry note then pushes the model to send again: a duplicate send in
   retry 2, caught by `tool_schema` and rolled back. **Proposal:** a send promise is fulfilled by any successful `send_document` /
   `send_quotation` earlier in the call; a past-tense report of a completed send is not a promise.
2. **Result fidelity checks only the last tool result of the turn** (000, agent turn 2). The turn made two calls: SX returned a 404
   and SX(O) returned OK. The agent correctly said SX was unavailable, but the gate compared that claim with the last result (OK) and
   failed it. Retry 2 passed only by rephrasing the same fact. **Proposal:** check every claim against all tool results in the turn,
   and match an "unavailable" claim to the result of the call it is about.
3. **The gate-evidence panel lacked the argument and value for end-of-call validator failures.** Fixed in the viewer
   (gate-evidence/2): the panel re-runs the validator code on the stored trace and shows the event, tool, argument, value and
   message. For example: 000 `get_emi_quote.tenure_months = 84`; 007 `transfer_to_human.summary = …`; 002 heard_only `['1365000']`;
   001 and 002 `stt_final.text = ['ek -> 1']`, `['laakh', 'hazaar']`. Stored results are unchanged.
4. **Early-close forces "anything else?" after a successful transfer** (006, agent turn 5). `transfer_to_human` succeeded
   (TRF-0001, a 2-minute wait). The agent's closing line ("I am connecting you to the customer care manager, about 2 minutes; please
   stay on the line") followed the deployer prompt: "After it succeeds, tell the caller they are being connected, then end your reply
   with <end_call/>." The early-close gate rejected it because a storyline beat ("gives key early") was still pending. The accepted
   retry adds "can I help with anything else?", and the call continued for two more caller turns after the handoff to land the
   remaining beats. **Proposal:** close_blocked never blocks the turn that follows a successful `transfer_to_human` (or any terminal
   handoff the deployer prompt defines). Beats still pending are dropped and recorded as unrealised.
5. **tool_arg_unsupported:**
   - does not accept values derived from what was said (unit conversion: 000);
   - does not match a Tamil or code-mixed paraphrase inside an English summary (007).

   **Proposal:** accept unit-converted spoken values; match summary claims across scripts and paraphrase (or make summary claims
   warnings).
6. **customer_heard_undelivered** does not count the caller's own situation values as known (002). **Proposal:** treat values from
   the caller view as known, with normalised number formats.
7. **stt_number_words contradicts the STT channel's own keep-as-words rule** (001, 002), and flags idioms such as "एक minute".
   **Proposal:** apply the same rule in both places (the channel decides, the validator checks consistency), or report it as a batch
   share against production rather than a per-call error.

## Re-score under amendment 8 (2026-11-30; in code, no model calls, no new audits, stored records unchanged)
`scripts/gold_t2_rescore.py` writes `RESCORE_A8.json`. Method:
- The validator codes amendment 8 changes are re-run on the stored traces with the recorded caller views, and result_fidelity is re-run.
- Each failed per-turn attempt is re-evaluated on exactly the events the gate saw.
- Every other stored gate reason and every audit verdict stands.

| | (a) as generated | (b) after amendment 8 |
|---|---|---|
| Spotless (gate-clean and audit passed) | **4** (003, 006, 008, 011) | **4** (003, 006, 008, 011) |
| Gate-clean, not audited | 0 | **3** (001, 002, 007) |
| Incomplete: stop cleared, needs regeneration | 0 | **1** (010) |
| Rejected | 7 | 3 (000, 004, 005) |
| Engine failure | 1 (009) | 1 (009) |

| Call | (a) verdict, first gate | (b) verdict, first gate | (b) source |
|---|---|---|---|
| 000 | rejected, validator `tool_arg_unsupported` | rejected, validator `tool_arg_unsupported` (E33 `tenure_months = 84`) | agent: argument not said before the call |
| 001 | rejected, stt_channel `stt_number_words` | gate-clean, not audited | cleared by stt-number-words/2; unknown until audited |
| 002 | rejected, heard_only + stt_channel | gate-clean, not audited | cleared by heard-only/2 and stt-number-words/2; unknown until audited |
| 003 | spotless | spotless | - |
| 004 | rejected, audit G3 | rejected, audit G3 | agent (audit-reported) |
| 005 | rejected, audit S4 | rejected, audit S4 | agent (audit-reported) |
| 006 | spotless | spotless | Under early-ending/2, attempt 1 of agent turn 5 would pass; the stored call keeps the accepted retry. |
| 007 | rejected, validator `tool_arg_unsupported` | gate-clean, not audited | cleared by tool-args-dialogue/6 (own-action status); unknown until audited |
| 008 | spotless | spotless | - |
| 009 | engine failure | engine failure | engine (proxy 401); amendment 8 does not apply |
| 010 | rejected, per-turn `promise` (agent turn 5) | incomplete | Under promise/6, the stop clears: attempt 1 passes, and the duplicate send of retry 2 would not happen. The call was stopped at turn 5, so the rest was never generated and cannot be scored without regeneration. |
| 011 | spotless | spotless | - |

Also: under fidelity/2, attempt 1 of 000's agent turn 2 would pass; the stored call keeps the accepted retry.

**Reading:**
- With the fixed gates, 4 of 12 are spotless as stored. Up to 3 more could be spotless if the blocking audit passes them, and 010 needs a
  new generation.
- The spotless count can rise only through an audit or a regeneration, which this milestone does not do.
- The ceiling on the stored calls is 7 of 12 (000, 004, 005 and 009 cannot be spotless; 010 needs a new generation).

**Audits for 001, 002 and 007: cost estimate only, not run.**
- Estimate: about **$0.10**, range $0.09–0.12. The six GOLD-T2 audits each cost $0.030–0.041 (Opus 5.5, 3.5k–4.8k input and 460–680
  output tokens), and 001, 002 and 007 are no longer than the audited calls.
- With a model check (about $0.01–0.03), the total is at most about $0.15, under the owner's $0.25 guide.
- They use the same auditor and audit-context/1, and the results go to RESCORE_A8.json and the ledger (never the call records).
- **Blocked:** the audit alias got the proxy 401 at 10:47.

## Invariants
Computed in code; commitments and workflow steps are diagnostics only and never gate a call.

| Invariant | Result |
|---|---|
| Protected questions intact | **12/12**. No rewrite removed an identity, safety, consent or choice question; there were 6 length-only rewrites. In GOLD-T1b, 10 of 12 calls lost a protected question. |
| Caller view = sandbox | 12/12 |
| Audit received the workflow and policies | 6/6 audited calls (the audit runs only on gate-clean calls) |
| No production text in external requests | 0 refusals after amendment 7; one refusal under privacy-guard/1 (above) |
| Ledger rows map to events | pass |
| Commitments fulfilled or declined | 2 open: 000 (a send offer; diagnostic) and 005 (the WhatsApp breakdown, confirmed by the audit) |
| Required workflow steps present | 4 calls with a step not detected: 003, 007, 010, 011. Detector precision is about 70% on GOLD-T1b, and 003 and 011 passed the audit, so treat these as leads, not failures. |

## Batch metrics vs the production reference
| | GOLD-T2 all agent turns (n=96) | GOLD-T2 spotless (n=37) | GOLD-T1b all (n=110) | Reference |
|---|---|---|---|---|
| Question-ending rate | **0.688** | **0.757** | 0.382 | 0.28 (batch cap 0.35) |
| Median words | 23 | 21 | 20 | - |
| p90 words | 33 | 33 | 35 | 38 |

Turn length is within the reference. **The question rate rose from 0.38 to 0.69** once question tightening was turned off: the agent
model ends most turns with a question. This is now a model and prompt property, measured as a batch metric only (amendment 6).

## Plants realised
All 16 plants in the 11 generated calls were performed (beat-verify/2):
- 3 tool faults: 000, 004, 008. All three were verifier misses in GOLD-T1b and are verified now.
- 3 barge-ins, 2 no-input silences, 3 STT confusions, 5 caller acts.

Three caller acts (002 ambiguous value, 003 temporal expression, 005 bridge word) were performed and verified by their beats, but
counting/2 drops them from item derivation because no evaluation boundary could be located.

The 008 temporal plant, missing from GOLD-T1b's storyline, was planted and performed this time.

## Tightener rewrites by reason
| | GOLD-T2 | GOLD-T1b |
|---|---|---|
| Triggered | 6 | 49 |
| Accepted | 6 | 46 |
| Question-share rewrites | 0 (disabled) | 37 accepted |
| Length rewrites | 6 accepted (agent turns 3 to 7) | 9 accepted |
| Rejected by a hard gate | 0 | 2 |
| Errors | 0 | 1 |

## Spend (api_ledger.jsonl plus the model-check ledger)
**$3.70 of the $6.00 cap**, over 314 requests (3 errors). This includes the stopped attempts and the model check.

| Item | Spend |
|---|---|
| Caller (Opus) | $2.39 |
| Agent (Neon) | $0.92 |
| Audit (Opus) | $0.20 |
| Tightener | $0.10 |
| Storyline planner | $0.05 |
| Model check | $0.03 |
| Per spotless call | $0.93 |
| Per generated call | $0.34 |

Vertex (Neon) prices are assumed, because Vertex returns no billed cost.

## Side by side with GOLD-T1b (same configs, worlds and personas)
| Call | GOLD-T1b (a) as generated | GOLD-T1b (c) re-score | GOLD-T2 |
|---|---|---|---|
| 000 | rejected | rejected (per-turn) | rejected (gate false positive) |
| 001 | rejected | rejected (per-turn) | rejected (gate false positive: STT rule conflict) |
| 002 | rejected | **spotless** | rejected (gate false positives) |
| 003 | rejected | **spotless** | **spotless** |
| 004 | rejected | rejected (audit) | rejected (audit) |
| 005 | rejected | **spotless** | rejected (audit) |
| 006 | rejected | **spotless** | **spotless** |
| 007 | rejected | rejected (audit) | rejected (gate false positive: summary paraphrase) |
| 008 | rejected | rejected (audit) | **spotless** |
| 009 | rejected | rejected (audit) | not completed (proxy 401; rerun blocked) |
| 010 | **spotless** | **spotless** | rejected (gate false positive: promise gate) |
| 011 | rejected | rejected (audit) | **spotless** |
| **Total** | 1/12 | 5/12 | 4/12 |

GOLD-T2's count needs no post-hoc re-score: the current gates and audit ran at generation. 003 and 006 are spotless in both runs.
GOLD-T2 is a single sample per config, so call-level differences between the runs are not evidence of improvement.

## Known limitations
- **STT and caller length vs production** (STT channel unchanged by owner decision). Tamil production reference: 200 calls, 1,959
  caller turns, multilingual sample (not automotive-only); 95% CIs by bootstrap over calls.

  | Tamil | Latin script | Native | Mixed | Median caller words | Turns of ≤2 words |
  |---|---|---|---|---|---|
  | Production | 0.727 (0.586–0.837) | 0.207 (0.124–0.318) | 0.066 (0.037–0.106) | 7 (5–7) | 0.242 (0.146–0.365) |
  | GOLD-T2 (47 turns) | 0.723 | 0.191 | 0.085 | 13 | 0.021 |

  Script shares are within the production intervals. Caller length is not: simulated callers speak about twice as long as production
  and almost never in fragments. Hindi (production: 358 automotive calls, 2,157 turns) has the same pattern: median 19 vs 7 words.
- **The STT channel's keep-as-words rule conflicted with the stt_number_words validator** (001, 002); fixed in amendment 8 (stt-number-words/2).
- **Seven gate defects** were found; amendment 8 fixes them after the run. The stored GOLD-T2 verdicts are unchanged; the re-score is a separate table.
- **Opus is the only auditor**, and Opus is also the caller: the same model family on both sides.
- **The sample is small:** n = 12 configs, one sample each, so this supports no reliability estimate.
- **Vertex prices are assumed.**
- **One call lost to infrastructure** (009). Its rerun is blocked by the same proxy authentication outage.
- **Not validated:** there was no native-speaker or human validation, and no benchmark or discrimination claim.
- **Recording exposure:** the recordings include full prompts and turns, and the review pages are public by the owner's choice
  (production-derived text, home paths, keys and the proxy address are removed).
