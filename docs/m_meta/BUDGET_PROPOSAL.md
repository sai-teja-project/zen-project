# M-META Phase 1 budget proposal (Phase 0, item 6)

**Status (owner 2026-12-01):** the PILOT ONLY is approved, with a hard cap of **$12** and the projection stop on. Full authoring needs a new approval; up to about $45 is acceptable if Opus wins clearly.
- **Prices:** from `configs/providers/profiles.yaml`. The Anthropic prices there are approximate (derived from one probe).
- **Exchange rate:** ₹100/USD, the configured `inr_rate`.
- **Estimates:** they assume 1.3 author attempts per item (retries). Reviewer input is the item plus 1.5k tokens; reviewer output is 600 tokens.

## Models (family rules)

| Role | Candidates | Family | Why |
|---|---|---|---|
| Author (pilot) | `litellm-sonnet` · `engine-claude-opus` · `litellm-deepseek-v4.1-flash` | anthropic · anthropic · deepseek | None is the agent-under-test family (google/Gemini) |
| Reviewer | `litellm-deepseek-v4.1-flash` for Anthropic authors; `litellm-sonnet` for the DeepSeek author | deepseek / anthropic | Always a different family from the author. Gemini is avoided as reviewer because it is the agent family |

## Per-layer estimate for full authoring (author Sonnet, reviewer DeepSeek)

| Layer | Items | Author tokens (incl. retries) | Cost USD |
|---|---|---|---|
| domain | 1 | 13k | 0.07 |
| use_cases | 12 | 156k | 0.70 |
| tools | 40 | 390k | 1.44 |
| scenarios | 80 | 1.56M | 8.25 |
| situation_templates | 80 | 780k | 2.88 |
| unobserved_transitions | 60 | 608k | 1.76 |
| deployments | 6 | 86k | 0.37 |
| prompts (2 per deployment) | 12 | 195k | 0.84 |
| locale_phrasing (hi, ta sections) | 10 | 130k | 0.58 |
| **Total** | **301** | **≈ 3.9M** | **≈ 16.9 (₹1,690)** |

**Same plan with other authors:**
- Opus author: ≈ $41.7.
- DeepSeek author (Sonnet reviewer): ≈ $5.5.

## Pilot (Observability point 6): 5 items per layer from 3 candidate authors

| Author | Pilot cost |
|---|---|
| Sonnet | ≈ $2.61 |
| Opus | ≈ $6.44 |
| DeepSeek | ≈ $0.83 |
| **Pilot total** | **≈ $9.9** |

- **What the pilot compares:** schema pass, reviewer rejection, diversity (near-duplicate rate, figure and slot variety), realism (reviewer flags) and cost.
- **What happens next:** the author is picked from that evidence and reported to you before full authoring.

## Production labelling

Local rules: **₹0** (see LABELLING_METHOD.md). No model labelling is proposed.

## Proposed cap and stops

| | USD | INR |
|---|---|---|
| Pilot | 10.50 | 1,050 |
| Full authoring (if Sonnet or DeepSeek wins) | 20.00 | 2,000 |
| **Hard cap, Phase 1** | **30.50** | **3,050** |

- **Projection stop:**
  - after each item, projected = spent + (spent / done) × remaining;
  - the run stops (alarm `projection_over_cap`) if the projection exceeds the cap for that stage;
  - the alarm is tested (KAT).
- **If the pilot picks Opus:** full authoring (≈ $42) does not fit, and I come back for a new cap instead of running it.
- **Spend reporting:** from `api_ledger.jsonl` rows only (per layer, per role, tokens in/out/cached/reasoning).

## Pilot design (approved, `scripts/meta_pilot.py`)

- **Cells:** 3 authors × 9 layers × 5 items = 135 authored items, each reviewed once by a model from another family.
  - Opus and Sonnet are reviewed by DeepSeek.
  - DeepSeek is reviewed by Sonnet.
- **Order:** layer by layer, so that if the run stops early, every author has been compared on the same layers.
- **Inputs:** references from the repo catalog and the approved deployment list. No production text is sent; the privacy guard checks every request.
- **Stops:**
  - **Whole pilot:** projected spend over $12, or production text in a request.
  - **One cell only:** schema failure above 20% or reviewer rejection above 30%. These rates are what the pilot measures.
- **Metrics per (author, layer):**
  - schema pass (first attempt and after retries);
  - reviewer rejection and its top reasons;
  - realism (reviewer score 1–5);
  - diversity (near-duplicate pairs at Jaccard ≥ 0.6, unique-token ratio);
  - cost, tokens in/out;
  - the served model (from the ledger, so a proxy fallback to another family is visible).
- **Choosing authors:** I recommend an author for each layer from this evidence and report it; full authoring waits for a new approval.
