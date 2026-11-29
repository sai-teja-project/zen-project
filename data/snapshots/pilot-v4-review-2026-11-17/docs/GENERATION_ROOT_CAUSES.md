# Generation quality: root causes and corrections (2026-11-17)

Scope: the recurring problems seen in the V2/V3 subagent traces (`traces(1).md`) and in team review. Each item is a
failure *class* (registries/feedback/failure_classes.yaml), traced to the component that produces it.
"Evidence" refers to the in-memory re-validation in `data/revalidation_2026-11-17.txt` and to regression tests in
`tests/unit/test_failure_class_regressions.py` (15 tests, all passing).

## Diagnosis in one paragraph
The generator was overloaded with responsibilities that deterministic code should own (final business state,
exact label ids), given one script rule for every representation layer, and validated by checks that were either too
literal (exact-string entity matching, exact label ids) or too blind (no recognition/normalisation distinction, no
customer-side check across scripts, no constraint or commit-aware outcome checks). The exporter then hid part of the
canonical data. Several "generator" problems were therefore pipeline problems.

| Failure class | Where it came from | Evidence | Correction |
|---|---|---|---|
| STT script changes (English → Indic script) | **Prompt v3**: one "STT entirely in native script" rule (introduced by me on request, then generalised to every word) | 64 `stt_script_policy` warnings in exp-v3, 1 in exp-v2 | Per-layer script policy registry; v4 contract rendered from it; validator warns on script changes |
| Normalisation counted as STT error | **Validator + applicability** trusted declared `stt_errors`; raw-string diffs | e.g. Hindi "entity" error that was only SX(O) in Devanagari; Tamil "homophone" that was spelling | `stt_diff.py` classifies every difference; normalisation-only errors create no A04 triggers; unparsed numbers never suppress a declared error |
| Implausible "phonetic" errors | **Prompt** named error types, not mechanisms | team review | Knowledge layer ST2–ST4 (mechanisms, script preservation, recoverability classes); critic category `implausible_stt_error`. Not yet measurable without native review |
| False hidden-reference leak (MH12EF2210) | **Validator**: exact-string entity check | TR-6c6a8a5f7452 now accepted; genuine leak still rejected (test) | Compositional recoverability from visible fragments |
| Agent uses unseen world facts | **Single-pass author** sees the full world; only numbers ≥1000 grounded | mr reschedule slot leak (pilot-v2) | Prospective weekday / clock-time (incl. superseded promises) / identifier grounding |
| Customer reacts to undelivered speech | **Validator** compared only IDs/numbers, one script | Tamil alignment (TR-1674afb06a2d) now `customer_reaction_timing`; pilot-v2 Tamil RSA "renew" flagged as uncertain | Cross-script topic-word check with prior-knowledge downgrade; vernacular semantics delegated to the critic (lexical overlap gave false positives on function words) |
| "Missing" STT event | **Exporter** ignored `stt_inaudible`; no contract that speech must reach the agent | TR-1674afb06a2d E16→E17 existed in canonical data | Exporter renders it; `speech_without_recognition_event` contract |
| `final_state_mismatch` rejections | **Generator responsibility**: asked to reconstruct sandbox state | 2 v2 + 2 v3 rejections, all of the generator's own bookkeeping | Replay is canonical; v4 no longer asks; proposal only compared (warning) |
| Missing observed complexity / turns / phenomena / TOOL PENDING None | **Exporter** read raw traces (metrics only on validated copy); **to_trace** never correlated tool names | `traces(1).md` | Exporter derives from events; tool names filled from `tool_call_id` |
| Outcome overstated | `terminal_state` unchecked | 0 genuine cases after using replay commit records (a first, naive version produced 8 false positives on timeout-after-commit calls) | `check_outcome` (commit-aware); objective-vs-workflow left to the critic |
| Temporal constraint violated | Sandbox accepts any valid time | regression tests in 6 languages + English | `check_temporal_constraints` (explicit after/before only) |
| Authorisation withdrawn / not current | Consent not modelled as state | not yet measured | Knowledge layer IA1–IA2; critic category `authorization`. **Open** for deterministic checking |
| Premature endpointing over-counted | Split utterances counted by segments | regression test | Only an agent action between segments counts |
| Whole calls rejected for label names | Optional labels validated as hard errors | 8/8 v2 subagent traces initially rejected | Names resolved within the sub-axis, unknown dropped with warning |
| Repeated "consult parent" trope | **Sampler** drew `needs_to_consult` globally for every scenario | 4/6 naturalistic configs before the fix | Only decision scenarios declare it in `condition_space` |

## What changed in the generation methodology (v4)
* One inference per call is unchanged.
* The prompt *lost* responsibilities: no final state, opportunities optional, script rules rendered from a registry,
  realism guidance replaced by a compact provenance-tagged knowledge layer (`registries/knowledge/conversation_behaviour.yaml`).
  Rendered prompt length stayed the same (≈27k characters) while adding the script contract and knowledge layer.
* An independent semantic critic (`prompts/semantic_validation/critic_v1.md`, `src/zen/validation/critic.py`) reviews
  each finished call; its findings go to the same feedback store as team reviews so its precision can be measured.

## Known limits of these corrections
* `stt_diff` and the cross-script matcher are heuristics (consonant skeletons); number words beyond 1–12 are not parsed
  (reported as `number_format_unverified`, which never hides a declared error).
* Phonetic plausibility of errors, linguistic naturalness and authorisation are not deterministically checked; they
  rely on the critic, whose accuracy is unmeasured until team reviews exist.
* Old corpora are judged against the worlds they were written in; they are not silently re-labelled.
