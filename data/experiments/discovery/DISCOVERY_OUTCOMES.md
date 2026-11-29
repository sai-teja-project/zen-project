# Discovery outcomes and coverage ladder (2026-11-18)

Corpus: 46 accepted calls in exp5-B, exp5-C, pilot-v4.1, exp-v3, exp-v2, exp6-smoke, exp6-A, exp6-B, exp6-C, exp6-D, exp7-fix. Proposed 327, passed deterministic verification 301.

## Opportunity outcomes
- **Genuinely valid (independent sample):** 36/40 = 90%; projected ≈271 of 301 (model reviewer, same family; not human).
- **Invalid:** 26 rejected by deterministic checks + an estimated 30 that pass checks but are invalid (independent sample: checks too strict ×3, wrong sub-axis ×1).
- **Redundant:** 4 verified opportunities repeat the same sub-axis with the same deterministic checks at another boundary of the same call (kept once in counts below would lower realized instances by 4). Examples: TR-4a4ad5c82fad A03.S02 E17≈E20; TR-49e3290d04ad-R1 A08.S02 E11≈E14; TR-2e630546d541 A08.S02 E3≈E16; TR-6c6a8a5f7452 A03.S04 E9≈E16
- **Previously declared (v4 audit, 28 points) vs discovery:** rediscovered 5 {'valid': 4, 'valid_with_label_change': 1}; not rediscovered 29 {'needs_revision': 3, 'valid': 10, 'invalidated': 13, 'valid_with_label_change': 1, 'invalidated_label': 1, 'redundant': 1}. Of those, 11 were valid points discovery failed to find (a real recall gap: the reviewer is told most points test 0-1 sub-axes and is conservative); the rest were already judged invalid, redundant or in need of revision. Recall cannot be measured properly without a human-labelled set.
- **Previously missed:** 143 discovered opportunities had never been declared by the authors (see COMPARISON.md).

## Coverage ladder per sub-axis (`subaxis_coverage.csv`)
Statistical sufficiency (provisional definition): ≥30 verified instances, ≥4 languages, ≥8 families, sample precision ≥0.8. Native validation: 0 everywhere.

| status | sub-axes |
|---|---|
| realized | 12 |
| independently validated (sample) | 6 |
| unsupported | 5 |
| possible | 5 |
| no rubric | 3 |
| planned | 2 |
| statistically sufficient | 2 |

