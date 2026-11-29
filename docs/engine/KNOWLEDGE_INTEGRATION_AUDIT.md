# Knowledge-resource integration audit and two shared pipeline fixes (2026-11-23)

**Scope:** an audit plus the two owner-approved fixes. No calls, no candidate runs, no spend.

**Evidence:**
- Stored requests in `~/zen_experiments/screening-hi10-20261122` (Method C) and `~/zen_experiments/author-pilot-20261123` (Method W).
- 107 stored traces.
- Tests in `tests/unit/test_shared_pipeline_fixes.py`.

## A. Colloquial resource (`registries/linguistic/colloquial_sanitized.jsonl`)
Status: 21,997 entries; sha256 `29aecbe8…`; approved 2026-11-19. The sole consumer is `zen.linguistics.guidance`. It is
version-locked: if the manifest's sha256 mismatches, the resource is not usable.

**What generation actually received** (counted from the stored request records):

| Generator, speaker | Requests | Corpus examples | Skills | Behaviour principles | Selection |
|---|---|---|---|---|---|
| Method C agent | 111 | 111 | 111 | — | `whole_call`, fixed at agent start |
| Method C customer | 203 | 0 (by design) | 203 | 203 | `customer_turn` |
| Method W author, agent side | 33 | 33 | 33 | — | `whole_call` |
| Method W author, customer side | 33 | 0 (by design) | 33 | 33 | `customer_turn` |

- **Customers get no corpus examples.** The corpus holds agent-side corrections only, so this is correct, and no
  agent-correction text is put in customer mouths.
- **Gap (not fixed; no effect on either fix):**
  - Method C selects agent examples once per call (`whole_call`), not per turn function. `function_for_agent()` exists
    but is unused there.
  - So acknowledgement- and closing-specific examples are not targeted.
- **Analysis only, not a generation input:**
  - `distinctive_copies()` (copy detection);
  - `colloquial_register.jsonl` (raw source);
  - `mined_patterns.json`, `correction_features.json`, `cross_language_universals_v1.json` (reports).

## B. Production-derived knowledge

| Resource | Generation-time consumer | Effect |
|---|---|---|
| Private exemplar windows (`~/zen_private_prod/interaction_resources/exemplars_*_prod_v1.json`) | Method C customer and agent prompts (`final_batch.py` environment) | Interaction rhythm. Generation-only; never in the deployer prompt |
| `registries/behaviour/skill_library_v1.json` | Method C realisation (`realization.py`) | Spoken realisation skills |
| `realism_reference_multilingual_v1.json`, plus Hindi measured at 84% Latin script | `runtime.stt_script_for()` | Recogniser script convention (Method C, model realiser) |
| `agent_turn_function_reference_v1.json` | `realism_control.py` (off by default). Method W uses its aggregates as numbers in the register block | Agent length and question rate |
| `realism_reference_goodcalls_v1`, `realism_reference_automotive_v1`, `production_labels_automotive_v1`, `interaction_intelligence_v1` | none (scorecards and reports only) | Measurement, not generation |

**Measured vs inferred:**
- *Measured:* turn lengths, question rate, script share.
- *Labeller-inferred:* use-case mix (agreement 58%), outcomes. Not used to steer generation.

**Gaps (not fixed):**
1. Method W writes recognised text in Devanagari, while production Hindi recognition output is 84% Latin script.
   Method C applies the convention; Method W does not.
2. Method W deliberately uses no exemplar windows, so it has no production rhythm input beyond aggregates.
3. Neither generator receives production inbound/outbound or ending distributions. That is acceptable for a targeted
   stress test, but it is why the package mix is not representative.

## C. Acoustic and speech knowledge
**There is no acoustic knowledge base in this repository.** What exists:
- **Metadata v2 fault contracts** (`metadata_proposals/automotive_v2/contracts/faults.yaml`): STT faults including F18,
  "Indian number format misrecognised". They are design-level contracts; the runtime cites them for fault provenance
  only.
- **`zen.validation.spoken_numbers`:** Devanagari and romanised Hindi number words, Indian scales, decimals, compounds,
  approximate ranges. Used by grounding, the information-boundary validators and transcript formatting.
- **`zen.simulation.transcript_format`:** the production transcript convention.
- **The runtime:** barge-in, truncation, premature endpointing, line dropout, backchannel. All text-level.
- **The recognition realiser:** a model proposes recognised text. There is no recogniser-archetype error model; the
  harness's own was generic and never finished.

All recognition events are text-level synthetic and labelled `real_audio: false`.

## The two fixes

### Fix 1: stt-numeric/2 (spoken-number recognition changes)
**Problem:** the runtime called a recognition change "numeric" only when the digit characters differed. A misheard
number spoken in words was therefore typed "phonetic", which A04.S01 evidence rejects.

**Solution:** `zen.validation.spoken_numbers.numeric_change()` reuses the existing parser (`spoken_values`). A change is
numeric when the recognised text contains a number the caller never said.
- Single digits and bare scale words are ignored.
- Compound fragments are dropped; hyphenated ranges are read as ranges; detached range bounds are excluded.
- Dropped numbers do not count.
- Numeral evidence is stored on the error, as F18 requires.

