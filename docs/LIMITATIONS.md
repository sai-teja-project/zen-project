# Limitations, assumptions and open items

> Updated for the sub-axis refactor (v2). See `docs/ROOT_CAUSE_ANALYSIS.md` for what changed and why.
> * Evaluation unit is the **sub-axis** (27 with draft rubrics, 5 explicitly unsupported, 3 unscored). Variants are
>   guidance and descriptive manifestations only; there are no variant scores or targets.
> * Pilot v2 (30 matched calls, 101 checkpoints, benchmark `pilot-v2.2`) was authored by Claude Code via the handoff
>   provider. It demonstrates the methodology and validators, not a production generator's quality; calls are still
>   shorter than many real calls (mean 4.7 customer turns) and 5/30 are observed messy.
> * Deterministic checks cannot judge naturalness, pragmatic realism or most business-intent errors (e.g. "after 6"
>   vs "at 6"); those rely on the semantic audit prompt and human/native review, which have not been run.
> * The grounding check cannot reconstruct entities spelled out piecemeal ("E F, 2210") and may reject a legitimate
>   recovery; it also only parses digit forms plus lakh/thousand words.
> * Earlier sections below describe v1 and remain true where not superseded.

## What frozen checkpoints cannot measure

Frozen checkpoints measure a candidate's next response/action **conditioned on a standardized reference
history**. They do not measure end-to-end call reliability: errors do not compound, the customer never reacts
to the candidate's own words, and the call's final state under the candidate's trajectory is unknown.

Explicitly `UNSUPPORTED_EXECUTION_MODE` (`registries/evaluation/rubrics/unsupported.yaml`, reported in coverage,
never scored): A03.S06.V01 Goal Persistence, A03.S06.V06 Progressive Goal Advancement, A03.S06.V10 Goal
Completion Validation, A06.S01.V03 Progressive Re-engagement, A06.S01.V06 Retry Limit Handling, A03.S03.V05
Variable-Length Loop Handling, A09.S01.V12 Refusal Consistency Under Persistence, A01.S03.V03 Avoid Premature
Closure. More variants likely belong here; this list needs review.

A10 Creativity has no variants in the taxonomy and is unscored. 239 of 286 variants have no rubric yet and are
reported as `unscored` (never artificially scored).

## Provisional status of everything in this pilot

* **Rubrics**: all 39 active rubrics are `draft_machine` (written by the assistant). Every verdict is marked
  `provisional`. `zen freeze` refuses without `--allow-provisional` until humans set `validation_status: approved`.
* **Fixture traces** (30 matched + 4 counterfactual) are hand-authored by the assistant through scripts. They are
  engineering test data that exercise the pipeline; they are **not** evidence of any generation model's quality,
  and the six languages' text has **not** been native-speaker reviewed. Telugu/Kannada/Malayalam/Marathi text in
  particular needs review.
* **Mock candidates/judge/auditor** are deterministic programs. Their scores (careful 0.79, eager 0.34 in the demo)
  validate the evaluator's mechanics only. Mock token counts are character-based estimates (flagged in the ledger).
* **No real model has been called.** Generator quality, judge reliability per language, real cost per accepted
  checkpoint and realistic rejection rates are all unmeasured.

## Assumptions (configurable, reversible)

* Business policies, tool contracts (24 tools), sandbox rules and record values are **synthetic** (flagged
  `synthetic: true`). The source catalogue's 46-tool catalogue was not available.
* Coverage targets (30 / 50 / 100 per variant per language) are illustrative planning defaults.
* Candidate interface `llm-interface/v1` (runtime events as user-role tags) is our assumption about how the
  production pipeline exposes barge-in, silence and tool latency; Zen Harness exposes none of these today.
* STT error operators in the language registries are hand-written, `calibrated_from_real_stt: false`.
* Applicability triggers are deterministic heuristics (e.g. temporal expressions = registry weekday/temporal words;
  multi-entity = ≥2 registrations on screen or the same tool called with different arguments). They can miss
  opportunities (false negatives are preferred over false positives).
* Script checks: Unicode block + romanised-marker lists + native-marker counts to separate Hindi from Marathi.
  `A02.S03.V03 Mixed English Word Rendering` (English words transliterated into native script) is **not** detected
  deterministically and has no rubric yet. English share is reported as a descriptive diagnostic only.
* Single-pass generation was chosen per the brief. The source artifact (`generation.html`) reports that its
  one-go draft leaked information and broke once a reference diverged; our mitigations are deterministic leak
  checks (`hidden_reference_leak`, `customer_heard_undelivered`), sandbox replay and rejection, and extraction that
  never reuses post-boundary events. Whether that suffices must be measured on real generations (A/B against the
  two-role loop is a recommended next step).

## Known gaps

* No live/adaptive customer simulation (by design for this milestone).
* No provider batch-API submission; generation uses async concurrency + disk cache + resumable jobs.
* Semantic criteria in counterfactual clean twins are inherited from the faulted checkpoint (variant lists are
  filtered, but criterion text may still mention the original misrecognition).
* Judge calibration per language (agreement with human labels) is supported by data layout but no calibration
  set exists yet.
* Only Automotive scenario definitions exist (8; 5 with fixtures). The other 59 catalogue scenarios need
  executable definitions before they can be sampled.
