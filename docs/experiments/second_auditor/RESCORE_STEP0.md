# Second auditor: step 0 re-scoring (free, offline; owner 2026-12-05)

No model calls. `scripts/second_auditor_rescore.py` re-reads the stored DeepSeek, GLM and Opus claims and scores them against the existing Opus 3-vote fact-checks (majority real_error). Numbers: `RESCORE_STEP0.json`. Counts only.

Units: 18 fact-checked claims (14 FILTER-1 escape claims, 4 screen claims; the 4 calls quarantined under incident 4b are not scored). Validator B0 is the part of validator B that stored data can support: cited turn ids exist, and the reason shares a content token with the cited turns. Stored claims have no verbatim quote, so the quote test cannot be run.

| Claims from | Fact-checked | Real | Precision | Survive B0 |
|---|---|---|---|---|
| Opus | 7 | 6 | 0.86 | 4 |
| DeepSeek | 6 | 1 | 0.17 | 3 |
| GLM | 6 | 6 | 1.00 | 2 |
| Pooled | 18 | 12 | 0.67 | 8 |

(A claim made by two judges counts under each, so the rows do not sum to the pooled row.)

## What it says
1. B0 does not separate real from invented claims: survivors 0.75 precision (6 of 8), dropped 0.60 (6 of 10), and it discards 6 of the 12 real errors. Turn-id and lexical checks alone are not a usable validator. The plan's quote requirement (verbatim, 12 words max, must occur in the cited turn) is the part that needs a new rubric and a paid rerun to test.
2. Precision of fact-checked claims differs by judge: GLM 6/6 real, DeepSeek 1/6. This is precision on disagreements only. Claims were fact-checked only where a judge disagreed with the stored result, so it says nothing about recall or false-fail rate on clean calls.
3. n is 18 claims. The 90% intervals are about +/-25 points. Read this as direction, not a result. Nothing here supports a claim that either model is the better second auditor.

## Effect on the plan
- Step 0 is done and does not remove the need for the format change: validator B needs quotes.
- Step 2 (paid rerun with rubric v2, 3 samples) stays on hold. If the owner wants it, the estimate will come first.
- The DeepSeek-vs-GLM comparison stays on hold. This result gives a reason to put GLM first in the candidate list on precision, and no evidence on recall.
