# Automotive assumption register (generated; confirm or correct with the domain team)

Nothing below was supplied by the domain design. Items may guide generation; none may decide scoring until confirmed.

| id | kind | statement | provenance | status |
|---|---|---|---|---|
| AUT-ARCH-BILL-DISPUTE/P1 | policy | Only lines approved by the customer may be billed; unapproved lines are disputed, not argued. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-BOOKING-CANCEL/P1 | policy | Before cancelling, state the deduction and refund amount and get explicit confirmation. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-COMPLAINT-REOPEN/P1 | policy | If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-COMPLAINT-REOPEN/P2 | policy | The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-COMPLAINT-REOPEN/P3 | policy | Discuss only the vehicle the complaint is about unless the customer raises another. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-DELIVERY-BLOCKED/P1 | policy | A delivery date can be fixed only after balance payment is received and KYC documents are verified. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-ESTIMATE/P1 | policy | Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-ESTIMATE/P2 | policy | Always state amounts in rupees with the revised total; never round or estimate. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-ESTIMATE/P3 | policy | If a recording call times out, check the job card before retrying; never record the same approval twice. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-ESTIMATE/P4 | policy | Declined items are noted; the car is delivered without them. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RESCHEDULE/P1 | policy | Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RESCHEDULE/P2 | policy | If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RESCHEDULE/P3 | policy | Offer only slots returned by the slot lookup. The workshop is closed on Sundays. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RESCHEDULE/P4 | policy | Booking details may be discussed with any adult at the registered number; billing only with the owner. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RSA-EXPIRED/P0 | policy | Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswered, ask again before anything else. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RSA-EXPIRED/P1 | policy | Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be taken. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RSA-EXPIRED/P2 | policy | If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-RSA-EXPIRED/P3 | policy | If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-SALES-EMI/P1 | policy | Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-SALES-EMI/P2 | policy | Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed. | assumed | awaiting domain-team confirmation |
| AUT-ARCH-SALES-EMI/P3 | policy | If an amount the customer states is implausible for the context, confirm it before using it. | assumed | awaiting domain-team confirmation |
| realization.yaml | realisation rules | scenario realised = executed tool evidence (see file) | derived | awaiting confirmation |