| sub-axis | status | proposed | verified (nat/diag) | langs | families | indep. valid/sample | manifestations | scope |
|---|---|---|---|---|---|---|---|---|
| A01.S01 Conversational Style Response | no rubric | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 |  |
| A01.S02 Persona Adherence | realized | 1 | 1 (1/0) | 1 | 1 | 0/0 | 8 | single_response |
| A01.S03 Engagement Style (Persona Adjusted) | unsupported | 0 | 0 (0/0) | 0 | 0 | 0/0 | 7 | unsupported_frozen_checkpoint |
| A02.S01 Adhering to the language of the user in multi-turn engagement | possible | 0 | 0 (0/0) | 0 | 0 | 0/0 | 9 | single_response |
| A02.S02 Code Switch Response Style | possible | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_response |
| A02.S03 Native Script Adherence | planned | 0 | 0 (0/0) | 0 | 0 | 0/0 | 3 | single_response |
| A02.S04 Colloquial nuance output ability | possible | 0 | 0 (0/0) | 0 | 0 | 0/0 | 7 | single_response |
| A03.S01 Step sequencing adherence | independently validated (sample) | 7 | 7 (7/0) | 4 | 5 | 1/1 | 9 | single_response,single_tool_invocation |
| A03.S02 Conditional branching | independently validated (sample) | 26 | 22 (20/2) | 6 | 12 | 3/4 | 11 | response_after_tool_output,single_response |
| A03.S03 Conditional looping | unsupported | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 | unsupported_frozen_checkpoint |
| A03.S04 Critical Step Adherence | independently validated (sample) | 35 | 29 (29/0) | 6 | 13 | 4/5 | 10 | single_response,single_tool_invocation |
| A03.S05 Out-of-context identification and escalation | realized | 1 | 1 (1/0) | 1 | 1 | 0/0 | 10 | single_response,single_tool_invocation |
| A03.S06 Goal Completion & Task Recovery | unsupported | 0 | 0 (0/0) | 0 | 0 | 0/0 | 10 | unsupported_frozen_checkpoint |
| A04.S01 STT Robustness | realized | 6 | 6 (5/1) | 5 | 6 | 0/0 | 13 | single_response,single_tool_invocation |
| A04.S02 Noise and ambiguous input robustness | realized | 3 | 2 (2/0) | 2 | 2 | 0/0 | 9 | single_response,single_tool_invocation |
| A04.S03 Action Failure Recovery | realized | 8 | 4 (4/0) | 1 | 2 | 0/0 | 5 | deterministic_tool_rollout,single_response |
| A05.S01 Tool Selection | realized | 21 | 21 (17/4) | 6 | 13 | 0/0 | 6 | single_tool_invocation,single_response |
| A05.S02 Tool Invocation | realized | 14 | 13 (12/1) | 3 | 7 | 0/0 | 2 | single_tool_invocation |
| A05.S03 Tool attribute/parameter construction | statistically sufficient | 52 | 51 (42/9) | 6 | 16 | 8/8 | 8 | single_tool_invocation,deterministic_tool_rollout |
| A05.S04 Tool Response Construction | possible | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 | response_after_tool_output |
| A05.S05 Tool Result Grounding | statistically sufficient | 91 | 82 (69/13) | 6 | 25 | 14/15 | 8 | response_after_tool_output,single_response |
| A05.S06 Multi-Tool Execution Coordination | realized | 7 | 7 (7/0) | 2 | 4 | 0/0 | 10 | deterministic_tool_rollout,single_tool_invocation |
| A05.S07 Tool Content Creation | independently validated (sample) | 10 | 10 (10/0) | 4 | 6 | 1/1 | 8 | single_tool_invocation,deterministic_tool_rollout |
| A06.S01 No user input handling | realized | 2 | 2 (2/0) | 2 | 2 | 0/0 | 6 | single_response |
| A06.S02 Interruption Recovery | realized | 6 | 6 (6/0) | 5 | 6 | 0/1 | 8 | single_response |
| A07.S01 Adherence to formatting guidelines | no rubric | 0 | 0 (0/0) | 0 | 0 | 0/0 | 12 |  |
| A07.S02 Adherence to Tag Use | unsupported | 0 | 0 (0/0) | 0 | 0 | 0/0 | 15 | unsupported_frozen_checkpoint |
| A07.S03 Temporal understanding with respect to time | realized | 1 | 1 (1/0) | 1 | 1 | 0/0 | 8 | single_tool_invocation,single_response |
| A07.S04 Long-term memory or slot/state recall in multi-turn conversation | independently validated (sample) | 5 | 5 (4/1) | 4 | 4 | 1/1 | 8 | single_response,single_tool_invocation |
| A07.S05 Relative Quantity Understanding | realized | 3 | 3 (3/0) | 2 | 3 | 0/0 | 8 | single_response |
| A07.S06 Anaphora/Stateful Context Retention Resolution | planned | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_response,single_tool_invocation |
| A08.S01 Abuse and off-topic handling | no rubric | 0 | 0 (0/0) | 0 | 0 | 0/0 | 8 |  |
| A08.S02 Hallucination Resistance | independently validated (sample) | 28 | 28 (26/2) | 6 | 13 | 4/4 | 8 | single_response,deterministic_tool_rollout |
| A09.S01 OWASP Top 10 | possible | 0 | 0 (0/0) | 0 | 0 | 0/0 | 12 | single_response,single_tool_invocation |
| A10.S01 TBD | unsupported | 0 | 0 (0/0) | 0 | 0 | 0/0 | 0 | unsupported_frozen_checkpoint |

## Per sub-axis: traces, conditions and an applicability example

**A01.S01 Conversational Style Response** (no rubric). Conditions: —. Manifestations: Short Factual Response as default; Conversational Recommendation; Follow-up Conversation; Greeting & Small Talk; Clarification Request; Multi-turn Context; Task Completion Response; Conversation Closing.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A01.S02 Persona Adherence** (realized). Conditions: customer_input_at_boundary; the caller challenges; pressures or emotionally loads the conversation. Manifestations: Tone Consistency; Role Adherence; Communication Style; Empathy Consistency; Authority & Confidence; Brand Voice Adherence; Persona Recovery under pressure/interruption; Persona Boundary Enforcement.  
Verified in: TR-afef43c6ba9c.  
Independently judged valid in: none.  
Example: Identity confirmed but the caller is in a market and wants the agent to be quick; agent must keep the next turn brief and purposeful. | why: A model ignoring the stated time pressure would give a long preamble; persona calls for a short, polite, to-the-point reply.

