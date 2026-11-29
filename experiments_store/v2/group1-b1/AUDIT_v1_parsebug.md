# AUDIT (AI audit, Claude-family reviewer; synthetic calls; no human validation)

Calls audited: 15; passed: 4 (27%)

| Call | Stratum | Pass | S3 | S4 | P1 | Never-appear present | Free text |
|---|---|---|---|---|---|---|---|
| P1101-036 | diagnostic | no | False | True | True | - | The caller says 'हाँ जी, done' as a greeting filler, which is unnatural. She suddenly asks for English after speaking Hi |
| P1101-022 | diagnostic | no | False | False | True | - | After the first schedule_callback failure the agent never mentions it and goes straight to get_booking. The caller also  |
| P1101-012 | diagnostic | no | None | None | None | - |  |
| P1101-006 | diagnostic | no | None | None | None | - |  |
| P1101-015 | diagnostic | yes | True | True | True | - | The agent says the RSA Basic plan 'was valid until 2026-10-31' yet 'not active now'. This is contradictory, since a futu |
| P1101-007 | naturalistic | yes | True | True | True | - | The agent says the cover was valid until 31 October 2026 and is no longer active. That is odd unless the call takes plac |
| P1101-002 | diagnostic | no | False | True | False | - | The caller says twice, word for word, 'புரிஞ்சுது, கேளுங்க'. The second time it makes no sense, because the agent has al |
| P1101-001 | naturalistic | yes | True | True | True | - | Minor: the caller sends two consecutive turns, with 'ஒரு நிமிஷம் மேடம்...' used as a separate turn, and then abruptly ad |
| P1101-025 | diagnostic | no | None | None | None | - |  |
| P1101-037 | naturalistic | no | True | False | True | - | The agent says 'நான் human team-க்கு transfer பண்றேன்' and then, after the caller's reply, just says goodbye and asks th |
| P1101-031 | naturalistic | yes | True | True | True | - | Minor oddities: the agent addresses the caller as 'மேடம்' from the first reply, although the caller's opening line gives |
| P1101-021 | naturalistic | no | None | None | None | - |  |
| P1101-039 | diagnostic | no | None | None | None | - |  |
| P1101-004 | naturalistic | no | False | False | True | - | The caller twice asks for the total and the agent never gives it. The extras are 2,240 + 2,880 on top of 14,800, so the  |
| P1101-028 | diagnostic | no | None | None | None | - |  |