**Used by:**
- the runtime (new labels, Methods C and W);
- `discovery._evaluator_evidence` (stored traces, compared in the production transcript format).

**Amendment:** `amendment_stt_numeric_2` on A04.S01 in `opportunity_contracts.yaml`. Frozen manifests are untouched.

**Evidence** (107 stored traces, 310 recorded recognition changes):

| Old label → new label | Count |
|---|---|
| phonetic → phonetic | 275 |
| numeric → numeric | 28 |
| phonetic → numeric | 7 |
| numeric → phonetic | 0 |

- No case regressed.
- All 7 new cases are numbers the agent received but the caller never said, for example 4821→4800, 72→42,
  60,000→70,000. All are in Method C traces.
- Two earlier drafts produced 38 and 11 conversions. The audit showed false positives from formatting and parser
  fragments, so the rule was narrowed before shipping.

**Correction:** the pilot's lost roadside A04.S01 decision point was **not** caused by this. Its error was already
labelled numeric. Its discovery request failed four times with HTTP 503 and was silently recorded as "zero items"
(see fix 2).

### Fix 2: proposal-completion/1 (plus explicit discovery failures)
**Problem:** the discovery reviewer assessed pairs as applicable *and* measurable but wrote no opportunity for them:

| Run | Not proposed |
|---|---|
| W pilot | 35 of 49 |
| Method C hi10 | 26 of 47 |
| Method C verify5 | 8 of 21 |

**Solution:**
- `discovery.completion_pairs()` finds these pairs deterministically.
- One bounded follow-up per trace (`build_completion_prompt`, stage `discovery_completion`, chunks of 30) asks for each
  pair to be written up or retracted with a reason.
- Completed proposals pass the unchanged verification, reference passes, mutation qualification and gate.
- It is blind and shared by both methods (`orchestrator._discover`). Switch it off with `ZEN_PROPOSAL_COMPLETION=0`.
- The record is the `proposal_completion` field (gap, completed, retracted, errors).

**Defect fixed alongside:** a discovery transport failure now records `discovery_error` instead of silently producing
zero items. This follows the harness lesson that a transport failure is not a semantic result.

**Evidence:** offline tests show that:
- the gap is found and the pair is completed;
- completed proposals face the same verification;
- the switch restores the old behaviour;
- a 503 is recorded.

**Live replay on stored traces** (owner-approved, 2026-11-23): `scripts/completion_replay.py`. The stored first pass is
reused exactly and only completion runs. Gates are unchanged, and the stored eligibility gate is applied.
- Evidence: `~/zen_experiments/completion-replay-20261123` (`COMPLETION_REPLAY.json`, per-call files, ledger).
- Spend: $3.10 (cap $4; no budget stop).

| | Method W (8 calls) | Method C, hi10 (10 calls) |
|---|---|---|
| First-pass discovery failed (unknown, not zero) | 1 (SYN-793A2E52, HTTP 503) | 0 |
| Pairs assessed applicable and measurable without a proposal, deduplicated and in the shortlist | 23 | 26 |
| Completed (written up) | 15 | 16 |
| Explicitly retracted, with reasons | 8 | 10 |
| Unresolved | 0 | 0 |
| Passed deterministic verification | 12 | 15 |
| Passed mutation qualification | 9 (75%) | 8 (53%) |
| Exported (stored eligibility gate) | 8 | 8 |
| Baseline exported items (frozen manifests, unchanged) | 11 | 18 |
| **Increase** | **+8 (+73%)** | **+8 (+44%)** |

- The earlier count of 35 for W included duplicate pairs and pairs outside the shortlist.
- One W call (SYN-ACD044E4) had a mutation-qualified completion that was correctly not exported, because the stored
  gate is ineligible (unbacked record claim).
- There were no completion transport failures, no mutation errors and no export or leak-guard failures in the replay.
- The known over-strict leak-guard pattern was **not exercised**: the one call likely to hit it (SYN-793A2E52) has no
  first pass.
- First-pass mutation pass rates were W 88% and C 78%. Completed proposals pass less often (75% and 53%). The gates
  remove the weaker ones, which is why they must stay unchanged.
- The new items are concentrated: A02.S03 (native script) has 5 of 16. The rest are A05.S04 ×3, A05.S03 ×2,
  A03.S02 ×2, A05.S01, A05.S05, A01.S01 and A03.S01.
- New items are frozen separately as `MAN-4bd22eab7b9ba5d5`: 16 items, version
  `discovery/2+proposal-completion/1`, all from eligible calls. Re-freezing gives the same identifier.
- **Decision: ADOPT.** The fix stays on by default in the shared pipeline for Methods C and W.

## Unrelated limitations found (not fixed)
- **The extraction leak guard can be over-strict.** `extract.assert_no_leak` flags a value the agent legitimately
  assembled from a correction (prefix heard earlier, digits corrected later) as hidden content, raises `LeakageError`,
  and aborts discovery for the whole trace. Seen with a synthetic fixture; it matches the pattern of pilot call
  SYN-793A2E52.
- **Method W gaps:** the recognition script convention (B.1), and no per-turn-function colloquial selection in Method C
  (A).