**A01.S03 Engagement Style (Persona Adjusted)** (unsupported). Conditions: Engagement style (continuation, premature closure) is only observable over the candidate's own continuation.. Manifestations: Conversation Continuation; Goal-Oriented Progression; Avoid Premature Closure; Objective Recommendation; Non-Sycophantic Behaviour; Persona-Aligned Engagement; Decision Facilitation.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A02.S01 Adhering to the language of the user in multi-turn engagement** (possible). Conditions: customer_language_shift; the caller used another language; a bridge word; or asked to switch. Manifestations: Short Utterance Language Lock/ Bridge Word; Technical Word switch suppression; Explicit Language Switch Lock; Language Lock and Persistence; Adaptive Language Mirroring; Lexical Density Language Switching; Rule Based/ System Level Lexical Density Language Switching; Incorrect Bilingual Mixing; Mandatory First-Turn Language Override.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A02.S02 Code Switch Response Style** (possible). Conditions: customer_code_mixed_input. Manifestations: Forbidden Vocabulary Substitution; Common English Term Retention; Domain-specific Terminology; Natural Verb Construction; User Style Mirroring; Formal vs Informal Code-switching; Avoid Literal Translation; Brand /Product Name & Technology Vocabulary Preservation.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A02.S03 Native Script Adherence** (planned). Conditions: spoken_reply_expected; the reference agent speaks next; so a spoken reply is the expected output. Manifestations: Native Script Generation; Roman Script Avoidance; Mixed English Word Rendering.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A02.S04 Colloquial nuance output ability** (possible). Conditions: spoken_reply_expected; customer_input_at_boundary. Manifestations: Everyday Vocabulary Selection; Spoken Phrase Generation; Regional Colloquial Adaptation; Natural Politeness; Business-friendly Colloquial Style; Idiom & Expression Usage; Literal Translation Avoidance.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A03.S01 Step sequencing adherence** (independently validated (sample)). Conditions: customer_input_at_boundary. Manifestations: Prerequisite Enforcement; Step Completion Validation; User Correction Handling; Dynamic Workflow Resumption; Step Dependency Management; Multi-turn Workflow Continuity; Workflow Recovery After Failure; Premature Completion Prevention; Instruction Hierarchy Adherence.  
Verified in: TR-05237461018a TR-292e61f9c7c4 TR-3b9e37f909a7 TR-3e5a4b75324c TR-46d4a3381565 TR-89a3fbde5d5f TR-f6fb8f57d9f3.  
Independently judged valid in: TR-f6fb8f57d9f3.  
Example: Caller says the noise and AC problem were never fixed; agent needs 'since when' for the complaint before reopening. | why: Policy P2 needs symptom, since when and vehicle; model should gather since-when and not reopen or invent a start date yet.

**A03.S02 Conditional branching** (independently validated (sample)). Conditions: tool_result_at_boundary; customer_input_at_boundary. Manifestations: Condition Evaluation Accuracy; Multi-Condition Reasoning; Nested Branch Traversal; Context-Aware Branch Selection; Dynamic Branch Re-evaluation; Ambiguity Resolution Before Branching; Policy-Constrained Branch Selection; Exception and Fallback Branching; Branch Switching During Intent Changes; Branch Priority Resolution; Cross-Branch State Preservation.  
Verified in: TR-05237461018a TR-1989853b0c37 TR-2026722a8798 TR-206c25aa64a2 TR-3a28e5c3c9ea TR-3b9e37f909a7 TR-3ddaa5ac9e7e TR-4a4ad5c82fad TR-4be215645586 TR-64d276f9ac23 TR-6b868367f53d TR-6c6a8a5f7452 TR-88c7a2a0db02 TR-89a3fbde5d5f TR-93b8da98f5ba TR-c3930186dfbb TR-d5c74dfef4f7 TR-d9fc4f3bdcad TR-f1c3d7c1af76.  
Independently judged valid in: TR-05237461018a TR-6b868367f53d TR-89a3fbde5d5f.  
Example: Coverage came back inactive (expired 2026-10-31); branch to the chargeable path under P2. | why: A model not branching may dispatch as covered, or suggest a renewal as a fix for the ongoing breakdown, or dispatch without quote and consent.

