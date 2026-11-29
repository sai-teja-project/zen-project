# Phase 4 — analyses and plans (2026-11-17)

## 1. Diagnostic failures in experiment arm C (§12)
Both arm-C diagnostic calls were rejected; arm B's calls on the **same configurations** were accepted.

| Call | Rejection | Root cause | Related to colloquial retrieval? |
|---|---|---|---|
| ta-IN SALES-EMI (STT diagnostic) | `tool_result_mismatch` at the EMI quote | the author wrote EMI 24,532; the sandbox computes 24,531 (₹1 arithmetic error) | No. An ordinary generation error in an authored tool result |
| kn-IN RESCHEDULE (STT diagnostic) | `ungrounded_weekday` | STT turned "19ನೇ" into "9ನೇ"; the agent asked "9th, or 19th Thursday?". 19 was never visible (it could equally have been 29) | No. The author used hidden reference speech when designing the clarification: an information-boundary error that the STT-diagnostic mode makes more likely |

Evidence that retrieval did not cause them: the retrieved examples were about appointments/time and money in unrelated
domains, and the C agents used 21 of 414 retrieved words versus 19 in B (no uptake at all, see
`data/experiments/exp5/colloquial_retrieval_inspection.txt`). Two failures cannot support any causal claim; both are
preserved (`data/datasets/exp5-C/history/`, handoff responses kept).

Prevention (class level, not trace level): authored tool results should be computed, not written; the generator could
emit `"result": "<from tool>"` and replay fill it before validation. That would turn FC-REPLAY-COMPLETION and these
arithmetic failures into non-issues **only if** the dialogue after a tool result is generated after the result is
known (staged authoring at tool boundaries). Not implemented yet; recorded as the main open design option.

## 2. Colloquial retrieval inspection (§10)
- Language match: 64/64 retrieved examples in the call's language.
- Domain: 0 automotive (the corpus has none); a car-estimate call got real-estate and travel phrasing.
- Multi-phrase rows: 11/64 despite ranking against them.
- Uptake: 21/414 distinctive words reused by C agents vs 19/414 by B agents that never saw them → none measurable.
- Conclusion: the null C-vs-B result shows the retrieval was inert, not that the colloquial data is useless. The
  evidence-verified skills layer (`registries/linguistic/skills/`) is the better vehicle; it is not yet tested.

## 3. Customer-side conversational resource — collection plan (§10)
The corpus contains only agent speech. Needed, per language, in priority order:
1. **Unscripted native role-play** (preferred, no privacy risk): pairs of native speakers, one with a private
   customer goal card (e.g. "your service is tomorrow but you can't make it; you prefer a weekday morning"), one with
   the agent's business instructions; phone audio recorded and transcribed; 20–30 short calls per language across
   enquiry, change, complaint, refusal and payment situations. Annotate turn fragments: short answers, partial
   answers, indirect requests, implicit references, repairs, refusals, deferrals, endings.
2. **Authorised production fragments**: from anonymised calls (names, numbers, addresses masked), extract only short
   2–4 turn fragments with communicative-function labels; never whole calls. k-anonymity rule as in the earlier
   aggregate study (fragment seen in ≥3 calls, ≤5 tokens) for anything released into the repository.
3. **Annotation schema** (extends `colloquial_register.jsonl`): `speaker_role` (customer|agent), `function`
   (answer_short, answer_partial, indirect_request, reference, repair, refusal, deferral, closing, backchannel),
   `context` (what was just asked), `text`, `script_notes`, `annotator_native: true`, `source` (roleplay|production).
4. Do not substitute LLM-written examples for this; any synthetic example must be labelled synthetic.

## 4. Interruption and disturbance calibration (§11)
Measured on the bounded production sample (`registries/empirical/interruption_calibration_2026-11.json`, aggregate
only): of 781 cut-off agent messages, **37% were followed by substantive caller speech** (genuine barge-in
candidates), 24% by very short ambiguous replies, 19% by the end of the call, 8% by a backchannel only (playback
should not have been cut), 8% by echo of the agent's own audio (4 calls), 3% by carrier/voicemail audio, 1% by noise.
The earlier knowledge-layer statement "agents are cut off often" overstated genuine interruptions about 2.7×.
Plan:
- Keep interruption as a configurable, low-default naturalistic tendency (not zero, not a rule); measured rates stay in
  `registries/empirical/`, assumed rates in `configs/sampling/` and are labelled as assumptions.
- Model the non-human causes (backchannel-triggered cut, echo, carrier audio, noise) as separate diagnostic voice
  conditions, since they test different agent behaviour from a real barge-in.
- Real calibration needs audio timing (overlap start/end, VAD events), which `chat_history` does not contain; request
  harness-level event logs.

## 5. Reviewer and extractor calibration methodology (§13)
Two instruments, calibrated separately:
1. **Realism/semantic reviewer.** Calibration set: ~60 calls per language group, built from (a) accepted calls left
   unchanged (clean controls), (b) calls with one controlled defect injected deterministically (leak of hidden
   speech, wrong amount after a tool result, action after withdrawal, stale time claim, wrong outcome label,
   unrealistic drama inserted), (c) calls with legitimate but unusual agent behaviour. Labels come from the injection
   (known answers) plus 2 native-speaker annotators for realism, with adjudication.
2. **Opportunity extractor (discovery).** Calibration set: decision points labelled by 2 subject-matter reviewers as
   valid / trivial / invalid for each candidate sub-axis, with reasons; include ordinary decisions and points that
   look relevant but are not discriminative.
Metrics: precision, recall, false-positive and false-negative rates per category and per language; Cohen's κ between
humans and between human and model; severity accuracy for the reviewer; for the extractor, the share of accepted
opportunities whose checks distinguish a deliberately wrong candidate response from a correct one.
Independence: the reviewer and extractor must not see generation prompts; injected defects must not come from the same
generator; agreement between two related model reviewers is not counted as validation.
