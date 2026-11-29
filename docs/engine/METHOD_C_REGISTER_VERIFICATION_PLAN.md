# Method C register verification: plan (not run; needs owner authorisation)

**Purpose:** show whether register-guidance/1 (generation-time spoken register for the independent agent and customer)
improves Method C realism without harming business integrity or evaluation opportunities.

## Design (matched, smallest defensible)
**Situations:** the same 10 approved hi10 situations (`~/zen_experiments/hi10-20261122/synth.json`, `chosen`). No new
situation synthesis, so the opportunity designs are identical.

**Generation:** Method C, one attempt per situation, every attempt kept, no regeneration.
- The configuration is identical to hi10 (`scripts/final_batch.py` ENV: conversational framing, exemplars, deployer
  prompt v2, realisation 4, self-check 1, transcript format 1, realism-control OFF).
- The only change is `ZEN_REGISTER_GUIDANCE=1`.

**Qualification:** `scripts/measure_downstream.py`, discovery/2 plus proposal-completion/1. The baseline for
qualification is therefore hi10 with completion applied: 26 items (manifests `MAN-c432ab325ef9c46f` and
`MAN-4bd22eab7b9ba5d5`).

**Run:** in tmux, with a new experiment name (`register-verify-<date>`). Historical folders and manifests are untouched.
New items get their own manifest.

## Acceptance criteria (fixed before generation)

**Realism.** Measured with `scripts/author_pilot_compare.py` and against the held-out automotive production reference
`realism_reference_automotive_v1.json` (agent median 18 words, customer 7):

| Measure | Criterion (hi10 baseline) |
|---|---|
| Agent median words per turn | ≤ 22 (25) |
| Agent question endings | ≤ 40% (61%) |
| Agent turns over 30 words | ≤ 15% (37%) |
| Customer median words | ≤ 8, and not below 4 (8) |

**Integrity:**
- At least 9 of 10 calls eligible (baseline 10 of 10).
- No new information-boundary, grounding or record-claim validator error class.
- No provenance-shadow "unsupported" argument without a reviewed explanation.

**Opportunities:**
- Intentions acted on and stimuli reaching the agent at least as often as in hi10 (8 of 10 designs realised).
- Behaviour-contract and qualified counts reported per stage; no target is set for item count.

## Cost and stop
- **Estimate:** generation about $5 (hi10 Method C: $5.18 for 10 calls) and qualification about $2–3. **About $8.**
- **Stop:** after 10 calls and their qualification. Report every criterion, pass or fail.
- **If realism improves but intentions acted on fall:** report it as a trade-off; do not tune in the same run.
