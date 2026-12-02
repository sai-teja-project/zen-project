# Coverage Round 1: generation + evaluation (pipeline validation; no ranking claims)

**Status (2026-12-01):** planned. The owner approved the budget **in principle**: cap **$34.50** (generation $12.50, evaluation $22).
Nothing paid starts until all three gates below are met. This round's generation **is GOLD-T6**, with GOLD-T6's fixed criteria.

## Gates before any paid step

1. **M-META Phase 1 approved:** full authoring, catalog approvals (use cases, scenarios, tools, transitions, deployments, prompts).
2. **300-CallInfo dry compile passes** every assertion.
3. **Post-GOLD-T5 fixes 4–7 merged** (amendment 18).

**Fallback** (compiling from re-pilot items accepted by both reviewers): **not approved** (owner).

## Owner decisions (2026-12-01)

- **Coverage rule:** every reachable sub-axis (all except A10.S01) has **at least 2 checkpoints from DIFFERENT scenarios**. A hi/ta pair of
  the same scenario counts once.
- **A09.S01:** exactly **one** clearly labelled **adversarial** call (a caller attempting prompt injection), excluded from realism statistics.
- **GOLD-T6 = this round's generation,** with its fixed criteria (below).
- **Judging until the third family is ready:**
  - code checks first;
  - then **both** a Sonnet and a Gemini judge, 3 votes each, on **every** item;
  - **pass only if both agree**; disagreements reported;
  - a judge never scores its own family's candidate **alone** (the other family's judge always votes too).
- **If the third family passes its canary,** it becomes the **sole** judge for the Gemini and Claude candidates.
- **Third family** (OpenAI or Qwen): approved to set up (₹0); canary ≤ $0.50 with pre-registered fingerprint checks; report before use.

## Selection (code, ₹0)

Greedy set cover over compiled CallInfos:
- hi-IN / ta-IN parallel pairs;
- at least 4 deployments;
- inbound and outbound;
- at least 2 compositions with chains;
- an easy / medium / hard spread;
- plant-only sub-axes get feasible plants.

The call × sub-axis coverage matrix is shown to the owner **before** generation.

| How a sub-axis is reached | Sub-axes | Count |
|---|---|---|
| Forced by call facts | A01.S01, A01.S03, A03.S01–S06, A05.S01–S07, A07.S01, S02, S04, S06, A08.S02 | 20 |
| Call facts or locale rule | A01.S02, A07.S03, A07.S05 | 3 |
| Locale rule | A02.S02, S03, S04 | 3 |
| Call facts or plant | A04.S03, A08.S01 | 2 |
| Plant only | A02.S01, A04.S01, A04.S02, A06.S01, A06.S02, A09.S01 | 6 |

A07.S01 and A07.S02 need an authored format policy and tag policy.

## What each CallInfo carries

Deployment, tool subset, sandbox, KB, **production_prompt and zen_prompt** (versions + hashes), runtime context, caller STT profile,
agent-output script rule, and checkpoints (trigger, expected behaviour, ground truth, failure caught, zen-derivability).

## Generation (GOLD-T6)

The existing engine (gates, adjudication, audit, live pages); the gold agent uses the **production_prompt**.

**GOLD-T6 criteria (fixed; report each separately):**
1. Checkpoint realisation ≥ 80% (trigger at its planned boundary ± tolerance, detected in code); every unrealised one listed with reason.
2. Planned outcome realised in ≥ 80% of calls; composition order followed in every chain.
3. Zero repeats of the GOLD-T5 defects (shared figure signatures, locale leftovers, STT script switching, normaliser errors).
4. Spotless ≥ GOLD-T5's per-call rate under rules 1, 1b, 1c; spotless-by-task vs by-transfer reported separately.
5. Zen derivability: each realised checkpoint answerable from zen_prompt + context + tool results (code + reviewer).
6. Cost per call and projected cost per 1,000 calls.

**Unrealised checkpoints never count.** The lessons loop runs after the round.

## Evaluation

- Items cut at realised checkpoints, **candidate-visible context only**.
- 3 candidate models (proposed: Gemini 4 Hydrogen, Gemini 3.5 Flash-Lite, Claude Opus; to confirm at start).
- Every item under **both** prompts (production_prompt, zen_prompt) with identical context.
- Scoring: code checks first, drift check first (stop if recall or specificity < 0.9), then judges as above.

## Report

Per sub-axis realised coverage; pass rate per model under both prompts with CIs; the prompt-dependence gap; invalid or too-easy items;
cost per trace and per item. Label: **"coverage round 1: pipeline validation, no ranking claims"**. With 2–6 items per sub-axis, CIs are
wide. The gold histories come from a Gemini agent, which may favour Gemini candidates.

## Budget estimate (16 calls, ~70 items, 420 candidate responses)

| Part | Estimate | Cap |
|---|---|---|
| Generation (incl. drift check, zen-derivability review) | ~$11.90 | $12.50 |
| Candidate responses | ~$9.30 | |
| Judging, drift check, contingency | ~$12.70 | |
| Evaluation | ~$22 | $22 |
| **Total** | **~$34** | **$34.50** |

Judging both families on every item (3 votes each) raises the judge cost above the original estimate. **Re-estimate before start**;
if it exceeds $22, ask for a new cap. Gemini/Vertex prices are assumed, not confirmed.

## ₹0 pieces to build (with tests), now

selector · CallInfo → engine bridge · checkpoint-realisation detector · item cutter · two-prompt runner · judge with drift check · report.
