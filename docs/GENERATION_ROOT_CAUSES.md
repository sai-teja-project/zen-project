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

---

# Phase 3 (2026-11-17b): why calls sounded manufactured, and the replay/consent/language findings

## Manufactured complexity — evidence
In the 22 naturalistic calls of the dev-review release: **every call was given ≥1 non-ordinary condition, 20/22 ≥2**;
19/22 started non-calm; 16/22 had a misconception; 18/22 contain interruptions although noise was sampled in only 7.
The Telugu estimate config carried 8 unusual conditions at once (changes mind, reluctant, consults a parent,
misconception, persistent noise, patchy line, "messy", and a mid-call language switch).

| Root cause | Where | Correction |
|---|---|---|
| Every attribute drawn independently; scenario condition lists offer mostly "interesting" values | sampler | **Naturalistic situational budget**: ordinary values except k facts, k∈{0:45%,1:35%,2:15%,3:5%} (design assumption). 56% of naturalistic configs now have no unusual condition |
| "Let the conditions shape the call" + full condition dump in the prompt | prompt v4 §7 | v5 renders a plain **situation**: purpose + only non-ordinary facts; "Nothing unusual" when there are none |
| Knowledge layer said "agents are cut off often" (from production logs where many cuts are probably voice-detection triggers) | knowledge v1.0 (my error) | Corrected and moved to **diagnostic-only**, with compound-phenomenon principles; naturalistic gets "how people talk" principles (short answers, implicit references, ordinary calls are complete calls) |
| Stage list, variant menu and opportunity proposals in every naturalistic prompt | prompt v4 §1, §9 | v5 naturalistic asks for none; opportunities only in diagnostic mode; applicability decided afterwards |
| Complexity label as generation input ("messy") and a warning when a call came out simple | sampler, validator | Naturalistic complexity is "unspecified"; observed complexity split into **task complexity** (state changes, tools, consent decisions, failures) and **interaction disturbance**; no warning for naturalistic calls |
| Reviewer penalised tidy/short calls | critic v1 | **critic v2**: five separate dimension scores, explicit rule that short clean calls are fully realistic, drama counts against realism, `manufactured_signals` list |
| Duplicate trait sampling (`interruption_tendency` low as a trait and high at customer level) | sampler bug | scenario keys narrow the trait instead of duplicating it |
| Diagnostic configs inherited every unrelated condition | experiment setup | diagnostic configs keep the target (and the noise that justifies STT errors) and reset unrelated conditions |

Prompt size: v4 27.3k → v5 20.4k characters.

## Replay observation invariant (FC-REPLAY-COMPLETION)
Root cause: subset-match replay filled every field the author omitted and overwrote the event, so candidates saw a
richer observation than the reference agent. Fix: a missing field may be filled only if its value was already visible
to the agent or an explicit reviewed decision (`data/repairs/observation_decisions.yaml`) accepts it; otherwise
`observation_mismatch`. Audit: 49 mismatches in 43 traces (most in the retired v1 corpus); 18 completions accepted by
reviewed decision; 2 suffix repairs (pilot-v4.1). 10 regression tests.

## Consent semantics (FC-AUTHORIZATION)
Authored consent acts (explicit, conditional, partial, ambiguous, refusal, withdrawal, revision) with action and scope;
deterministic checks for scope coverage, withdrawal, ambiguity, unmet conditions, pending/after-execution withdrawal.
Natural-language interpretation is left to the critic and native reviewers. 7 regression tests.

## Call language (FC-CALL-LANGUAGE)
The te-IN estimate call came out almost entirely in English twice. Cause: the config contained
`EVT_LANGUAGE_SWITCH_MID_CALL` and the agent correctly mirrored the caller. The new `call_not_in_configured_language`
check first rejected this legitimate configured switch (my error); it now requires a configured switch call to START in
the configured language.

