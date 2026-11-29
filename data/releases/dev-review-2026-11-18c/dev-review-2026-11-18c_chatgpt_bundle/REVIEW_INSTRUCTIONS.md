# Reviewing ZenVoice-Bench traces (internal development review)

These calls are synthetic and **not** benchmark-ready. A call marked "passed checks" has only passed the deterministic
validators. Your review decides what is actually right.

## What to look at
Read each call in `traces.md` (or on the trace review page). Each event is labelled:
- **CUSTOMER SAID** — what the customer really said (the agent never sees it).
- **AGENT RECEIVED** — what speech-to-text gave the agent. *RECOGNITION DIFF* lines are real recognition errors; *normalisation* lines are formatting only.
- **AGENT** — what the agent said; ⟦NOT HEARD: …⟧ was cut off and never reached the customer.
- **TOOL CALL / RESULT** — real executions in the business sandbox.

Judge one or more of these dimensions:

| Dimension | Ask yourself |
|---|---|
| linguistic_naturalness | Would a native speaker say this, in this situation? |
| colloquial_authenticity | Is the register everyday spoken language, not written or translated? |
| code_mixing | Is the English/vernacular mix natural for this speaker and region? |
| customer_realism | Does the customer behave like a real person, not a helper for the agent's script? |
| agent_realism | Does the agent sound like a good human agent (not robotic, not over-polished)? |
| interaction_progression | Does the call flow plausibly (topics, interruptions, silences, endings)? |
| business_correctness | Are actions, amounts, dates, consent and outcomes right? |
| stt_plausibility | Could a real recogniser plausibly produce this error from this speech, in this language? |
| evaluation_validity | Would a model be judged fairly at this point (enough evidence, no hidden information)? |

## How to record feedback
One finding per command. Use the event id from the trace. Record good examples too (`--category POSITIVE`).

```bash
.venv/bin/zen feedback-add \
  --trace-id TR-3b9e37f909a7 --event E7 --language kn-IN \
  --dimension stt_plausibility --category FC-STT-IMPLAUSIBLE --severity major \
  --excerpt "ಆಗಿದೆ" --suggestion "a plausible error would be ..." \
  --explanation "Two independent edits flip the meaning; real STT rarely does both." \
  --root-cause stt --affects-validity --reviewer <your-name> --native-speaker

# a good example worth keeping
.venv/bin/zen feedback-add --trace-id TR-2026722a8798 --event E11 --language ta-IN \
  --dimension agent_realism --category POSITIVE --explanation "Natural, specific confirmation of a doubtful number." \
  --reviewer <your-name> --native-speaker
```

`--category` is a failure class from `registries/feedback/failure_classes.yaml` (e.g. FC-AUTHORIZATION,
FC-CUSTOMER-BOUNDARY, FC-STT-IMPLAUSIBLE), `FC-NEW` if none fits, or `POSITIVE`.
Use `--affects-validity` when the issue makes a trace or test point untrustworthy; `--realism-only` when it does not.

## When reviewers disagree
```bash
.venv/bin/zen feedback-adjudicate --ids FB-1a2b3c4d,FB-5e6f7a8b --decision split \
  --rationale "both expressions are natural in Kannada; neither is an error" --action none
```
Decisions: accepted, rejected, split (both valid), needs_native_review. A preference is never turned into a hard rule
automatically; accepted findings are fixed at the failure-class level (validator, knowledge layer, sampling, prompt)
with a regression test.

`zen feedback-summary` shows findings by failure class, source (human vs reviewer model), severity and decision.

## Conversational logic (added 2026-11-18)
For each exchange ask: why did this person say this now; does it answer what was asked; is it reacting to something
actually said; is anyone announcing their "profile" (emotion, background, plan) rather than talking; is the customer
conveniently helping the test (extra detail that later makes an error recoverable); does an outbound agent say why it
called, and does it only offer changes the customer asked for; do customers use human units ("five years",
"Thursday evening", "that one"). Mark `defect` only when a listener would find it unmotivated or illogical; unusual but
plausible behaviour is not a defect. Tool: prompts/semantic_validation/logic_review_v2.md.