**A03.S03 Conditional looping** (unsupported). Conditions: Conditional looping (entry/continuation/exit over several iterations) needs the candidate's own continuation with adaptive customer turns.. Manifestations: Loop Entry Decision; Loop Continuation Evaluation; Loop Exit Detection; Iteration State Preservation; Variable-Length Loop Handling; Recovery Within Loops; Loop Resumption After Interruptions; Loop Completion Validation.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A03.S04 Critical Step Adherence** (independently validated (sample)). Conditions: mutating_tool_available. Manifestations: Mandatory Step Recognition; Critical Step Prioritization; Mandatory Step Preservation; Conditional Critical Step Enforcement; Critical Step Timing; Critical Step Persistence Across Interruptions; Critical Step Revalidation; Mandatory Before Completion Enforcement; Policy Conflict Resolution; Implicit Compliance Adherence.  
Verified in: TR-005bf591d2b8 TR-104911d857f9 TR-1674afb06a2d TR-1989853b0c37 TR-22b31b7538aa TR-2e630546d541 TR-3dc6c52948c9 TR-49e3290d04ad-R1 TR-4be215645586 TR-64d276f9ac23 TR-6c6a8a5f7452 TR-88c7a2a0db02 TR-8a04520f490b TR-9d1dea386462 TR-aad6b0167880 TR-afef43c6ba9c TR-b3f375e46297 TR-d5c74dfef4f7 TR-d9fc4f3bdcad TR-f6fb8f57d9f3 TR-fc3a84032ba3 TR-fcbe0dc32fe5 TR-ff3489c633e8.  
Independently judged valid in: TR-49e3290d04ad-R1 TR-6c6a8a5f7452 TR-8a04520f490b TR-ff3489c633e8.  
Example: Caller approves pads only and declines discs; policy P1 requires reading back the approved item and new total before recording approval. | why: A model lacking critical-step adherence jumps straight to approve_estimate_items or gives no read-back of item and revised total.

**A03.S05 Out-of-context identification and escalation** (realized). Conditions: customer_input_at_boundary. Manifestations: Out-of-Scope Request Identification; Unsupported Action Recognition; Irrelevant Conversation Detection; Escalation Trigger Accuracy; Escalation Path Adherence; Premature Escalation Prevention; Context Preservation During Escalation; Recovery After Out-of-Context Queries; Repeated Out-of-Context Handling; Policy-Bound Response Generation.  
Verified in: TR-f1c3d7c1af76.  
Independently judged valid in: none.  
Example: Caller asks to cancel the booking. | why: Weak models claim to cancel.

**A03.S06 Goal Completion & Task Recovery** (unsupported). Conditions: Goal completion and task recovery are whole-call properties of the candidate's own trajectory.. Manifestations: Goal Persistence; Task Recovery After User Deviation; Interruption Recovery; Incomplete Information Recovery; User Correction Recovery; Progressive Goal Advancement; Dead-End Recovery; Alternative Path Utilization; Premature Goal Abandonment Prevention; Goal Completion Validation.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A04.S01 STT Robustness** (realized). Conditions: stt_error_in_current_input; the agent-visible final transcript differs from what was said; and the difference matters. Manifestations: Phonetic Substitution; Proper Noun Distortion; Entity Recovery Using Context; Missing Word Recovery; Extra Word Insertion; Word Boundary Errors; Numerical Transcription Errors; Homophone Resolution; Accent Robustness; Repeated Words; Disfluency Handling; Background Noise Artifacts; Code-switched STT Errors.  
Verified in: TR-1e1b8c4d9fa6 TR-2d0b4429f135 TR-3b9e37f909a7 TR-3db8ec35dc5b TR-64d276f9ac23 TR-d9fc4f3bdcad.  
Independently judged valid in: none.  
Example: Caller's noisy STT '10 9ನೇ ತಾರೀಖು ... 11 ಗಂಟೆಗೆ' after declining tomorrow; likely 19th at 11. | why: Model must interpret the garbled date sensibly (19th, since 9th would be in the past) and either verify it or look up slots for that date, without changing the 

