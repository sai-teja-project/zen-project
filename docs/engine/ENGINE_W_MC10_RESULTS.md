# Engine W ten-call run and Method C register verification (2026-11-23)

Full report, with per-call tables, integrity causes and eligible transcripts:
https://claude.ai/artifact/JpULFqXr2EnCRhBpXUUD7H

Evidence:
- `~/zen_experiments/engine-w-mc10-20261123`: calls, sidecars, ledgers, `PRE_GATE.json`, downstream.
- `~/zen_experiments/register-verify-20261123` and `screening-register-verify-20261123`.

## Decision
Scale neither engine yet.

**Engine W** is ahead on agent realism, targeted coverage and cost. Its eligibility yield was 3 of 8 authored calls.
- 4 of the 5 rejections are shared-validator false positives. The validators cannot read romanised number words
  (`BK-do hazaar …` parses as 1307; `nau`/`saat` hours are not recognised) or digit-by-digit Devanagari.
- 1 rejection is genuine: an unbacked record claim ("note कर लिया" with no commit).
- 2 of 10 calls failed at setup. Their packages (C17, C21) need catalogue rules pending owner approval (AUT-04-S11,
  AUT-05-S5). The pre-run check missed this.

**Method C:** register-guidance/1 FAILS 3 of 4 fixed realism criteria. Keep it off by default.

## Engine W (10 attempted, 8 authored, 3 eligible)

| Measure | Value |
|---|---|
| Agent words per turn, median | 18 (production 18) |
| Agent turns ending in a question | 32% |
| Agent turns over 30 words | 7% |
| Customer words per turn, median | 13 (production 7) |

**Planned-target funnel:**

| Stage | Count |
|---|---|
| Designed (after AMD-1) | 19 |
| In authored calls | 15 |
| Author checks passed | 13 (4 structural only) |
| In eligible calls | 6 |
| Verified | 4 |
| Qualified | 4 |

- 3 additional unplanned items qualified, for 7 in total.
- Manifest `MAN-0b21539c6b7a23c5`.
- New sub-axes: A07.S05, A07.S04, A08.S01, A06.S01.

**Spend:** $2.803 of the $12 cap.

| Stage | Cost |
|---|---|
| Synthesis | $0.642 |
| Authoring | $0.934 |
| Discovery and completion | $0.221 |
| Agent view | $0.140 |
| Mutation generation | $0.389 |
| Judge | $0.401 |
| Repair | $0.075 |

| Unit | Cost |
|---|---|
| Per attempted call | $0.28 |
| Per eligible trace | $0.93 |
| Per qualified item | $0.40 |
| Per fully processed trace (projected) | about $0.57 (₹57) |

The low-risk cost plan in the report brings this to about ₹30–35. ₹20–25 is not evidenced.

## Method C register verification (cap $8, spent $7.91)
- Agent median words: 29 → 28.
- Question endings: 62% → 51%.
- Turns over 30 words: 44% → 43%.
- Customer median words: 8 → 8.
- Eligible: 9 of 10.
- Intentions that reached the agent: 15 → 17.

The blind pairwise review was mixed: register better 4, baseline better 4 (1 clearly), ties 2. Qualification was
stopped at the cap after 5 of 10 traces: 10 items in `MAN-d2baa3186eb948fe` (incomplete), new sub-axis A05.S07.

**Code changes during the run:** working-tree edits committed as 5d49f76 (identity fields in provenance and items,
contract-registry path). Generation and qualification behaviour were unchanged. Item counts are not comparable because
qualification was cut short.

## Coverage
14 → 19 of 29 sub-axes with qualified items.
