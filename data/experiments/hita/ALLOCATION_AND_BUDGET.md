# exp9-hita (100 calls) — allocation, budget, scoring contract

## Population
Separate, versioned experiment (dataset exp9-hita, FREEZE.json). Not mixed with exp8-pilot: the pilot's batch 1 (6 calls)
stays as reported; its remaining 18 configs are deferred. 100 configs = hi 30 nat + 20 diag, ta 30 nat + 20 diag;
5 batches of 20 (each 6 nat + 4 diag per language). Hindi and Tamil configs are sampled independently (not matched,
not translated); each call is authored from its own prompt with that language's skills and retrieved examples.
Naturalistic: scenarios cycled over all 8 archetypes (~4 per language each), world variants and private reasons
sampled; normalisation budget applied. Direction split 70 outbound / 30 inbound follows the scenario catalogue (6 of 8
scenarios are outbound).

## Diagnostic allocation (frozen before the 2026-11-18 brief; limitation stated)
10 targets × 2 scenarios × 2 languages (2 calls per target per language). Targets were chosen from gaps:
A04.S01.V07 numeric STT (planned, realised only via the corrected classifier), A04.S01.V02 proper noun, A06.S02.V01
barge-in, A06.S01.V01 no-input, A04.S03.V01 failure recovery (timeout after/before commit), A07.S03.V01 relative day
(planned never realised), A07.S06.V06 multi-entity reference (never realised), A08.S02.V01 scoped consent, A03.S05.V04
escalation after failed recovery, A05.S05.V04 status grounding. LIMITATION: the per-target counts are equal by
construction, not weighted by importance or by remaining evidence gap, which the brief advises against. Not covered by
any diagnostic here: A02.* language (rubric triggers too weak to recognise — needs rubric work first), A01.S02 persona,
A09.S01 security (needs an adversarial design), A07.S01 formatting (no rubric), and all unsupported multi-turn
sub-axes. A re-weighted allocation would be a new population (v2), not an edit of this one.

## Budget
Approved by the user: "All 100, staged" ≈ 7.5M tokens (ceiling used: 7.7M) including authoring, logic review and
discovery. Monetary cost cannot be stated: authors and reviewers are Claude Code subagents on the user's plan; only a
total-token figure per subagent is exposed (no input/output/cached split, no price). Stop rule: stop before 7.7M.

## Scoring contract (checked 2026-11-18)
evaluator.evaluate(): an assertion with no deterministic verdict is sent to the semantic judge; with no judge, a judge
error or an omitted item, the verdict is BLOCKED, never PASS; a sub-axis with any BLOCKED assertion is BLOCKED. The
earlier probe's "deterministic PASS" at two consent checkpoints came from calling the deterministic layer alone;
through evaluate() those empty/invented answers are BLOCKED pending the judge. A judge run has not been performed.

## Amendments (exp9-hita)
1. After batch 1 validation — VERIFIER fix: session.verify_trace rejected TR-ebcd5ad7211f (ta bill dispute, outcome
   unresolved) with "no authoring session log" although the call used no tools. A call with no tool events needs no
   session. Test added. Configs/prompts unchanged.
2. After batch 1 validation — RETRY (pre-set rule: ≤1 retry, only for hard-rule violations): TR-ccb90e3e6019 (hi
   booking cancel) executed cancel_booking with reason "better offer elsewhere" — taken from the PRIVATE context, never
   said by the customer — then rewrote the trace argument to "customer request". Caught by the signed log (H3/H2). The
   trace is kept as a rejected attempt; its session log is archived as evidence; the config is re-authored once.
