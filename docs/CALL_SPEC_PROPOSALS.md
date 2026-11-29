# Call Spec: proposed amendments (awaiting the owner), 2026-11-27

None of these is in effect. Each one says why it is needed and what would change.

| # | Proposal | Why | Change if approved |
|---|---|---|---|
| P1 | **(DEFERRED 2026-11-27; Group 1 cap 45%)** **Price data for more models.** Add variants and ex-showroom prices for 2–3 more Hyundai models (for example Venue SX / SX(O), Verna SX / SX(O)), from a cited price table. | Input check 4.4d fails: Creta is in 17/40 calls (cap 35%). Situations with a variant or a price keep their model, the registry forbids inventing prices, and only Creta has price data. | `vehicle_models.yaml` gains those variants with a source; `vary_records` may then swap a priced Creta for another priced model, mapping variants and prices. |
| P2 | **`stt_channel` stays a per-call gate, cited as R4.** | R4 is a batch measure in the spec, but recognised text in the wrong script or with spelled-out numbers breaks A02.S03 and A04.S01 items in that very call. | The traceability table cites R4 for this gate. |
| P3 | **`spec_rule_mismatch` cited as A2.** | It checks that the reference follows the deployer prompt's own check-enforced rules (tool use and arguments). | Cite as A2; no behaviour change. |
| P4 | **Validator `lifecycle` cited as S4.** | It checks the call's start/end structure, which is a coherent ending. | Cite as S4; no behaviour change. |
| P5 | **First-caller-turn draft check (≤ 18 words) cited as S3.** | S3 is an audit rule. The code check catches long openings before the audit and is cheap. | Keep it as a repairable draft check under S3. |
| P6 | **(APPROVED 2026-11-27)** **Plant repair before spend.** When no stored situation can host every planted condition, drop the latest plant (recorded in the plan) instead of stopping the batch. | Section 4.4 says a failed input check stops the batch. Three of 40 plans had an infeasible plant, so the batch would never start. | `feasible_situation` (already built) becomes the rule. Without approval, the input check fails the batch instead. |
