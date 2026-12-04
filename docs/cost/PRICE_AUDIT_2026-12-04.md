# Price audit 2026-12-04 (owner priority)

**Finding.** The repo's price table was wrong in both directions. Corrected from published list prices (read 2026-12-04) and, for Opus, confirmed against the proxy's own cost header (least-squares fit over 1,490 Opus calls = exactly $4 in / $20 out per Mtok).

| Model | Repo had ($/Mtok in / cached / out) | Corrected | Source |
|---|---|---|---|
| Gemini 4 Neon | 0.75 / - / 3.75 (this is Hydrogen's Batch/Flex price) | **3.00 / 0.15 / 15.00** | aistudio.google.com/docs/pricing, Standard tier |
| Gemini 4 Hydrogen | 0.75 / - / 3.75 | **1.50 / 0.075 / 7.50** | same |
| Gemini 4 Carbon | 2.00 / - / 12.00 | **4.00 / 0.20 / 20.00** (from 2026-12-01; 2/10 before) | same |
| Gemini 4 Argon | 0.75 / - / 3.75 (replay only) | **4.00 / 0.20 / 20.00**; deprecated, routes to Carbon from 2026-12-15 | same |
| Claude Opus 5.5 | 5 / - / 25 | **4 / 0.20 / 20**, 5m cache write 5 | platform.claude.com pricing + proxy header fit |
| Claude Sonnet 5.5 | 2 / 0.10 / 10 | unchanged | platform.claude.com pricing |
| DeepSeek V4.1 Flash, GLM 5.2 (Vertex MaaS) | assumed 1/4, 1.5/6 | **still unknown**: not on the pages read; stays ASSUMED | - |

The priority tier (Neon 5.40/27, Hydrogen 2.70/13.50) is what looked like a conflicting table; our requests use the standard tier. **Not confirmed against the GCP billing console**: the Cloud Billing API is disabled on the project (403) and I did not enable it. These are published list prices, not invoices.

## Old vs corrected (stored-gate spotless: no gate fired)

| Run / arm | calls | spotless | old USD | corrected USD | old INR/call | corrected INR/call | old INR/spotless | corrected INR/spotless |
|---|---|---|---|---|---|---|---|---|
| gold-t5 / single | 12 | 7 | 6.11 | 6.52 | 48.9 | 52.2 | 83.8 | 89.4 |
| equiv-b2 / equiv-control | 10 | 8 | 3.55 | 4.34 | 34.1 | 41.6 | 42.6 | 52.1 |
| equiv-b2 / equiv-b2 | 10 | 8 | 4.28 | 4.76 | 41.1 | 45.7 | 51.3 | 57.2 |
| correctness-1 attempt2 / c1 | 10 | 6 | 4.07 | 4.91 | 39.1 | 47.1 | 65.1 | 78.5 |
| correctness-1 attempt2 / c1-control | 10 | 8 | 3.9 | 4.43 | 37.4 | 42.5 | 46.8 | 53.1 |
| correctness-1 round4 / c1 | 10 | 9 | 3.91 | 4.87 | 37.5 | 46.8 | 41.7 | 52.0 |
| correctness-1 round4 / c1-control | 4 | 2 | 1.6 | 1.87 | 38.3 | 44.8 | 76.6 | 89.5 |
| correctness-1 final / c1 | 10 | 6 | 4.15 | 4.77 | 39.8 | 45.8 | 66.4 | 76.3 |
| correctness-1 final / c1-control | 9 | 7 | 3.91 | 4.36 | 41.8 | 46.5 | 53.7 | 59.8 |

Net effect: Neon cost x4 and Opus cost x0.8 roughly offset, so cost per call rises 7-25% (Neon is about 15-25% of a call), more in the later runs where Neon retries dominate. INR at 96/USD. Earlier reports that quoted INR/call or caps in dollars understated true spend by that much; the $18 and $19 caps were measured on the old table (correctness-1 final: ledgers total old $8.06, corrected $9.13 (the evaluator status showed $7.74; the $0.3 gap is not investigated)).
Spotless here is the stored-gate definition (no gate fired), the same for every run; official verdict counts in older reports may differ slightly.
