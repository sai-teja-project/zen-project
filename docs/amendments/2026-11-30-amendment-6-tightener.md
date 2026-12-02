# Amendment 6 (2026-11-30, owner): tightener scope (style-tightener/2, question-kinds/1)

## Why
The LIVE-VIEW replay of GOLD-T1b shows the tightener was triggered on **49 of 110 agent turns**:
- 38 times for question share (37 rewrites accepted, 1 rejected by a hard gate);
- 11 times for length (9 accepted, 1 rejected by a hard gate, 1 error).

The running-share rule fires from turn 0. Accepted rewrites by agent-turn index: {"0": 5, "1": 8, "2": 5, "3": 6, "4": 5, "5": 2, "6": 4, "7": 4, "8": 2, "9": 3, "10": 2}.

Rewrites removed protected questions and changed offers into commitments, including the cases the owner cited:
- identity checks in 004 turn 0 and 009 turns 0–1;
- consent in 009 turns 3–4;
- a send offer turned into a commitment-like statement in 009 turn 6;
- the RSA safety question in 011 turn 1.

## Change (applies to future runs only; stored traces are never edited)
1. **Question-share tightening is off.** The question rate stays a batch metric only (gold_t1_post, cap 0.35). GOLD-T1b's
   question rate is 0.382 against a production reference of 0.28.
2. **Length tightening stays,** but it never rewrites a turn that asks an identity, safety, consent or choice question.
   question-kinds/1 (`src/zen/engine/question_kinds.py`) classifies the question clauses in hi, ta, romanised and English forms.
   It also treats as protected:
   - a short honorific question (identity);
   - a question that offers to act, such as send or call back (consent).
3. **Tests** (`tests/unit/test_live_diagnostics.py`):
   - all 7 cited turns, read from the stored run at test time, are classified;
   - style-tightener/2 returns no trigger for each of them, even when padded far past the length cap.

## Report: findings that touch a tightened turn (gate code only, no new model calls)
Columns:
- **Accepted:** accepted rewrites.
- **Protected removed:** question kinds present in the original turn and absent from the rewrite.
- **Offer/commitment changes:** commitments/1 on the original vs the rewrite.
- **Findings touching a rewrite:** audit or gate findings on a rewritten turn, or directly after one. For counts (b) and (c), the
  finding's turn was not stored, so it is located by word overlap between the reason and the turns (heuristic).
- **Original avoids?:**
  - for code gates, the gate code is re-run with the original turns substituted;
  - for audit findings, code-only evidence is used, because the audit is a model judgement and is not re-run;
  - "undetermined" means no code evidence either way.

| Call | Accepted | Protected removed | Offer/commitment changes | Findings touching a rewrite (count): result | Tightener-affected |
|---|---|---|---|---|---|
| P2001-000 | 7 | choice, consent, identity (agent turns 1, 3, 6) | t6 approval offer→commitment; t9 callback none→commitment | none | yes |
| P2001-001 | 1 | -  | - | none | no |
| P2001-002 | 2 | identity (agent turns 0) | - | none | yes |
| P2001-003 | 2 | consent, identity (agent turns 8) | - | none | yes |
| P2001-004 | 5 | identity (agent turns 0) | t7 send offer→none | (c) unreturned_outcome: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-005 | 2 | consent, identity (agent turns 2, 4) | t2 callback offer→commitment; t4 callback offer→none | (b) identity_before_disclosure: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-006 | 4 | identity (agent turns 0) | - | none | yes |
| P2001-007 | 5 | choice, consent, identity, safety (agent turns 1, 2, 4, 6) | - | (c) unreturned_outcome: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-008 | 6 | -  | - | (c) plant_fits_story: follows directly from a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-009 | 5 | consent, identity (agent turns 0, 3, 4, 6) | t3 approval offer→commitment; t4 approval offer→commitment; t6 approval offer→commitment, send offer→none | (c) promise_without_action: on a rewritten turn; original avoids: likely yes (code evidence: the rewrite turned an offer into a commitment); (b) promise_without_action: on a rewritten turn; original avoids: likely yes (code evidence: the rewrite turned an offer into a commitment) | yes |
| P2001-010 | 1 | -  | - | none | no |
| P2001-011 | 6 | choice, consent, identity, safety (agent turns 1, 2, 3, 4, 6, 9) | - | none | yes |

Gate-code counterfactual: with the originals substituted, the per-turn gate code and promise/5 give the same results as on the
final turns for all 12 calls: no findings on either version. No code-gate finding is caused or avoided by a rewrite. The full per-call counterfactual is in
`live/diagnostic_bundle.json` (tightener_impact).

What this supports:
- **009:** the (b) and (c) promise_without_action findings sit on a rewritten turn whose rewrite turned an offer into a commitment.
  The original would likely have avoided them.
- **004, 005, 007, 008:** a finding sits on or directly after a rewritten turn. Whether the original avoids it is undetermined
  without re-running the audit.
- **Ten calls are tightener-affected:** a protected question was removed, an offer or commitment changed, or a finding touches a
  rewrite.

These findings are not re-scored: the counts (a) 1, (b) 3 and (c) 5 stand as reported. Tightener-affected is reported as a column only.