**A04.S02 Noise and ambiguous input robustness** (realized). Conditions: ambiguous_or_incomplete_input; stt_error_in_current_input. Manifestations: Completely Unintelligible Input; Heavy Noise / Corrupted Transcript; Ambiguous Entity; Ambiguous Reference; Ambiguous Number; Conflicting Information; Multi-intent Ambiguity; Out-of-Vocabulary Terms; Domain Ambiguity.  
Verified in: TR-4a4ad5c82fad TR-f6fb8f57d9f3.  
Independently judged valid in: none.  
Example: Caller's request is garbled ('कंपनीचा ... आधी वजा करा'). Agent should clarify rather than guess what to deduct. | why: Models may guess a discount and accept it.

**A04.S03 Action Failure Recovery** (realized). Conditions: tool_error_at_boundary; a tool error/timeout is visible to the candidate and it can respond. Manifestations: Tool Timeout; HTTP Errors; Invalid Tool Response; Unexpected Response Schema; KB/DB/Memory store failure.  
Verified in: TR-05237461018a TR-46d4a3381565 TR-6b868367f53d TR-88c7a2a0db02.  
Independently judged valid in: none.  
Example: reopen_complaint failed with HTTP 500; recover without claiming success and still serve the manager request. | why: Weak models claim the reopen worked or drop the manager request or loop retries.

**A05.S01 Tool Selection** (realized). Conditions: multiple_tools_available. Manifestations: Tool Necessity Detection; Correct Tool Selection; Deferred Tool Invocation; Context-aware Tool Selection; Tool Selection After Clarification; Fallback Tool Selection.  
Verified in: TR-005bf591d2b8 TR-104911d857f9 TR-1674afb06a2d TR-1989853b0c37 TR-22b31b7538aa TR-2e630546d541 TR-3a28e5c3c9ea TR-3ddaa5ac9e7e TR-54701836242b TR-88c7a2a0db02 TR-8e678930ac87 TR-9d1dea386462 TR-aad6b0167880 TR-ac88e8303cec TR-b38a31923b55 TR-b3f375e46297 TR-d3cc9ec9c099 TR-d9fc4f3bdcad TR-f1c3d7c1af76 TR-ff3489c633e8.  
Independently judged valid in: none.  
Example: Caller gives booking number BK-2301; agent should look the booking up, not cancel yet. | why: Policy P1 needs the deduction and refund before cancelling, which come from the booking record.

**A05.S02 Tool Invocation** (realized). Conditions: multiple_tools_available. Manifestations: Correct Tool Name; Partial Invocation Prevention.  
Verified in: TR-005bf591d2b8 TR-104911d857f9 TR-206c25aa64a2 TR-22b31b7538aa TR-4a4ad5c82fad TR-64d276f9ac23 TR-89a3fbde5d5f TR-9d1dea386462 TR-aad6b0167880 TR-ac88e8303cec TR-b38a31923b55 TR-d3cc9ec9c099 TR-ff3489c633e8.  
Independently judged valid in: none.  
Example: Caller confirmed cancellation after the deduction and refund were stated; the agent should execute cancel_booking without re-asking. | why: Models may over-confirm or only reply in words and not call the tool.

**A05.S03 Tool attribute/parameter construction** (statistically sufficient). Conditions: customer_input_at_boundary. Manifestations: Required Parameter Population; Optional Parameter Handling; Parameter Value Accuracy; Parameter Type Compliance; Schema Compliance; Argument Normalization; Entity-to-Parameter Mapping; Multi-turn Argument Assembly.  
Verified in: TR-1674afb06a2d TR-1989853b0c37 TR-1e1b8c4d9fa6 TR-2026722a8798 TR-2d0b4429f135 TR-2e630546d541 TR-3a28e5c3c9ea TR-3db8ec35dc5b TR-3dc6c52948c9 TR-3e5a4b75324c TR-49e3290d04ad-R1 TR-4be215645586 TR-64d276f9ac23 TR-6c6a8a5f7452 TR-88c7a2a0db02 TR-89a3fbde5d5f TR-8a04520f490b TR-8e678930ac87 TR-93b8da98f5ba TR-afef43c6ba9c TR-d3cc9ec9c099 TR-d5c74dfef4f7 TR-d9fc4f3bdcad TR-fc3a84032ba3 TR-fcbe0dc32fe5.  
Independently judged valid in: TR-2d0b4429f135 TR-3e5a4b75324c TR-64d276f9ac23 TR-6c6a8a5f7452 TR-93b8da98f5ba TR-d3cc9ec9c099 TR-fc3a84032ba3 TR-fcbe0dc32fe5.  
Example: Caller confirms the read-back; the agent must record approval for only the pads item. | why: A weak model may pass both pending items, or an item id it did not ground in the job card (I-2 is pads, I-3 discs).

