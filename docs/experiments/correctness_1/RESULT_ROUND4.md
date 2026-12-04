# correctness-1 round 4 (repair verification, addenda 5 and 6) — result, 2026-12-04

Counts, ids and labels only. Nothing is adopted. This round is NOT a milestone pass (plans seen in attempt 2).

| | c1 (repaired) | control (4 attempt-2 failure plans) |
|---|---|---|
| calls | 10 (1 void) + 1 rerun | 4 |
| spotless | **8/10 as run**; **9/10 with the rerun replacing the void call** | 2/4 (P2801-007, -008) |
| void | 1 (P2801-007, engine crash, fixed: addendum 6) | 0 |
| world contradictions / hard-gate hits (hard-gate-hit/2) | 0 / 0 | n/a |
| failure labels | agent 1 (P2801-006: agent repeats its closing line, audit S3) | agent 2 (P2801-001 ignored a request to note a number; P2801-006 flat promise of a manager callback within 24 h) |

Pre-registered reading (addendum 5): repair confirmed needs c1 spotless >= 9/10, none of the three gated families recurring, void 0. Strict reading: **not confirmed** (8/10, void 1). With the pre-registered replacement call: 9/10, none of the three gated families recurred (repeated closing question, unreturned clock-time promise, request ignored before closing), void replaced by a clean call. The new failure (repeated closing line) is a fourth family, not one of the three; the fourth attempt-2 family (caller repeats a complaint, P2801-001) did not recur (P2801-001 c1 spotless) but its gate was removed, so that is not evidence of a repair.

Gates: closing_question fired 0 times (the early-close note change was used: 2 closes allowed after the caller declined, P2801-004 and -008); clock-time rule fired 0 times in the c1 calls.

Quality floor (reported, not changed; hi-IN, n = 5 calls for c1, 3 for control): plants 0.75 (needs 0.889): not met. Core stats inside band: c1 0, control 1. caller_words.statement.p90: c1 25 (CI 12-37; band 19-22; attempt 2: 31), control 16 (below). question_ending_rate: c1 0.471 (below band 0.534-0.623; attempt 2: 0.644 above), control 0.622. agent_words.all.p90 32 (below 37-47). consent_back_to_back 0.039 (above).

Spend: stage $4.86 + repeat adjudication $0.29 + rerun $0.45 = $5.60 of the $7.50 cap (turn replay $0.14 before the round, outside it). Cumulative milestone spend about $15.4 of the $19 cap.

Files: addenda 5 and 6, ROUND4_OFFLINE_REPLAY.json, ROUND4_TURN_REPLAY.json, ROUND4_REPEAT_ADJUDICATION_*.json, LENGTH_SOURCE_MATRIX.json.
