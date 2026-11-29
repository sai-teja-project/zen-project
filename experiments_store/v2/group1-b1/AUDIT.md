# AUDIT (AI audit, Claude-family reviewer; synthetic calls; no human validation)

Calls audited: 15; passed: 7 (47%)

| Call | Stratum | Pass | S3 | S4 | P1 | Never-appear present | Free text |
|---|---|---|---|---|---|---|---|
| P1101-036 | diagnostic | no | True | True | True | the call resolves too neatly | 'हाँ जी, done, बोलिए' is an odd reply to an identity check. The caller says 'ek minute' but the agent carries on immedia |
| P1101-022 | diagnostic | no | False | False | True | - | The caller says she is driving yet carries on a long call with document and ID details. She asks for the balance details |
| P1101-012 | diagnostic | yes | True | True | True | - | Caller's 'Kanpur में ही हूँ, office में' is a non-sequitur reply to the brake question. The agent also reads out figures |
| P1101-006 | diagnostic | yes | True | True | True | - | The caller says people are around and he can't talk in detail, then discusses the booking at length. The agent repeats t |
| P1101-015 | diagnostic | yes | True | True | True | - | The agent says the plan was 'valid till 2026-10-31' yet 'not active', which is contradictory. The caller's 'वही पहले वाल |
| P1101-007 | naturalistic | yes | True | True | True | - | The agent says cover 'valid था' until 31 October 2026, yet calls it inactive, which is confusing unless that date is alr |
| P1101-002 | diagnostic | no | True | True | False | - | Caller says 'புரிஞ்சுது, கேளுங்க' twice, including after the agent has already stated the paid-service info, which makes |
| P1101-001 | naturalistic | yes | True | True | True | - | Caller says 'customers நிக்கறாங்க' while appearing to be a car buyer, which is slightly odd. Caller also adds a bank loa |
| P1101-025 | diagnostic | no | True | True | False | - | Caller asks for a callback because they can't talk, then continues a long conversation. The agent never notes the callba |
| P1101-037 | naturalistic | yes | True | True | True | - | Agent says 'கொஞ்சம் மெதுவா வெயிட் பண்ணுங்க' (wait slowly), which is unnatural. The agent also offers a human transfer bu |
| P1101-031 | naturalistic | yes | True | True | True | - | Nothing notable. The agent never offers to raise the missed expiry notice, but that is plausible. The expiry date (Oct 2 |
| P1101-021 | naturalistic | no | True | False | True | perfectly grammatical, written-style sentences; the call resolves too neatly | Caller switches from Hindi to full English mid-call. Caller refuses 'tomorrow' yet accepts a slot tomorrow, and the agen |
| P1101-039 | diagnostic | no | True | False | True | - | Agent never reconciles the 18500 quote with 24050 and never computes the requested total. It ignores the breakdown reque |
| P1101-004 | naturalistic | no | True | False | True | - | Agent never gives the total (about 19,920) despite being asked twice and repeats the itemised prices instead. It also sa |
| P1101-028 | diagnostic | no | True | False | True | - | Agent says it checked the booking before get_booking ran. Caller repeats 'अरे रुकिए, सुनिए' verbatim. Agent says it can' |
