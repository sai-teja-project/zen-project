> **APPROVED by the owner, 2026-11-30.** Applied in docs/GOLD_T3.md. Option A, with 3c excluding offers our deployer text instructs (the caveat, resolved by docs/OFFER_SOURCES_T2.md). GOLD-T3 has not started; it waits for the proxy fix.

# Amendment 9 v2 (PROPOSED, not applied; for the owner's decision): GOLD-T3 question criterion from the REF-2 ranges

**Status:** this is a proposal only, and docs/GOLD_T3.md is unchanged. It supersedes the first amendment 9 proposal (filler limit
≤ 0.040, built on the pooled reference). No prompt, tightener, gate or generator change is made.

**Basis:**
- Hindi: `registries/linguistic/production_aggregates/ref2_reference_v2.json`, slice hi/automotive, 101 good calls (docs/REF2.md).
- **Tamil has no automotive evidence** (2 good automotive calls). Its question statistics are domain-sensitive, so under the owner's
  rule they are **excluded from pass/fail**.

**Tolerance for a small batch:** GOLD-T3 has about 6 calls per language. Per the REF-2 principle ("within a stated tolerance where n is
small"), a batch statistic passes when **its own 95% CI (bootstrap by call) overlaps the production 95% CI**. For a one-sided style
limit, the batch CI's lower bound must be ≤ the production CI's upper bound. Consent asks that our scenario policies require (before a
mutating action) are correct behaviour and are never limited by production.

## Proposed criterion 3, replacing "question rate ≤ 0.35"
| # | Statistic (Hindi calls of the batch) | Production range (hi/automotive) | Rule | GOLD-T2 Hindi (CI) | GOLD-T2 result |
|---|---|---|---|---|---|
| 3a | Question-ending rate | 0.596 (0.555–0.639) | two-sided CI overlap | 0.622 (0.48–0.77) | **pass** |
| 3b | Check-in / closer (filler) endings per agent turn | 0.035 (0.024–0.046) | one-sided: batch lower bound ≤ 0.046 | 0.089 (0.00–0.17) | pass (weak: wide batch CI) |
| 3c | Unprompted offers per agent turn (send, callback or transfer offers the caller did not ask for) | 0.004 (0.001–0.009) | one-sided: batch lower bound ≤ 0.009 | 0.111 (0.043–0.175) | **fail** |
| 3d | Back-to-back consent asks per agent turn | 0.006 (0.002–0.011) | one-sided: batch lower bound ≤ 0.011 | 0.067 (0.00–0.18) | pass (weak) |
| - | Tamil: all question statistics | no automotive evidence; ta/real_estate (32 good), ×2 tolerance; domain stability untested | **report-only** | rate 0.745; offers 0.137; back-to-back 0.157 | not scored (under the literal fallback reading, 3a, 3b, 3c and 3d would be scored for Tamil too, and all would fail; see docs/REF2.md, "Decision needed") |

**GOLD-T2 under this proposal:** 3a, 3b and 3d pass; **3c fails**. The batch rate is realistic for Hindi automotive, and the defect is
offers the caller never asked for.

## Options
- **A (recommended):** 3a + 3c as pass/fail; 3b and 3d reported. 3b and 3d can hardly fail at n ≈ 6, so making them pass/fail adds
  little. 3c measures the clearest GOLD-T2 defect, and production supports it with a narrow range.
- **B:** 3a–3d all pass/fail with the CI-overlap rule, as in the table.
- **C, strict point rule:** the batch value itself must be inside the production CI (two-sided for 3a; ≤ the upper bound for 3b–3d).
  GOLD-T2 would pass 3a and fail 3b, 3c and 3d. It is stricter than the REF-2 small-n principle.

## Caveats
- **Offers may be policy, not style.** If a deployer prompt *instructs* the agent to offer a WhatsApp quotation or a callback, those
  offers are policy, and 3c should count only offers the prompt does not require. I have not checked the 12 deployer prompts for this;
  that check would come before adopting 3c.
- question-mix/2 and the unprompted-offer detector are code heuristics. They were checked on generated text and unit tests, not by a
  human on production text.
- Tamil cannot be scored for question behaviour until there are at least 30 good Tamil automotive calls; a Mongo pull with the tunnel
  could provide them (`scripts/ref2_pull.py`).

## Criterion 2 also relied on the old reference (listed; not proposed here)
- GOLD-T3 criterion 2, "agent p90 ≤ 38", came from the pooled multi_part p90.
- Hindi automotive: median 19 (18–21), p90 46 (42–49). GOLD-T2 Hindi: median 24 (23–32), p90 37 (33–38). Its typical turns are longer
  and its tail is shorter than production, so it would fail a CI-overlap rule on both.
- The largest realism gap is caller length: median 19 words vs 5 (4–6). No criterion covers it yet.
- Whether to replace criterion 2 or add a caller-length criterion is your decision.

## If adopted
- GOLD-T3 criterion 3 is replaced before the start.
- These are frozen for GOLD-T3: question-mix/2, ref2-metrics/1 and `ref2_reference_v2.json`.
- Computed in code by `scripts/ref2_gold_t2.py` (generalised to the GOLD-T3 run directory).
