# Production representativeness: labelling plan (automotive, Hindi first)

Status: **plan only (2026-11-23).** No labels have been produced and no frequency is claimed.

## Material already connected

These live in `~/zen_private_prod/`. They are private, and only aggregates may leave that folder.

| Source | Calls | What it carries |
|---|---|---|
| `auto_sample.jsonl` | 358 | Each call's `chat_history` (the agent system prompt, user and assistant turns, and 36 tool messages) and its duration. **No** intent, direction, outcome or satisfaction field. |
| `good_calls.jsonl` | 318 | Calls from all domains, of which 22 are automotive. They passed a quality gate and a blind grade. |

Agent concentration in `auto_sample`: 26 agents in total, of which 11 have 10 or more calls, and 3 have 40 calls each. Only 21 of the 358 calls (6%) contain any tool event.

## What each call will get (labels)

| Label | Values | Evidence used |
|---|---|---|
| use case | AUT-01 … AUT-06, or `other` | The agent system prompt plus the transcript |
| scenario | One of the 67 catalogue scenarios, or `not_in_catalogue` | The transcript |
| direction | inbound / outbound | Who opens the call, and whether a business purpose is stated first |
| scenario sequence (workflow) | An ordered list of catalogue scenarios | The transcript |
| outcome | completed / deferred-callback / transferred / declined / abandoned / unknown | The final turns, plus any tool results |
| customer initiative | Raises their own goal / only responds | Customer turns |
| recognition trouble | repeat-request / misrecognition visible / none | Agent and customer repair turns |
| tool use | none / lookup / write / error-recovery | Tool messages (only 21 calls have any) |

## How the labelling will be done

1. **Two independent blind labellers per call:** Sonnet and Gemini, using the same schema, and seeing only the call. Agreement (Cohen's κ) is reported per label.
2. **Disagreements** go to a third pass, and then into a small sample for the owner's review.
3. **Uncertainty** is reported as **agent-clustered** bootstrap confidence intervals, so that the 3 forty-call agents cannot dominate the result. The effective sample size is close to the number of agents (about 26), not the number of calls (358).
4. **Approval needed:** about 716 labelling requests, an estimated $1–3. This needs the owner's approval, because it is model spend.

## What can and cannot be estimated

| Distribution | Expected reliability | Why |
|---|---|---|
| Call length, customer turns, agent and customer brevity | **Reliable** | Already measured directly |
| Inbound/outbound mix, coarse outcome class (completed / transferred / deferred) | **Moderate** | Inferable from the transcript; agent-clustered |
| Use-case mix (6 classes) | **Moderate, biased** | It reflects *which agents are deployed* and their traffic, not the overall customer population |
| Scenario-level frequencies (67 classes), composition frequencies | **Unreliable** | 358 clustered calls are spread over 67 classes, and most classes will have fewer than 5 calls |
| Tool-error recovery and mutation frequency | **Unreliable** | Only 21 calls have any tool events |
| Customer satisfaction, real task success | **Not estimable** | There is no outcome evidence beyond the end of the transcript |

## How the labels may be used

- Labels may set the **production-representative** stratum weights **only at the levels shown as reliable or moderate above**, and with their confidence intervals.
- The scenario-level mix stays design-based, and is labelled as such.
- No production weights are applied until the labels exist and the owner has reviewed them.
