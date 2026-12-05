# screen-hydrogen-high result (2026-12-05) - counts only
Defect found first: the shadow auditor never ran during the screen (the hook was in the wrong function of v2_run.py); it was run post-hoc on the 30 stored calls (same code, same inputs, record-only). Fixed + integration test + preflight check (a profile that asks for the shadow auditor must run it in the mock call).
| | Neon HIGH | Hydrogen HIGH |
|---|---|---|
| calls / gate-failed | 15 / 2 | 15 / 4 |
| cost per call (true prices) | $0.266 (₹25.5) | $0.183 (₹17.6) |
| kept, gates only; INR per kept | 13; ₹29.5 | 11; ₹24.0 |
| kept, gates + shadow (post-hoc); INR per kept incl. shadow | 11; ₹35.5 | 8; ₹34.0 |
| DeepSeek shadow flags | 3 | 6 |
| GLM raw wrong among kept (gates-only) | 4/13 | 3/11 |
| fact-checked escapes of kept (gates-only) | 4/13 = 30.8% (90% UB 52%) | 2/11 = 18.2% (90% UB 42%) |
| our fails GLM calls usable / fact-checked not an error | 2 / 2 | 3 / 1 |
Pre-registered rule (gates+shadow): INR/kept 34.0 vs 35.5 = 0.96x (need <= 0.80x), kept 8 vs 11 = -3 (need >= -2): NOT met -> keep Neon HIGH. Gates-only would be 0.81x and -2 (cost just misses). World/void: 0/0 both.
Cache-read share (live ledger): caller 79.6% (+5.2% written), agent 47.3%, adjudicator 37.4%, audit 0% (audit stays on the uncached route, so no cross-call hit can be measured). Identity mismatches 0.
Privacy note: 4 of 30 calls contain one production-derived string (7-9 words) in model-written text; the privacy guard refuses injected (system) text, so the first fact-check attempt was refused (escape check initially reported 0 only because it never ran). Those calls' transcripts go in the user message (guard/2: logged, not blocked). The raw-REST judge routes (GLM, DeepSeek shadow) have no privacy guard.
Spend: screen $6.73 + shadow (post-hoc, assumed) $0.16 + fact-check $0.89 + GLM verdicts (assumed, first run) <= ~$1.0.


## Owner decision 2026-12-05
Screen accepted; **Neon HIGH stays** as the agent (pre-registered rule not met under gates+shadow). Privacy incident 4 handled separately: docs/privacy/INCIDENT_4_2026-12-05.md. The 4 flagged calls are quarantined in the private folder; any re-run of `screen_escape_check.py report` omits them (ESCAPE_CHECK.json holds the numbers computed before quarantine).
