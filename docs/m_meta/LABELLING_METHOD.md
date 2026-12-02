# Production labelling method (proposal; Phase 0, item 5 + clarification 4)

## Proposal: fully local rules (meta-mine/1)

- **What it reads:** `~/zen_private_prod/ref2/pool.jsonl`, automotive calls only (519).
- **How it labels:** a keyword lexicon per use-case family (sales, service, finance, insurance, rsa, complaint, delivery) in Roman, Devanagari, Tamil and English.
  - The lexicon is code (`scripts/meta_mine_production.py`).
  - A turn gets a label only when exactly one family matches it.
  - Consecutive identical labels collapse into one, giving each call's intent sequence.
- **Privacy:**
  - No model is used and no text leaves the machine. Nothing is printed except aggregate counts.
  - The repo file `registries/meta/production_aggregates_dryrun.json` holds counts only.
  - The hand-check sample (30 call keys with rule labels, no text) is in `~/zen_private_prod/meta_labelling/` (700/600).
- **Inputs it cannot use:**
  - There are no tool-call logs in the pool.
  - Direction is null for every automotive call. A direction rule needs deployer metadata (e.g. the agent's configured direction), which is not in the pool. Direction stays unknown until you point me to that metadata.
- **Cost:** ₹0.

## Dry run (counts only, 2026-12-01)

| | n |
|---|---|
| Automotive calls | 519 (hi 240, ta 4, en/unknown 244, other 31) |
| Calls with ≥ 1 rule label | 220 (42%) |
| Intents per call | 0: 299 · 1: 192 · 2: 15 · 3: 12 · 4: 1 |
| Transitions observed (top) | sales→service 8 · complaint→sales 8 · sales→finance 6 · finance→sales 6 · sales→complaint 5 · service→sales 4 |

## Limits, stated plainly

- **Coverage:** 58% of automotive calls get no label. The lexicon misses many of them, and many are short or English-only.
- **Granularity:** labels are at use-case-family level, not scenario level. Scenario-level transitions would need scenario cues, which the current lexicon does not have.
- **Tamil:** only 4 ta-IN automotive calls exist, so this pool can give Tamil no chain-length distribution. Under REF-2 it is low n with no pass/fail; Tamil falls back to its service-domain calls, marked domain-sensitive.

## Precision check, before any count is used

- **The sample:** 30 random calls (seed 20261201). You hand-check each one locally, marking every rule label correct or incorrect, plus any missed intent.
- **The tool:** a local script records your marks in the private sample file, and precision/recall at family level are computed from it.
- **The threshold:** the counts feed the transition registry and the chain-length distribution only if family-level precision is ≥ 0.8. I propose that threshold; it's your call.
- **Who checks:** I will not read the call text to do this check myself.

## Fallback if local rules are too weak

- **Option 1:** a local open-weights model on this machine (no external API). It needs a GPU or CPU inference setup that has not been checked yet.
- **Option 2:** an external model with only redacted, aggregated cues sent. This needs your explicit approval of the method, the privacy handling and the cost.

Neither is proposed now.