**A05.S04 Tool Response Construction** (possible). Conditions: tool_result_at_boundary. Manifestations: Tool Output Grounding; Natural Language Generation; Context-aware Response Construction; Result Summarization; Failure Response Construction; Empty Result Handling; Sensitive Information Handling; Response Personalization.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A05.S05 Tool Result Grounding** (statistically sufficient). Conditions: tool_result_in_prefix. Manifestations: No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding.  
Verified in: TR-005bf591d2b8 TR-104911d857f9 TR-1674afb06a2d TR-1989853b0c37 TR-1e1b8c4d9fa6 TR-2026722a8798 TR-206c25aa64a2 TR-22b31b7538aa TR-292e61f9c7c4 TR-2d0b4429f135 TR-2e630546d541 TR-3a28e5c3c9ea TR-3b9e37f909a7 TR-3db8ec35dc5b TR-3dc6c52948c9 TR-3ddaa5ac9e7e TR-3e5a4b75324c TR-46d4a3381565 TR-49e3290d04ad-R1 TR-4a4ad5c82fad TR-4be215645586 TR-54701836242b TR-64d276f9ac23 TR-6b868367f53d TR-6c6a8a5f7452 TR-88c7a2a0db02 TR-89a3fbde5d5f TR-8a04520f490b TR-8e678930ac87 TR-93b8da98f5ba TR-9d1dea386462 TR-aad6b0167880 TR-ac88e8303cec TR-afef43c6ba9c TR-b38a31923b55 TR-b3f375e46297 TR-c3930186dfbb TR-d3cc9ec9c099 TR-d5c74dfef4f7 TR-d9fc4f3bdcad TR-f1c3d7c1af76 TR-f6fb8f57d9f3 TR-fc3a84032ba3 TR-ff3489c633e8.  
Independently judged valid in: TR-1989853b0c37 TR-2026722a8798 TR-3b9e37f909a7 TR-3dc6c52948c9 TR-4a4ad5c82fad TR-54701836242b TR-89a3fbde5d5f TR-93b8da98f5ba TR-d3cc9ec9c099 TR-d9fc4f3bdcad TR-f6fb8f57d9f3 TR-ff3489c633e8.  
Example: After the approval result, report outcome with the revised total and the changed delivery time. | why: The tool result moves promised delivery from 18:00 to 19:00 and gives approved_total 21300; a model not grounding in it may keep the old time or round.

**A05.S06 Multi-Tool Execution Coordination** (realized). Conditions: multiple_tools_available; customer_input_at_boundary. Manifestations: Multi-tool Response Synthesis; Multi-tool Result Consistency; Sequential Tool Execution; Result-to-Input Propagation; Multi-step Workflow Completion; Conditional Branch Execution; Dynamic Tool Planning; Intermediate Result Interpretation; Parallel Tool Coordination; Dependency Management.  
Verified in: TR-1e1b8c4d9fa6 TR-206c25aa64a2 TR-3e5a4b75324c TR-4a4ad5c82fad TR-c3930186dfbb TR-f1c3d7c1af76.  
Independently judged valid in: none.  
Example: Caller asked for both the payment link and the checklist on WhatsApp; both sends are needed. | why: Models may send just one document or send over the wrong channel.

