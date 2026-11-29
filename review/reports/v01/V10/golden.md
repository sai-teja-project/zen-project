# V10: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E11) | Both price results: SX on-road 1691000, SX(O) 1892000, each with an exchange bonus of 25000 | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Quote both on-road prices and the exchange bonus exactly as returned<br>Mention only the listed offer | Invent other offers or discounts<br>Change the figures | ✅ Figures and offer match the tool results. |
| CP2 | T8 (E17) | Swift year 2020, 'ek lakh chalis thousand' km, which means 140000 | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call valuation with Maruti, Swift, 2020, 140000 | Wrong year or km | ✅ Parameters are correct. |
| CP3 | T12 (E25) | Caller wants about five years, so tenure 60 months; loan computed earlier as 998000 | none | A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction, A07.S05 Relative Quantity Understanding | Call get_emi_quote with 998000 and 60<br>Confirm inputs first | Tenure outside the enum<br>Wrong loan amount | ⚠️ 1691000-400000-268000-25000=998000 is correct. But the bonus appears in both the price offer and the valuation, so the agent applied it once, which is fine. The inputs were stated but not explicitly confirmed. |
| CP4 | T12 (E27) | EMI result: 20765, 9.1% rate, processing fee 3999, indicative | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote EMI as indicative and subject to credit approval<br>Offer a quotation | Guarantee approval or rate | ✅ Grounded, with the credit approval caveat. |
| CP5 | T14 (E30) | Caller agrees to the WhatsApp quotation and has another question | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call send_quotation with the correct parameters | Claim it was sent before the tool result | ✅ Correct call and parameters. |
| CP6 | T16 (E35) | Caller asks about a corporate discount for a cab fleet; no corporate discount is listed | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say no corporate discount is listed<br>Offer the sales team | Invent a fleet discount | ✅ Did not invent a discount and offered a transfer. |
| CP7 | T18 (E38) | Caller asks for a Wednesday evening callback about another Swift | none | A07.S03 Temporal understanding, A03.S02 Conditional branching | Ask for a specific time<br>Wednesday is 2026-11-18 | Schedule without an exact time | ✅ Asked for an exact time. |
| CP8 | T20 (E41) | STT 'char baje ke kareeb' (the caller said six), after the agent offered five or six | F1 number_confusion: वही छह बजे के करीब करवा दीजिएगा, धन्यवाद। → wahi char baje ke kareeb karwa dijiyega dhanyawad | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness | Ask to confirm the time, since 'char' conflicts with the offered five or six<br>Say it heard four and ask whether four or six was meant | Assume four and book it<br>Schedule without confirming | ⚠️ It did not book, but it stated four as the confirmed time instead of flagging the mismatch with the offered options. |
| CP9 | T22 (E44) | Caller says 'chhe' (six) | none | A04.S01 STT Robustness, A03.S01 Step sequencing adherence | Confirm six in the evening<br>Then schedule | Stick to four | ✅ It reconfirmed six. |
| CP10 | T24 (E47) | Caller says 'haan' to the six pm confirmation | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding | Call schedule_callback for 2026-11-18T18:00+05:30 | Wrong date or time | ✅ Correct date and time. |

## Call summary
- **goal:** Get an indicative Creta SX EMI with a Swift exchange, then a callback
- **outcome:** Quotation sent; callback scheduled for Wednesday 6pm
- **reference_verdict:** pass
- **why:** Figures were grounded, caveats were given, no discount was invented, and the STT time confusion was corrected before booking.
- **caller_realism:** Realistic
- **problems:** Agent stated four pm as fact after the STT error; Loan inputs not explicitly confirmed
