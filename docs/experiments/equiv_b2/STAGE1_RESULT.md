# Equivalence test Control vs (b2): stage 1 result (10 plans per arm, 20 calls, $7.52 of the $24 cap)

**Verdict: REJECT (pre-registered early stop).** Stage 2 was not run. No spend after stage 1. Nothing is adopted.

Early stop (pre-registered): "(b2) has any hard-gate hit in an accepted call". The evaluator counted 2 such calls (P2701-002 `ungrounded_weekday`, P2701-006 `tool_arg_unsupported`).
**Caveat (reported, not used to override the rule):** both are end-of-call validator flags that the adjudicator CLEARED unanimously (3 FALSE_POSITIVE of 3 votes; the engine's designed flow), so by the engine's own definition they are not hard-gate hits that slipped through. The pre-registered definition ("accepted call with any stored validation error") counts adjudicator-cleared flags as hits; that is a definition flaw (LES-084). The other early-stop rule did not fire: spotless 8 vs 8.

Substantive result on the 10 pairs, independent of that trigger: the (b2) prompt did **not** reduce the over-asking it was designed to reduce (criterion "realism must rise" fails):
| hi/ta pooled (hi REF-2 bands) | Control | (b2) | floor (T5) | band |
|---|---|---|---|---|
| consent-kind rate | 0.196 | 0.207 | 0.227 | 0.019-0.040 |
| back-to-back consent | 0.043 | 0.052 | 0.076 | 0-0.007 |
| unprompted offers | 0.065 | 0.138 | 0.061 | 0-0.007 |
All other pre-registered criteria passed on 10 pairs (spotless 8/10 in both arms, 90% lower bound 0.60 >= 0.483; application-verified plants 0.846 vs floor-0.10 = 0.789; 0 audit findings in (b2); required confirmations 4 vs 3; core realism inside-band count 1 vs floor 1). Cost: Control $3.41, (b2) $4.11 for 10 calls (adjudication $0.43 vs $0.10); ₹ per spotless 40.9 vs 49.3.
Arms differ only in the intended blocks (agent_rules_1, agent_rules_2, ref2_aggregate_line, removed VOICE_STYLE clauses) on all 20 calls; real (b2) requests equal `agent_prompt_b2.apply(Control)`.
n = 10 per arm: indicative, not conclusive. Files: EQUIV_STATUS.json, EQUIV_VERDICT.json, PREFLIGHT.json, GRID.json (this folder), monitor run `equiv-b2`.
