# Root-cause analysis of the first 30-call pilot (cc-pilot) and corrections

Inspected: canonical traces (`data/datasets/cc-pilot/traces/*.jsonl`), the site export (`site/data.json`,
`traces.md`), prompt v1, sampler, validators, extractor, rubrics. Numbers below are measured.

## Confirmed export defects (not in the canonical data)
| Observation | Cause | Fix |
|---|---|---|
| STT errors shown with empty "said" text | `site/data.json` dropped `source_event_id`, so the reference speech could not be looked up. Canonical: 6/6 STT errors have reference speech | Review export rewritten from canonical JSON (`zen.export.review`, `zen review-export`) |
| Interruption labels without visible interruptions | Same dropped field: 5 `tts_interrupted` events in canonical data, 1 rendered | Same |

## Confirmed implementation / methodology defects
| Defect | Root cause | Fix |
|---|---|---|
| Evaluation at variant level; 5.4 labels per checkpoint, 74% of them four "always-on" labels | Rubrics were keyed by variant and four had `auto: true` with an always-true trigger | Rubrics are now per sub-axis (`registries/evaluation/subaxis_rubrics/`); variants are guidance/manifestations; nothing is attached unconditionally; a 5-check gate (trigger, visibility, opportunity, scope, evidence) with recorded rationale. Now 1.4–1.5 sub-axes per checkpoint |
| Calls starting mid-flow | Prompt v1 had no call-lifecycle guidance; outbound backend prefetch was an in-call tool call before the greeting (10/30 calls) | Prompt v2 (complete-call, conversation-first); `phase: pre_call`; `check_lifecycle` rejects in-call tools before anyone speaks |
| "Messy" calls that were not messy (3.5 customer turns/call; 0/16 intended-messy observed messy) | Complexity was only an input label; nothing measured what happened; the author (me) compressed calls toward checkpoints | `observe_complexity` stores observed level/phenomena separately; warning when intended messy is not realised |
| Irrelevant/incoherent sampled conditions (8 irrelevant misconceptions, 8 incoherent environments, 3 "expired cover" calls with active cover) | Global, independent attribute pools; scenario allowed `rsa_cover: active` | Scenario-conditioned sampler: persistent traits vs initial emotion; misconceptions only from the scenario; coherent environment profiles; RSA-EXPIRED fixed to expired |
| Towing dispatched without the requested destination | Tool contract had no destination field | `create_rsa_request.destination`; sandbox rejects towing without it |
| Safety asked but not established before dispatch | Policy did not require re-asking | Policy P0; semantic audit checklist; checkpoint assertions |
| "After 6 PM" booked as 18:00 | Reference error; no deterministic check possible across languages | Prompt rule, audit checklist, temporal assertions in diagnostic calls |
| Agent tool arguments using values the customer had not yet said | Number grounding covered speech only | `ungrounded_tool_argument` with derivation (sums, differences, lakh/thousand words) |
| Payment link "not possible" | Workflow mentioned it; tool enum lacked it | `send_document` gains `payment_link`, `document_checklist` |
| Complaint refusal could not be represented | Scenario terminal states too narrow | `declined` added |
| Handoff responses served stale | Client cache applied to handoff files | Handoff provider is never cached |

## Unresolved / semantic questions (not confirmed as defects)
* Complaint notes citing "2 workshop visits": supported by the record (`workshop_visits: 2`), so not a hallucination.
* A06.S02 for a customer speaking while a tool is pending: kept as Interruption Recovery (variant "Tool Execution
  Interruption" exists), but only with the visible pending-tool trigger, never for impatience alone.

## Effect (same corrected rules applied to both pilots; `docs/pilot_comparison.txt`)
| | v1 cc-pilot | v2 pilot (matched) |
|---|---|---|
| Accepted | 15/30 (10 mid-call starts, 3 invalid configs, 2 ungrounded args) | 30/30 after 1 genuine rejection fixed (scenario registry) |
| Customer turns per call | 3.9 (accepted only) | 4.7, max 7 |
| Observed complexity | 0 messy | 5 messy, 17 moderate, 8 simple |
| Sub-axis labels per checkpoint | 1.36 (after re-extraction) | 1.49 |

Honest assessment: v2 removes the structural defects, but calls are still shorter than many real calls. These
traces were authored by Claude Code, not by a production single-pass generator; real generator behaviour still
has to be measured.
