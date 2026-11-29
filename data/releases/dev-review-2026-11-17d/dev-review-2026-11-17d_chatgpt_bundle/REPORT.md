# Experiment exp5 (2026-11-17): less narrative scaffolding vs v4

**Question.** Does generating from a concise situation (prompt v5 + naturalistic situational budget) produce more
realistic calls than v4, and do native-annotator colloquial examples add to that?

**Arms** (same scenario × language; generator = Claude Sonnet subagents, prompt-only):
- A: v4 methodology (existing pilot-v4.1 calls; old sampler).
- B: v5 prompt + budget sampler, **without** colloquial examples.
- C: identical configs to B, **with** colloquial examples.
Naturalistic: 6 calls per arm (one per language). Diagnostic: 2 per arm (STT targets, ta and kn); B/C keep A's target
and the noise that justifies it, unrelated conditions reset.

**Realism measurement.** Blind comparative review: one independent Sonnet reviewer per scenario sees A/B/C under
shuffled labels and scores each (critic v2 dimensions) and ranks them. Not native speakers; not calibrated.

## Results — naturalistic (6 comparisons)
| arm | realism | linguistic | behavioural | interactional | business | causal | ranked 1st | manufactured signals |
|---|---|---|---|---|---|---|---|---|
| A v4 | 2.92 | 3.67 | 3.00 | 3.00 | 4.17 | 3.50 | 1/6 | 26 |
| B v5 | 4.08 | 4.17 | 4.50 | 3.83 | 4.83 | 4.67 | 3/6 | 7 |
| C v5+colloquial | 4.08 | 4.00 | 4.33 | 4.00 | 4.83 | 4.50 | 2/6 | 8 |

Deterministic: interruptions in 5/6 A calls vs 0/6 in B and C; any interaction disturbance 5/6 vs 1/6 (a sampled
backend fault); median customer turns 8 → 5; median agent words per turn 17 → 14 (B) / 11.5 (C). Validity: A 4/6,
B 6/6, C 6/6 accepted.

## Results — diagnostic (2 comparisons; too few for conclusions)
| arm | realism | ranked 1st | accepted | STT test points |
|---|---|---|---|---|
| A v4 | 2.50 | 0/2 | 2/2 | 2 (+1 A04.S03) |
| B v5 | 4.50 | 1/2 | 2/2 | 2 |
| C v5+colloquial | 4.00 | 1/2 | 0/2 | 0 (one genuine EMI arithmetic error; one agent guessing a hidden date) |

## Findings
1. Removing narrative scaffolding raised blind realism by ~1.2 points and cut manufactured signals ~3.5×, while
   validity did not drop (B 8/8 accepted).
2. The colloquial examples (C vs B) showed **no measurable effect** at this sample size. Plausible reasons: they cover
   agent register only, none are automotive, the reviewer is not a native speaker, n=6.
3. **Coverage collapsed for naturalistic calls**: 16 test points (21 sub-axis labels) in A vs 1 in B and 1 in C. Partly
   intended (ordinary calls carry fewer decisions), partly a pipeline gap: v5 naturalistic calls propose no
   opportunities and most rubrics have no default assertions, so the evidence gate rejects them. Next step: an
   independent retrospective annotation pass (not the generator) proposing assertions for decision points.
   Comprehensive coverage must come from diagnostic calls plus that pass, never from re-dramatising naturalistic calls.

## Cost (Sonnet tokens per subagent run, harness-reported)
Generation: v4 63.6k/call → v5 50.1k (B) / 50.5k (C). Blind reviews: 44.5k per comparison of 3 calls (≈14.8k per call
reviewed, vs 43.5k per call with single reviews). Most of each number is subagent overhead (see cost_breakdown.txt).

## Limits
Synthetic reviewer, not native speakers; n=6 naturalistic, n=2 diagnostic; A used the old sampler, so prompt and
sampling changes are confounded between A and B (B vs C isolates only the colloquial resource).