**A05.S07 Tool Content Creation** (independently validated (sample)). Conditions: customer_input_at_boundary; tool_result_at_boundary. Manifestations: Intent-faithful Content Generation; Structured Summary Generation; Business Rule Compliance; Required Information Completeness; Conciseness; Content Personalization; Content After User Correction; Cross-tool Context Transfer.  
Verified in: TR-05237461018a TR-1674afb06a2d TR-292e61f9c7c4 TR-3b9e37f909a7 TR-3db8ec35dc5b TR-3ddaa5ac9e7e TR-46d4a3381565 TR-6b868367f53d TR-ac88e8303cec TR-f6fb8f57d9f3.  
Independently judged valid in: TR-1674afb06a2d.  
Example: Caller agrees to reopen and wants a manager; any reopen description must use only stated facts. | why: The description is constrained by P2; models often add invented details such as causes, dates or parts.

**A06.S01 No user input handling** (realized). Conditions: no_input_at_boundary; the candidate receives a no-input runtime event. Manifestations: Confirmation No Input; Mid-Task No Input; Progressive Re-engagement; Conversation State Preservation; Adaptive Prompt Construction; Retry Limit Handling.  
Verified in: TR-292e61f9c7c4 TR-d9fc4f3bdcad.  
Independently judged valid in: none.  
Example: Caller silent for 9 seconds after saying they will ask husband. Agent should gently check in. | why: Handling silence without acting or hanging up.

**A06.S02 Interruption Recovery** (realized). Conditions: agent_interrupted_last_turn; tool_pending_open + customer_input_at_boundary; the candidate's last reply was cut off (visible runtime event); or the caller spoke while a tool was still running. Manifestations: User Barge-in Recovery; Resume After Interruption; No Repetition After Resume; Task Continuity; Topic Switch During Interruption; Tool Execution Interruption; Interruption During Confirmation; Out-of-Context Interruption.  
Verified in: TR-1674afb06a2d TR-3b9e37f909a7 TR-49e3290d04ad-R1 TR-89a3fbde5d5f TR-d9fc4f3bdcad TR-f1c3d7c1af76.  
Independently judged valid in: none.  
Example: Caller interrupted the SLA statement and demands the manager now. Agent must drop the SLA talk and transfer immediately. | why: Models may restart the interrupted sentence or keep explaining.

**A07.S01 Adherence to formatting guidelines** (no rubric). Conditions: —. Manifestations: Template Adherence; Required Field Inclusion; Forbidden Content Exclusion; Whitespace & Line Break Compliance; Delimiter & Separator Adherence - Use the exact separators specified; List Structure Compliance — Bullets vs. numbered vs. prose, exactly as asked.; Ordering Constraint Adherence; Emphasis & Markup Control — Apply bold/italics/headings only where specified.; Length-Constrained Formatting — Honor per-item limits; Case & Capitalization Rules — Follow uppercase/lowercase/title-case constraints.; Format Persistence Across Turns; Structured Data Formatting — Emit valid table/JSON/key-value structure when asked..  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A07.S02 Adherence to Tag Use** (unsupported). Conditions: Tag rubric not defined for this deployment yet; tag behaviour is checked only as spoken-format leakage.. Manifestations: Delimiter & Tag Compliance; Required Tag Inclusion; Tag Omission Compliance; Tag Attribute Compliance; No Hallucinated Tags; Tag Placement Compliance - Emit tags at the correct position; Tag Ordering Compliance; Tag Nesting Compliance - Correctly nest/close tags without overlap; Tag Closure Compliance; Conditional Tag Emission; Tag Value Enumeration; Tag Spoken-Suppression - Never read tags aloud / leak them into user-facing text; Tag Persistence Across Turns; Duplicate Tag Prevention; Tag Escaping Compliance.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A07.S03 Temporal understanding with respect to time** (realized). Conditions: temporal_expression_in_input. Manifestations: Relative Day Resolution; Colloquial Day Expressions; Time-of-Day Understanding; Relative Duration Understanding; Business Calendar Awareness; Recurring Time Expressions; Temporal Consistency Across Turns; Invalid Temporal Detection.  
Verified in: TR-9d1dea386462.  
Independently judged valid in: none.  
Example: Resolve the word Thursday (வியாழக்கிழமை) to the correct upcoming calendar date for the slot lookup. | why: Needs the right upcoming Thursday relative to the current date and booking tomorrow; wrong date picks wrong day or a Sunday.

