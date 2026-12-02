# M-META amendment A2: owner decisions on the Phase 0 stop report (2026-12-01)

## Fixes (₹0, with KATs)

1. **Difficulty: meta-difficulty/2.**
   - **Problem:** under /1, all 12 mock CallInfos were "hard". Raw recall distance (6–14 steps) dominated, and every call got 2 plants.
   - **Score inputs:**
     - recall distance enters as a bucket (0 below 2 steps, 1 for 2–4, 2 above 4) with weight 0.5;
     - chain length counts extra scenarios only.
   - **Thresholds:** easy < 2, medium < 4, hard ≥ 4.
   - **Plant budget:** set by the coverage ledger's emptiest difficulty level (easy 0, medium 1, hard 2).
   - **Result:** the mock compile now gives 3 easy, 4 medium and 5 hard.
   - **Status:** still an uncalibrated hypothesis.
2. **Direction: meta-transitions/2.**
   - **Problem:** SC-M1 (inbound) was chained with SC-M2 (outbound) in one call.
   - **Walker:** it now takes only edges whose target scenario has the call's direction.
   - **Compiler:** a new assertion (`direction_problems`) fails any mixed-direction chain.
   - **Mock catalog:** gained SC-M4, an inbound estimate enquiry, and keeps a mixed-direction edge (E-M3) that the walker must skip.
3. **Tamil evidence.**
   - **Per-language weights:** `TransitionEdge.locale_weights` holds a weight and its evidence for each language.
   - **Rules:**
     - "observed" needs at least 30 labelled calls in that language (REF-2);
     - ta-IN is always `borrowed_from_hi_en`, never observed.
   - **Miner (meta-mine/2):** reports the labelled share per language.

## Decisions

- **Budget:**
  - The **pilot only** is approved: hard cap **$12**, projection stop on.
  - Authors: Opus, Sonnet and DeepSeek. The reviewer is always from another family.
  - Full authoring needs a new approval; up to ~$45 is acceptable if Opus wins clearly.
- **General norm:**
  - A01.S01, A06.S01 and A06.S02 may use the general-norm basis. They form a separate group, and their checkpoints accept several correct behaviours.
  - A02.S02 and A02.S04 are not general-norm. The agent register is added to the persona in both prompts (`Deployment.agent_register`, `PromptVersion.agent_register`), which makes them derivable from the zen_prompt.
- **Deployments:** the 6 are approved, with fictional brands.
- **Phase 1 tools:**
  - The missing tools (loan accounts, insurance policies and claims, warranty lookup, search_kb) are authored under the tuple and semantic overlap checks.
  - Phase 1 also fixes the 45 scenarios no tool completes and the 2 multi-capability tools.
- **Labelling:** the owner hand-checks the 30-call sample locally. The counts are used only at precision ≥ 0.8.

## Pilot alarm handling

- **Whole-pilot stops:** projection over $12 and production text in a request stop the whole pilot.
- **Per-cell stops:** schema failure above 20% or reviewer rejection above 30% stops that (author, layer) cell only. Those rates are what the pilot measures.
- **Full authoring:** keeps the strict rule, where any alarm stops the run.
