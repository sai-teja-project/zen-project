> **SUPERSEDED (2026-11-30)** by amendment-9-v2-PROPOSED-question-criterion.md, which is built on the REF-2 automotive Hindi ranges. This version used the pooled reference and is kept for the record.

# Amendment 9 (PROPOSED, not applied; for the owner's decision): GOLD-T3 question criterion

**Status: proposal only.** docs/GOLD_T3.md is unchanged; criterion 3 still reads "question rate ≤ 0.35". No prompt, tightener or gate
is changed by this proposal.

## Proposal (as requested)
Replace GOLD-T3 criterion 3 with:

> **3′. Filler questions within the production range.** The share of agent turns that end in a check-in or closer question
> (question-mix/1 kind `check_in`) is ≤ **0.040** over the batch.

The threshold is the upper bound of the 95% bootstrap CI (by call) of the production rate for GOLD-T3's languages: Hindi + Tamil good
calls, 161 calls and 1,056 agent turns, with a rate of 0.029 (CI 0.019–0.040). Source: `production_aggregates/question_kinds_v1.json`
and docs/QUESTION_RATE_T2.md.

| Option for the threshold | Production basis | Value | GOLD-T2 (0.094) |
|---|---|---|---|
| **A (recommended):** language-matched | hi + ta, all domains, 95% upper bound | **0.040** | fails |
| B: domain- and language-matched | automotive hi + ta (33 calls), 95% upper bound | 0.093 | fails (just) |
| C: language-balanced point estimate | mean of hi (0.034) and ta (0.006) | 0.020 | fails |

I recommend A because B rests on 33 calls with a wide interval, and C has no tolerance.

## What you should weigh before deciding
1. **This does not address the main excess.**
   - Against language-matched production, GOLD-T2's excess is mostly **consent**: 25 endings, 0.260 per turn against 0.039.
   - 16 of those are unprompted offers (send on WhatsApp, callback, transfer), and 11 come right after another consent turn.
   - Check-ins add only +0.065.
   - A filler-only limit would let GOLD-T3 pass with GOLD-T2's consent behaviour.
2. **The current 0.35 limit is set against the wrong reference.** The 0.28 comes mostly from Marathi production calls. GOLD-T2's
   languages run at 0.45 in production (automotive: 0.61). GOLD-T2's 0.688 is above the language-matched production rate (95% CI
   0.40–0.50) but overlaps the automotive interval (0.53–0.69).
3. **The production check-in rate is a lower bound.** The classifier leaves 44–59% of production question endings in "other". If some
   of those are fillers, the true production rate, and so a fair threshold, is higher than 0.040.

## Alternatives (if you prefer one; none applied)
- **Alternative 1:** keep a total limit, language-matched. The rate is ≤ the upper bound of the hi + ta production CI, **0.50**.
  GOLD-T2: 0.688, fails.
- **Alternative 2:** the filler limit (3′) **plus** a repeated-consent limit: no consent ask right after a consent turn. GOLD-T2: 11
  cases, any action (same-action matching is not built yet), fails. Unlike the per-turn S3 check, which catches only exact repeated sentences, this would catch a consent ask repeated in different words.
- **Alternative 3:** adopt 3′ as proposed and report total and consent rates in GOLD-T3 as batch metrics only.

## If adopted
- GOLD-T3 criterion 3 is replaced before the start, with the chosen threshold.
- question-mix/1 and the production aggregate are frozen for GOLD-T3. A change after the start would be a new amendment.
- The metric is computed in code from the stored final turns, the same way as `aggregates.question_rate`.
