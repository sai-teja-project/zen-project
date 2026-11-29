# Experiment 6 — 2×2 linguistic-resource experiment (exploratory pilot; NOT run yet, awaiting budget approval)

## Design
| arm | retrieved colloquial examples (`ZEN_REGISTER_EXAMPLES`) | extracted skills (`ZEN_SPOKEN_SKILLS`) | dataset |
|---|---|---|---|
| A | 0 | 0 | exp6-A |
| B | 1 | 0 | exp6-B |
| C | 0 | 1 | exp6-C |
| D | 1 | 1 | exp6-D |
Six matched configs (identical config_id, seed, scenario, world variant, customer, faults, tool contracts) shared by all
arms: hi ESTIMATE (W3 clutch), ta RESCHEDULE (W3 afternoon booking), te SALES-EMI, kn BOOKING-CANCEL,
ml COMPLAINT-REOPEN, mr DELIVERY-BLOCKED. Prompt v5, naturalistic, authoritative sandbox observations
(`ZEN_AUTHORITATIVE_TOOLS=exp6-<arm>`), same author model (Claude Sonnet subagent), same instructions.
Prompts are rendered and stored: `data/handoff/subagent-exp6-<arm>/*.prompt.md`.

## Isolation (no hidden resource in the baseline)
- The arm prompts differ only in the two blocks; arm A shows "(none supplied in this configuration)" for both (checked).
- Authors run with Bash only for `zen sandbox-call`; they could in principle open the `zen-colloquial` skill or the
  registries. Every author transcript is audited by `scripts/audit_author_tools.py`; any call other than read own
  prompt / sandbox-call / write own response invalidates that call (kept, flagged, excluded from the comparison).
- No CLAUDE.md exists in the repository.

## Measures
Primary (blinded native-speaker review, agent turns only, arm labels hidden, order shuffled per reviewer):
spoken naturalness, grammatical naturalness, contextual appropriateness, code-mixing, register, semantic preservation
(does the wording keep the business meaning; checklist from docs/WORDING_AUDIT.md), conversational appropriateness;
1–5 each + free comment; 2 reviewers per language where possible.
Customer-side naturalness: rated separately, reported separately; the resources are agent-side, so no hypothesis.
Automatic/supplementary: validation pass rate and error classes, business correctness (replay + outcome checks),
critic v2 scores, generation tokens per call, model blind comparison (supplementary only).

## Reporting
Every attempt is kept (raw, rejected, repaired, history). Per arm and per language; main effects of examples and
skills and their interaction, with the warning that 6 calls per arm cannot establish generalisation.

## Smoke test (done 2026-11-18, `data/datasets/exp6-smoke`)
2 calls (te ESTIMATE W4-partly-approved, ml BOOKING-CANCEL), v5 + skills + examples + authoritative observations.
Both accepted; 5 tool observations, all obtained from the signed sandbox log, 0 observation violations; leakage audit:
each author only read its prompt, ran `zen sandbox-call`, wrote its response. One validator false positive found and
fixed (caller's "ok" after `<end_call/>` required an STT event). Author cost: 49k and 53k subagent tokens.

## Cost estimate for the full 24-call experiment (Claude Sonnet subagent tokens; measured unit costs)
| item | basis | tokens |
|---|---|---|
| authoring 24 calls | ~51k per call (smoke, includes sandbox round-trips) | ~1.22M |
| expected re-authoring | ~25% rejection rate observed so far (v5: 14/20 accepted) → ~6 calls, new attempt kept alongside | ~0.31M |
| retrospective discovery | 12.4k per call (measured) | ~0.30M |
| critic v2 + model blind comparison (supplementary) | ~6k + ~4k per call | ~0.24M |
| wording-meaning audit of the new calls | ~70k per 15 calls (measured) | ~0.11M |
| **total model** | | **≈2.2M tokens** (range 1.8–2.8M) |
Native-speaker review (primary measure): 4 calls per language × 2 reviewers × ~15 min ≈ 2 h per language,
≈12 person-hours for six languages, plus adjudication. This is the real cost and the bottleneck.

## Update 2026-11-18b — Tamil matched comparison done; revised cost for the remaining five languages
Tamil (4 calls, one per arm): all accepted, 0 warnings, all tool observations from the sandbox, clean leakage audit.
Measured author cost now that ALL skills are in the prompt: A 44.0k, B 45.2k, C 48.1k, D 48.9k (mean 46.6k).
| item (remaining 20 calls: hi, te, kn, ml, mr × 4 arms) | basis | tokens |
|---|---|---|
| authoring | 46.6k × 20 | 0.93M |
| re-authoring (~25%) | 5 × 46.6k | 0.23M |
| discovery | 12.4k × 20 | 0.25M |
| critic v2 + blind model comparison (supplementary) | ~10k × 24 | 0.24M |
| wording-meaning audit | ~5k × 24 | 0.12M |
| **total** | | **≈1.8M tokens (range 1.5–2.3M)** |
The six-language total including the Tamil calls already done is ≈2.0M. Native review: ≈2 h per language
(4 calls × 2 reviewers), ≈12 person-hours.
