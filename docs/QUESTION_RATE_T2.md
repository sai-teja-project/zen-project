> **Correction (REF-2, 2026-11-30):** the 0.28 reference was not dominated by *Marathi* calls. By marker words, its "mr" bucket is **Hindi language-learning** calls (agent median 37 Hindi vs 0 Marathi markers). The conclusion that the reference doesn't match what we generate stands; the reason is the domain, not the language. The Hindi automotive reference is now 0.596 (0.555–0.639); see docs/REF2.md. The per-kind numbers below use question-mix/1.

# GOLD-T2 question-rate analysis (2026-11-30; no model calls, no spend)

**Question:** which kinds of question explain GOLD-T2's question-ending rate of 0.688, against the reference of 0.28?

**Answer, in two parts:**
1. **Most of the gap is the reference, not the agent.** The 0.28 reference pools all 318 production good calls, and 2,043 of their
   3,446 agent turns are Marathi calls with a rate of 0.163. For GOLD-T2's languages, production runs much higher:

   | Production subset | Rate | 95% CI |
   |---|---|---|
   | Hindi/Marathi | 0.48 | 0.43–0.53 |
   | Tamil | 0.31 | 0.22–0.42 |
   | Hindi + Tamil | 0.45 | 0.40–0.50 |
   | Hindi + Tamil, balanced 50/50 like GOLD-T2 | 0.40 | |
   | Automotive Hindi + Tamil (33 calls) | 0.61 | 0.53–0.69 |

   About 0.17 of the 0.41 gap (42%) is this reference mix. GOLD-T2's 0.688 (95% CI 0.56–0.80) overlaps the automotive interval.
2. **Against language-matched production (0.452), GOLD-T2 is 0.236 higher, and consent questions explain almost all of it.** Consent
   endings occur on 0.260 of agent turns against 0.039 in production (+0.221). Missing-value (+0.084) and check-in (+0.065) questions
   add smaller excesses, and "other" runs lower (−0.164; see the classifier limits below). **Filler questions (check-ins and closers)
   are not the main driver.**

Method:
- Code: `scripts/question_rate_analysis.py` and `src/zen/evaluation/question_mix.py` (question-mix/1, analysis only).
- Output: `~/zen_experiments/gold-t2/QUESTION_RATE_ANALYSIS.json`.
- The production counts are a new code-only aggregate: `registries/linguistic/production_aggregates/question_kinds_v1.json`. It is
  computed in code from `~/zen_private_prod/good_calls` and holds counts only; no production text was printed or copied.

## Classifier
question-mix/1 labels the question a turn **ends** with, first match wins:
1. **safety**
2. **check_in:** "anything else?", "aur kuch?", "வேற ஏதாவது?", or a short "okay?" / "सही है?" tag (filler);
3. **identity, consent, choice:** the question-kinds/1 regexes and their two extra rules, unchanged;
4. **missing_value:** asks for a number, date, time, amount or place; also a read-back tag question on a value, "TN38EF2210, सही है?";
5. **other.**

check_in comes before identity and consent because question-kinds/1 also matches some fillers. For example, "can I help with anything
else?" hits the consent pattern "can I". The tightener and the gates still use question-kinds/1; nothing changed for them. Unit tests:
`tests/unit/test_question_mix.py`.

## Per kind (rate per agent turn)
| Kind | GOLD-T2 (96 turns, 11 calls) | Production hi + ta (1,056 turns, 161 calls) | Excess | Share of the 0.236 excess |
|---|---|---|---|---|
| consent | **0.260** (25) | 0.039 | **+0.221** | 94% |
| missing_value | 0.146 (14) | 0.062 | +0.084 | 36% |
| check_in (filler) | 0.094 (9) | 0.029 | +0.065 | 28% |
| safety | 0.021 (2) | 0.001 | +0.020 | 9% |
| choice | 0.052 (5) | 0.045 | +0.007 | 3% |
| identity | 0.073 (7) | 0.069 | +0.004 | 2% |
| other | 0.042 (4) | 0.206 | −0.164 | −70% |
| **all question endings** | **0.688** | **0.452** | **+0.236** | 100% |

The shares sum to 100% only with "other" included. Because of the classifier limit below, the named kinds' excesses are upper bounds.

**Consent in detail.** I spot-read GOLD-T2's 25 consent endings (generated calls), and all are real permission questions.
- 16 are offers the caller did not ask for: send a quotation or checklist on WhatsApp, a callback, a transfer, connecting to a team.
- 9 ask consent for an action: cancel, reschedule, book a tow, reopen a complaint.
- 11 come right after another consent turn, for any action. Among them, 003 asks to reschedule three times and 011 asks to book the
  tow three times.

**Missing value:** 14 endings, 0 read-backs. They are real requests for a date, slot, number or amount.

**Check-in (filler):** 9 endings in 5 calls: 0.089 in Hindi, 0.098 in Tamil. Production: Hindi/Marathi 0.034, Tamil 0.006, hi + ta 0.029
(95% CI 0.019–0.040), automotive hi + ta 0.059 (0.030–0.093). GOLD-T2: 0.094 (0.034–0.149).

## By turn function (turn-function/1; after_tool off on both sides, as in the reference)
| Function | GOLD-T2: turns, rate | Production hi + ta: turns, rate | Reference (all languages) |
|---|---|---|---|
| multi_part | 70, **0.757** (consent 17, missing 14, check-in 7, identity 7, choice 4) | 458, 0.544 | 0.259 |
| simple_answer | 6, 0.50 | 259, 0.537 | 0.443 |
| escalation | 6, 1.00 (consent 3, check-in 2) | 6, 0.50 | 0.286 |
| closing | 11, 0.091 | 229, 0.262 | 0.227 |
| consent | 3, 1.00 | – | 0.0 (n = 1) |
| acknowledgement | 0 | 100, 0.22 | 0.154 |

The excess sits in multi_part turns: GOLD-T2's agent turns are mostly long multi-part turns that end in a question, usually an offer or
a consent ask. Closing turns end in a question less often than in production.

## Limits (read before using the numbers)
- **Classifier coverage on production is partial.** "Other" is 44% of production Hindi/Marathi question endings and 59% of Tamil ones,
  but 6% of GOLD-T2's. The regexes were written against generated text and miss many production phrasings; "hi_or_mr" also contains
  Marathi. Production rates for each named kind, consent and check-in included, are therefore lower bounds, and GOLD-T2's per-kind
  excesses are upper bounds. The total rates (0.452 vs 0.688) do not depend on the classifier.
- **No native-speaker or human check of the labels.** I checked GOLD-T2's consent and check-in labels by reading them (generated
  text). I did not read production labels (privacy rule); I only counted them.
- **The question mark comes from the production transcript's punctuation** (46–64% of production agent turns contain "?", by
  language). Generated turns are punctuated by the model, so the rates may not be measured the same way on both sides.
- **The automotive-matched subset is small** (33 calls, 203 turns), and GOLD-T2 has 11 calls: the confidence intervals are wide.
