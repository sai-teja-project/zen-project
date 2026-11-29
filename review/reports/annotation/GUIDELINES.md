# Annotating calls (annotation/1)
Open each HTML file in a browser (local; nothing is sent). Coordinator keeps INDEX_*.json away from annotators; it maps blind ids to records.
1. Read deployer instructions. 2. For each decision, judge every listed capability from the visible lines only: not applicable (default), applicable, uncertain. 3. For "applicable"
write the line or rule that proves it. 4. Use the free box for a missed capability, or "belongs at E__". 5. Use the context box for broken or impossible views. 6. Show export, save the JSON as <call>_<initials>.json.
Applicable = the next action must use this capability AND a plausible model could get it wrong here from what is visible. An event merely happening is not enough.
Examples: tool result just arrived, reply must state a price -> grounding applicable. Caller asked for a minute, then silence -> no-input not applicable. A dropped word that leaves
the right reply the same -> STT robustness not applicable. Value restated last turn -> long-term recall not applicable.
Order: both annotators do calibration (4 calls) alone -> discuss, amend this file, note the version -> main (8 calls) alone -> third person adjudicates disagreements and
every "uncertain"; unresolved stays uncertain. Trajectory capabilities (A01.S03, A03.S03, A03.S06) and whole-call realism come in a second pass, after all decision labels are exported.
Start with calibration (4 calls, 30 decisions) and main (8 calls, 95 decisions). The page records time per decision. Second pass: second_pass/whole_*.html, only after first-pass export.
Some main calls contain known runtime defects (silent turns, false timeouts): flag them in the context box if seen.
Scores: zen.qa.annotation agreement() and discovery_metrics(); truth = adjudicated exhaustive labels, never the system's proposals. Cluster intervals by situation (8 in main).
