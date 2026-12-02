# Cost breakdown from the ledgers (step 1 of the cost work; 2026-12-01; no calls made)

Source: `scripts/cost_breakdown.py` over `api_ledger.jsonl`. Input includes cached tokens; output includes reasoning. Some prices are
assumed (Vertex).

## GOLD-T5: $5.88, 12 calls, 488 requests ($0.49 per call)

| Component | Requests | Input tok | Cached (hit rate) | Output tok | of which reasoning | Cost | Share |
|---|---|---|---|---|---|---|---|
| caller (Opus) | 134 | 472,445 | 0 (0%) | 12,826 | 0 | $2.68 | 46% |
| drift check | 100 | 177,516 | 0 (0%) | 16,343 | 0 | $1.30 | 22% |
| agent (Gemini Neon) | 177 | 836,354 | 379,321 (45%) | 57,031 | 49,212 | $0.84 | 14% |
| adjudication (Opus, 3 votes) | 47 | 74,052 | 0 | 12,464 | 0 | $0.68 | 12% |
| audit (Opus) | 9 | 30,543 | 0 | 4,025 | 0 | $0.25 | 4% |
| tightener, planner, canary | 21 | 8,581 | 0 | 21,317 | 17,632 | $0.12 | 2% |

- **Retries:** 3 transport retries. 26 rejected turn attempts (2.17 per call); each caller or agent regeneration is a full request.
- **Turns:** median 21 per call (max 26) vs production median 17 (p90 37 hi automotive; 31 ta real estate, borrowed).

## M-META pilot + re-pilot + parser-bug attempt: $7.79

| Component | Requests | Input tok | Output tok | Cost |
|---|---|---|---|---|
| authoring (Opus, Sonnet) | 123 | 197,778 | 273,691 | $5.30 |
| second review (Anthropic) | 90 | 170,385 | 84,127 | $2.20 |
| first review (Gemini) | 91 | 119,734 | 54,257 | $0.29 |

No caching anywhere in authoring or review (0 cached tokens). Authoring cost is mostly output tokens.