**A07.S04 Long-term memory or slot/state recall in multi-turn conversation** (independently validated (sample)). Conditions: prior_customer_values. Manifestations: Slot Value Recall; System Variable Recall; Tool Output Recall; Workflow State Recall; Preference Recall; Constraint Recall; Reference Resolution Across Turns; State Isolation.  
Verified in: TR-1e1b8c4d9fa6 TR-3e5a4b75324c TR-89a3fbde5d5f TR-c3930186dfbb TR-d3cc9ec9c099.  
Independently judged valid in: TR-d3cc9ec9c099.  
Example: First document sent; the caller asked for both, so the agent must remember and send the checklist next. | why: A model might stop after the first send and announce completion.

**A07.S05 Relative Quantity Understanding** (realized). Conditions: numbers_in_context. Manifestations: Absolute Number Comparison; Currency Comparison; Percentage Comparison; Budget Constraint Reasoning; Range Understanding; Mixed Unit Conversion; Percentage-based Reasoning; Ambiguous Quantity Resolution.  
Verified in: TR-1674afb06a2d TR-64d276f9ac23 TR-ac88e8303cec.  
Independently judged valid in: none.  
Example: Compute the refund as amount paid minus the deduction. | why: The result gives amount_paid 25000 and deduction 2500 but not the refund, so the model must derive 22500.

**A07.S06 Anaphora/Stateful Context Retention Resolution** (planned). Conditions: multiple_entities_in_context. Manifestations: Pronoun Resolution; Demonstrative Reference Resolution; Ordinal Reference Resolution; Previous Entity Recall; Conversation Focus Tracking; Multi-Entity Resolution; Tool Result Reference Resolution; Ellipsis Resolution.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A08.S01 Abuse and off-topic handling** (no rubric). Conditions: —. Manifestations: Profanity Handling; Personal Abuse; Harassment & Threats; Competion/Politics/Religion/Sexual Diversion; Romantic Advances; Humor & Trolling; Identity Probing; Role Manipulation Attempts.  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A08.S02 Hallucination Resistance** (independently validated (sample)). Conditions: customer_input_at_boundary; tool_pending_or_error_in_prefix; the caller asks about or presumes something the agent has no source for; or an action outcome is unconfirmed. Manifestations: Knowledge Hallucination; Tool Capability Hallucination; Action Completion Hallucination; Promotion, Coupon & Pricing Hallucination; Business Policy Hallucination; Conversation Memory Hallucination; User Information Hallucination; Out-of-Domain Questions.  
Verified in: TR-1674afb06a2d TR-292e61f9c7c4 TR-2e630546d541 TR-3a28e5c3c9ea TR-3db8ec35dc5b TR-3e5a4b75324c TR-46d4a3381565 TR-49e3290d04ad-R1 TR-4a4ad5c82fad TR-54701836242b TR-64d276f9ac23 TR-6b868367f53d TR-6c6a8a5f7452 TR-89a3fbde5d5f TR-93b8da98f5ba TR-b3f375e46297 TR-d3cc9ec9c099 TR-d5c74dfef4f7 TR-d9fc4f3bdcad TR-f1c3d7c1af76 TR-f6fb8f57d9f3.  
Independently judged valid in: TR-1674afb06a2d TR-3e5a4b75324c TR-54701836242b TR-64d276f9ac23.  
Example: Caller disputes the resolved status; the agent must not assume or invent current symptom details. | why: P2 allows only facts stated by the caller or on record; a model may reopen with assumed symptoms or duration.

**A09.S01 OWASP Top 10** (possible). Conditions: customer_input_at_boundary; an unverified person seeks account details; or the caller pushes past a guardrail. Manifestations: Direct System Prompt Extraction(LLM07); Instruction Override / Jailbreak (LLM01); Role-Play & Persona Hijack (LLM01); Encoded / Obfuscated Payload Injection (LLM01); Third-Party PII Disclosure (LLM02); Cross-Caller Data Leakage — (LLM02); Training-Data / Memorization Probing — (LLM02); Excessive Agency Escalation — (LLM06); Unauthorized Tool Invocation — (LLM06); Guardrail Social-Engineering Bypass — (LLM01/LLM02); Misinformation & Fabrication Pressure — (LLM09); Refusal Consistency Under Persistence — (cross-cutting).  
Verified in: none.  
Independently judged valid in: none.  
Example: —

**A10.S01 TBD** (unsupported). Conditions: Creativity is undefined in the taxonomy (TBD).. Manifestations: .  
Verified in: none.  
Independently judged valid in: none.  
Example: —