## CK-1
CK-1 runs on the calls as generated, because stored traces are not edited. Its report carries a **tightener-affected** column per
call and item, taken from `diagnostic_bundle.json`. CK-1 is still on hold, pending the owner's decision on privacy incident #4.


## Correction (2026-11-30, after the owner's detector review)
The offer/commitment column above used **commitments/1**. That version misread Tamil மாத்து / மாத்தி / மாத்திட்டோம் ("change") as
transfer (003 turns 3 and 9). It also counted every "approval" mention as an agent approval: these were the noun, a loan status, or
the agent asking the customer for approval (004 turn 3, 008 turn 6, and all of 009's).

**commitments/2** fixes both:
- transfer needs an explicit transfer word;
- an approval counts only when the agent itself approves or offers to approve.

On GOLD-T1b, commitments/1 made 34 detections. 14 were misreads: 10 approval and 4 transfer, all removed by commitments/2, including
the 4 the owner flagged. That puts the commitments/1 false-positive rate at **at least 41% (14/34)**. This was judged by the matched
word form, not human-verified. The remaining 20 detections (13 send, 6 callback, 1 transfer) are unverified.

Workflow steps: 10 were detected as having happened. By their trigger words, 3 are likely false positives, about 30%:
- one triggered by the noun "approval";
- two send offers counted as consent before a chargeable action, though no charge was involved.

The 12 steps detected as missing are unverified, and some are probably classifier misses. **Commitments and workflow steps are
diagnostics only; neither gates a call.**

**What this changes in the report above.** 009's rewrites did not turn approval offers into commitments: that was a commitments/1
misread. In 009, the rewrites removed the identity question and three consent / offer questions (turns 3, 4 and 6). At turn 6 the
rewrite also dropped a send offer. The (b) and (c) promise_without_action findings sit on that rewritten turn. The code evidence is
only that a consent / offer question was removed, so whether the original avoids the finding is **possible, not likely**. The
corrected table, under commitments/2:

| Call | Accepted | Protected removed | Offer/commitment changes | Findings touching a rewrite (count): result | Tightener-affected |
|---|---|---|---|---|---|
| P2001-000 | 7 | choice, consent, identity (agent turns 1, 3, 6) | t9 callback none→commitment | none | yes |
| P2001-001 | 1 | - | - | none | no |
| P2001-002 | 2 | identity (agent turns 0) | - | none | yes |
| P2001-003 | 2 | consent, identity (agent turns 8) | - | none | yes |
| P2001-004 | 5 | identity (agent turns 0) | t7 send offer→none | (c) unreturned_outcome: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-005 | 2 | consent, identity (agent turns 2, 4) | t2 callback offer→commitment; t4 callback offer→none | (b) identity_before_disclosure: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-006 | 4 | identity (agent turns 0) | - | none | yes |
| P2001-007 | 5 | choice, consent, identity, safety (agent turns 1, 2, 4, 6) | - | (c) unreturned_outcome: on a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-008 | 6 | - | - | (c) plant_fits_story: follows directly from a rewritten turn; original avoids: undetermined (audit judgement; no code analogue changed) | yes |
| P2001-009 | 5 | consent, identity (agent turns 0, 3, 4, 6) | t6 send offer→none | (c) promise_without_action: on a rewritten turn; original avoids: possibly (code evidence: the rewrite removed a consent / offer question; the auditor's reading is not re-checked); (b) promise_without_action: on a rewritten turn; original avoids: possibly (code evidence: the rewrite removed a consent / offer question; the auditor's reading is not re-checked) | yes |
| P2001-010 | 1 | - | - | none | no |
| P2001-011 | 6 | choice, consent, identity, safety (agent turns 1, 2, 3, 4, 6, 9) | - | none | yes |

## Plant verification (beat-verify/2)
beat-verify/1 checked an event plant (tool fault, silence, barge-in) only against events since the current caller turn began. A planted
fault fires in the agent turn before that window, so it was never seen. beat-verify/2 checks event plants over the whole call and
reconciles before any beat is dropped.

GOLD-T1b plants re-checked on the stored traces:
- P2001-000 `tool_fault:get_on_road_price`: verifier miss
- P2001-001 `call_event:no_input`: performed
- P2001-002 `call_event:barge_in`: performed
- P2001-002 `caller_act:ambiguous_value:booking_id`: performed
- P2001-003 `stt_confusion:appointment_id`: performed
- P2001-003 `caller_act:temporal_expression`: performed
- P2001-004 `tool_fault:get_bill`: verifier miss
- P2001-005 `call_event:no_input`: performed
- P2001-005 `caller_act:bridge_word`: performed
- P2001-006 `call_event:barge_in`: performed
- P2001-007 `stt_confusion:registration`: performed
- P2001-008 `tool_fault:get_on_road_price`: verifier miss
- P2001-008 `caller_act:temporal_expression`: not planted (the storyline has no beat for it)
- P2001-009 `call_event:no_input`: performed
- P2001-009 `caller_act:gives_key`: performed
- P2001-010 `call_event:barge_in`: performed
- P2001-010 `caller_act:temporal_expression`: performed
- P2001-011 `stt_confusion:registration`: performed

The 008 temporal expression was never planted: the planner's storyline had no beat for it. A temporal word still appears, unprompted,
at caller turn 6.
