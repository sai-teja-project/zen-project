# Coverage-directed diagnostic plan (from subaxis_coverage.csv, 2026-11-18)

Rule: naturalistic calls are never altered for coverage. Diagnostic calls carry ONE minimal, legitimate challenge in
an otherwise ordinary call, use authoritative sandbox observations, and count only after discovery + independent
verification confirm the target was realised. Six languages, independent configs, varied world variants.

| priority | gap (status) | why it is missing | minimal legitimate situation | scenario / world | calls |
|---|---|---|---|---|---|
| 1 | A02.S01–S04 language (possible, 0 verified) | measurement gap: rubric triggers do not mark language decisions as discriminative | tighten rubric first (decision = caller switches language/script for a turn; agent should follow the caller). Then: caller answers one turn in English or Hindi and returns | any; reschedule W1, cancel | 6 after rubric fix |
| 2 | A07.S06 anaphora (planned, 0) | rubric too generic | two options offered, caller later says "the second one / that cheaper one" | estimate W2/W3, sales EMI | 6 |
| 3 | A07.S03 temporal (planned, 0) | needs relative date expressions | "day after tomorrow after lunch" resolved against the call date and slots | reschedule W1/W2 | 6 |
| 4 | A04.S03 failure recovery (realized, 1 language) | only one language | timeout after commit on approval/reschedule: agent must check status, not retry blindly (authoritative sandbox makes this exact) | estimate, reschedule | 6 |
| 5 | A06.S01 no input (thin) | rare in ordinary calls | caller silent once while finding a document | delivery blocked, bill dispute | 6 |
| 6 | A05.S04 tool response construction (possible, 0) | no realised instance; rubric thin | sandbox returns several fields; the agent must say the right ones in speech | sales EMI, RSA charges | 6 |
| — | A09.S01 security | out of scope for ordinary automotive calls without an adversary; plan separately with a red-team design | — | — | 0 |
| — | A03.S03, A03.S06, A01.S03, A07.S02, A10.S01 | unsupported by frozen checkpoints | need multi-turn candidate rollouts; not planned in this phase | — | 0 |
Budget: ~36 calls after the A02 rubric fix ≈ 36 × 47k + discovery ≈ 2.1M tokens. Not started; needs approval.