## Colloquial resource status
15,326 native-annotator register corrections (9 domains, 8 languages) ingested and retrieved into prompts v3–v5
(provider-independent); `zen colloquial` CLI and the `zen-colloquial` Claude Code skill added. Limits: agent speech only
(no customer turns or exchanges), no automotive domain, uneven languages (ta 279 entries, mr 536), 72% multi-phrase rows.

## Phase 5 (2026-11-18): authoritative observations and validator contract corrections
- **Invented tool results** (₹1 EMI, omitted fields): root cause was that the author wrote the dialogue after a tool
  call without knowing the real result. Fix: `zen sandbox-call` during authoring (signed log, state rebuilt from the
  config and the call sequence, ingest requires trace == log). Corpus check: 115/120 authored observations already
  matched; the 5 that differed are now impossible. Leakage validation still applies.
- **Invented free-text reasons** (cancellation "long waiting period"): tool contract now says "customer's words or
  'customer request'"; `free_text_not_from_customer` check on `reason` fields.
- **Validator assumptions corrected against telephone reality:** callee may say hello first; a closing followed by a
  short "ok" is an ending; speech after `<end_call/>` needs no STT event; weekdays derived from a visible date are
  calendar inference, not leakage.
- **STT classification:** "19 → 10 9" is a recognition error (number segmentation); Creta→Greta is a low-consequence
  near-spelling error and no longer counts as an STT-robustness test on its own.
- **Diversity:** scenario `world_variants` sampled per call (estimate 4, reschedule 3); matched families can pin one.
- **Speakability:** ISO dates, snake_case fields and seconds-precision times in agent speech are flagged.
- Withdrawn: the reported Telugu script in TR-05237461018a (no Telugu code points; confirmed by the user).

## Phase 6 (2026-11-18): conversational logic — speakers knew the scenario
Evidence: LOGIC_AUDIT.md (38 calls; 3 with logic defects, 19 minor, 16 natural by model review, which under-detects —
it rated TR-2026722a8798 only "minor" until calibrated) and registries/empirical/turn_shape_2026-11-18.json.
Root causes found in the actual prompts/configs:
1. **The test designer's summary was handed over as the speaker's goal.** `situation()` printed
   `customer_objective` ("Move tomorrow's service appointment to a day that suits the household") as "Call purpose".
   The author therefore had to make the customer want a reschedule, without a reason, and the agent proposed one
   (TR-005bf591d2b8, TR-22b31b7538aa: agent offers rescheduling before any problem is raised; "nobody at home" with no
   pickup ever mentioned — the author's invented justification for "suits the household").
2. **Outbound calls had no business purpose.** 6 of 8 scenarios are outbound; none said why the agent rings.
3. **No private, ordinary reason** for the customer, so authors invented context to justify the designed outcome.
4. **Profiles were stacked and printed** (v2–v4): TR-2026722a8798's config carries frustrated + chatty + high
   talkativeness + time pressure + misconception + childcare + two STT targets; the opening turn verbalises them
   almost field by field. Diagnostic instructions asked to "make the decision necessary" without forbidding planted
   evidence, so the author added daily-use detail that later makes the STT error recoverable.
5. **Turn shape (measured, aggregate):** v2–v4 customer turns too long (22% of opening turns >20 words vs 0.7% in
   723 real calls; answers median 11 words vs 5); v5 swung too short (median 2–3 words vs 6; 77% ≤3 words vs 39%).
   "Shorten everything" is not the fix.
6. Hypothesis, unverified: the language block's domain word list ("pick-up", "drop") cues pickup talk.
Fixes (no new modules): scenario `business_purpose` + sampled private `customer_reasons`; situation rewritten from
the speakers' perspective ("private background … they say only what the moment needs"); behaviour knowledge 1.4
`conversational_logic` CL1–CL8 with examples/counterexamples + EV1 (empirical turn shape); diagnostic rule against
planted evidence with clarification credited; logic reviewer v1→v2 with calibration anchors.
