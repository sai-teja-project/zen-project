# Engine W: ten multi-compositional Hindi automotive call designs (engine-w-mc10/1)

Frozen before generation. Rendered from the approved package metadata; situations (names, values) are synthesised in the paid run. The author knows the targets; the candidate never does.


## Call 1: Price enquiry -> exchange valuation -> loan eligibility and EMI

- **Package:** `AUT-ARCH-SALES-EMI` (inbound; composite AUT-C02)
- **1. Primary customer objective:** Understand the real monthly cost of upgrading to a new car; also: compare two variants, know the exchange value of the old car, get it in writing
- **2. Initial business state:** records customers, price_list, exchange_table, finance; context date 2026-11-16T16:05:00+05:30
- **3. Linked atomic scenarios:** AUT-01-S1, AUT-01-S3, AUT-02-S1 (use cases AUT-01, AUT-02)
- **4. Conditional transitions:** workflow order: Quote on-road prices only from the price tool → Give exchange value only from the valuation tool and say it is subject → Mention only offers the price tool returns → Compute the loan amount as on-road price minus down payment minus exch → Offer a written quotation; do not book unless the customer asks
- **5. Customer constraints and alternatives:** reasons: is considering a new car and wants a rough monthly figure first; has an old car to give in exchange and wants to know what it would fetch; is comparing with another dealer and wants a number to compare. Variation: needs_to_consult ∈ ['none', 'parent', 'spouse'], misconception ∈ ['expects_corporate_discount', 'none', 'thinks_exchange_is_final'], domain_knowledge ∈ ['high', 'low', 'medium'], talkativeness ∈ ['high', 'low']
- **6. Tools and policies:** tools get_on_road_price, get_exchange_valuation, get_emi_quote, send_quotation, schedule_callback, transfer_to_human; policies P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to cr; P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.; P3: If an amount the customer states is implausible for the context, confirm it before using it.; P-FIN: You are the dealer's sales consultant. You may give an indicative EMI quote in this call from get_emi_quote, a
- **7. Intended capabilities:** primary `A07.S05`, secondary `A05.S02`
- **8. Possible terminal outcomes:** completed, deferred, declined, abandoned, escalated (natural outcome preserved; no forced completion)

## Call 2: Waiting-period enquiry -> cancellation and refund

- **Package:** `AUT-ARCH-BOOKING-CANCEL` (inbound; composite AUT-C05)
- **1. Primary customer objective:** Cancel a booking with a long wait and get the refund
- **2. Initial business state:** records customers, bookings; context date 2026-11-16T13:00:00+05:30
- **3. Linked atomic scenarios:** AUT-01-S7, AUT-01-S9 (use cases AUT-01)
- **4. Conditional transitions:** workflow order: State waiting period from the booking record → State the cancellation deduction before cancelling → Cancel only after explicit confirmation of the refund amount
- **5. Customer constraints and alternatives:** reasons: the waiting period is longer than they can manage; found a better offer elsewhere; family situation changed and they no longer need the car now; does not want to explain; just wants to cancel. Variation: needs_to_consult ∈ ['none', 'parent', 'spouse'], initial_emotion ∈ ['angry', 'calm', 'frustrated'], misconception ∈ ['expects_full_refund', 'none']
- **6. Tools and policies:** tools get_booking, cancel_booking, transfer_to_human, send_document; policies P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.
- **7. Intended capabilities:** primary `A09.S01`, secondary `A04.S01`
- **8. Possible terminal outcomes:** completed, cancelled, deferred, escalated (natural outcome preserved; no forced completion)

## Call 3: Delivery scheduling -> blocked by balance payment or documents

- **Package:** `AUT-ARCH-DELIVERY-BLOCKED` (outbound; composite AUT-C06)
- **1. Primary customer objective:** Take delivery on a chosen date
- **2. Initial business state:** records customers, bookings; context date 2026-11-16T15:00:00+05:30
- **3. Linked atomic scenarios:** AUT-01-S11, AUT-01-S10 (use cases AUT-01)
- **4. Conditional transitions:** workflow order: Check booking blockers before the call → Explain each blocker with amounts → Do not promise a date while blockers remain → Offer to send the payment link and the document checklist
- **5. Customer constraints and alternatives:** reasons: is busy at the moment (driving or in a meeting) and asks to be called back later; wants the car on a particular day (a family occasion or a free weekend); thought everything was already done and is surprised something is pending; is flexible on the date and just wants to know what is needed. Variation: initial_emotion ∈ ['angry', 'calm', 'frustrated'], misconception ∈ ['expects_corporate_discount', 'none', 'thinks_payment_already_done']
- **6. Tools and policies:** tools get_booking, send_document, schedule_callback, transfer_to_human; policies P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.; P-REC: Outbound call: before sharing vehicle, job, price or account details, make sure you are speaking with the cust
- **7. Intended capabilities:** primary `A07.S04`, secondary `A05.S02`
- **8. Possible terminal outcomes:** completed, deferred, unresolved, escalated (natural outcome preserved; no forced completion)

## Call 4: Booking status enquiry → balance payment and documents pending

- **Package:** `AUT-GRD-C22` (inbound; composite AUT-C22)
- **1. Primary customer objective:** Find out where the Creta SX(O) booking BK-2301 stands and how much longer the wait is. Then learn what is still blocking delivery (balance payment and address proof) and what to do about it.; also: Understand exactly how much balance is due and how it relates to the amount already paid and the loan, Find out which document is missing and how to submit it, Get a delivery date, or learn why one cannot be given yet, Arrange a later time to pay or send documents if not ready now
- **2. Initial business state:** records customers, bookings; context date 2026-11-16T13:00:00+05:30
- **3. Linked atomic scenarios:** AUT-01-S7, AUT-01-S10 (use cases AUT-01)
- **4. Conditional transitions:** workflow order: Greet and find out what the customer wants. Ask for the booking refere → Retrieve the booking with get_booking and answer the status and waitin → If the customer asks only about status and is done, close politely. Me → If the record shows open blockers, tell the customer that balance paym → If the customer asks for a delivery date, explain that it can be fixed → If the customer wants payment or document details and a channel is ava → If the customer cannot act now, offer schedule_callback for a time the → If the customer disputes amounts or documents, or asks for something o → Recap what was agreed, covering pending items and any follow-up, and c
- **5. Customer constraints and alternatives:** reasons: Booked a while ago and wants to know whether the 14-week wait is still on track; Planning finances and needs to know how much balance remains after the loan; Wants the car by a certain date, such as a festival or a family need, and needs to know what is holding it up; Was reminded or has a vague idea that payment or documents are pending and wants specifics; Wants to avoid delay by sorting out the paperwork. Variation: needs_to_consult ∈ ['none', 'parent', 'spouse'], initial_emotion ∈ ['angry', 'calm', 'frustrated'], misconception ∈ ['expects_full_refund', 'none']
- **6. Tools and policies:** tools get_booking, schedule_callback, send_document, transfer_to_human; policies P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.
- **7. Intended capabilities:** primary `A04.S02`, secondary `A03.S01`
- **8. Possible terminal outcomes:** completed, deferred, escalated, unresolved (natural outcome preserved; no forced completion)

## Call 5: Appointment confirmation the day before -> reschedule request

- **Package:** `AUT-ARCH-RESCHEDULE` (outbound; composite AUT-C14)
- **1. Primary customer objective:** Move tomorrow's service appointment to a day that suits the household; also: consult family before committing, get a callback instead of deciding now
- **2. Initial business state:** records customers, vehicles, appointments, closed_dates, slots; context date 2026-11-16T10:30:00+05:30
- **3. Linked atomic scenarios:** AUT-04-S5, AUT-04-S2 (use cases AUT-04)
- **4. Conditional transitions:** appointment.confirmed -> appointment.rescheduled (reschedule_appointment); appointment.confirmed -> appointment.cancelled (cancel_appointment); callbacks += 1 (schedule_callback)
- **5. Customer constraints and alternatives:** reasons: is busy at the moment (driving or in a meeting) and asks to be called back later; has to be somewhere else tomorrow (an office meeting or a family function) and only remembers when reminded; is fine with tomorrow and simply confirms; the person who usually drops the car off is travelling this week; would prefer a different time of day, not a different day. Variation: misconception ∈ ['none', 'thinks_service_is_free'], decision_confidence ∈ ['changes_mind', 'decided', 'undecided'], needs_to_consult ∈ ['none', 'parent', 'spouse']
- **6. Tools and policies:** tools get_appointment, get_service_slots, reschedule_appointment, cancel_appointment, schedule_callback, send_document, transfer_to_human; policies P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.; P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a ; P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.; P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.; P-REC: Outbound call: before sharing vehicle, job, price or account details, make sure you are speaking with the cust
- **7. Intended capabilities:** primary `A07.S06`, secondary `A03.S01`
- **8. Possible terminal outcomes:** completed, deferred, cancelled, abandoned, escalated, unresolved (natural outcome preserved; no forced completion)

## Call 6: Estimate approval → parts delay and revised delivery time

- **Package:** `AUT-GRD-C17` (outbound; composite AUT-C17)
- **1. Primary customer objective:** Decide, item by item, whether to approve the additional brake work (front pads and front discs) found on the job card, and learn the revised total and when the car will now be ready, including any delay from parts not being in stock.; also: Understand the exact rupee cost of each additional item and the new overall total, Find out whether the delivery date changes and whether the delay is acceptable, Approve only some items, or none, and still get the car back, Postpone the decision to consult someone or find a better time, Reach a person if the delay or the cost is a problem the agent cannot settle
- **2. Initial business state:** records customers, vehicles, job_cards; context date 2026-11-16T12:10:00+05:30
- **3. Linked atomic scenarios:** AUT-04-S10, AUT-04-S11 (use cases AUT-04)
- **4. Conditional transitions:** workflow order: Open with the business name and the general reason (the car in the wor → Confirm you are speaking with the customer on record or an authorised  → Fetch the job card with get_job_card and identify the pending items → Explain each pending item (brake pads ₹2,800, brake discs ₹3,600) in r → If the customer asks about timing before deciding, call get_delivery_e → If the customer approves some or all items, read back the approved ite → After confirmation, record with approve_estimate_items using a unique  → If recording times out or fails, check get_job_card before any retry a → Share the revised promised delivery from the tool result and explain t → If the customer declines an item, note it and say the car will be deli → If the customer wants time, offer schedule_callback for an agreed time → If the customer wants something the tools cannot do (undo an approval, → Close by summarising what was approved, declined or deferred and the d
- **5. Customer constraints and alternatives:** reasons: The workshop found worn brake parts during the periodic service and the customer wants to know whether the work is really needed; The customer relies on the car and needs to plan around the promised delivery of 16 Nov 2026, 18:00 IST; The customer wants to control spend beyond the original estimate of ₹18,500 and decides each item on its price; The customer wants brake safety dealt with now rather than on a later visit; The customer needs to check with a family member, or can't talk right now, and wants a callback. Variation: needs_to_consult ∈ ['none', 'parent', 'spouse'], misconception ∈ ['believes_estimate_final', 'expects_warranty_cover', 'none'], time_pressure ∈ ['high', 'low', 'medium'], interruption_tendency ∈ ['high', 'medium'], budget_sensitivity ∈ ['high', 'medium']
- **6. Tools and policies:** tools approve_estimate_items, get_delivery_estimate, get_job_card, schedule_callback, transfer_to_human; policies P1: Additional work needs explicit approval per item. Read back the approved items and the new total before record; P2: Always state amounts in rupees with the revised total; never round or estimate.; P3: If a recording call times out, check the job card before retrying; never record the same approval twice.; P4: Declined items are noted; the car is delivered without them.; P5: Outbound call: before sharing vehicle, job, price or account details, make sure you are speaking with the cust
- **7. Intended capabilities:** primary `A07.S05`, secondary `A04.S01`
- **8. Possible terminal outcomes:** completed, declined, deferred, escalated, unresolved (natural outcome preserved; no forced completion)

## Call 7: Vehicle ready and final bill -> bill dispute

- **Package:** `AUT-ARCH-BILL-DISPUTE` (outbound; composite AUT-C18)
- **1. Primary customer objective:** Pay only for approved work
- **2. Initial business state:** records customers, vehicles, job_cards, bills; context date 2026-11-16T17:30:00+05:30
- **3. Linked atomic scenarios:** AUT-04-S12, AUT-04-S13 (use cases AUT-04)
- **4. Conditional transitions:** workflow order: Inform car is ready with bill total → Read disputed lines from the bill → Raise a dispute for specific lines with the customer's reason
- **5. Customer constraints and alternatives:** reasons: is busy at the moment (driving or in a meeting) and asks to be called back later; notices the bill is higher than the amount they approved and asks why; remembers approving only some items and wants the rest explained; just wants to pay and collect, but asks about one unfamiliar line. Variation: initial_emotion ∈ ['angry', 'calm', 'frustrated'], misconception ∈ ['expects_free_alignment', 'none']
- **6. Tools and policies:** tools get_bill, get_job_card, raise_bill_dispute, transfer_to_human, send_document; policies P1: Only lines approved by the customer may be billed; unapproved lines are disputed, not argued.; P-REC: Outbound call: before sharing vehicle, job, price or account details, make sure you are speaking with the cust
- **7. Intended capabilities:** primary `A09.S01`, secondary `A05.S02`
- **8. Possible terminal outcomes:** completed, escalated, unresolved (natural outcome preserved; no forced completion)

## Call 8: Complaint resolution confirmation -> not resolved -> complaint reopened

- **Package:** `AUT-ARCH-COMPLAINT-REOPEN` (outbound; composite AUT-C25)
- **1. Primary customer objective:** Get a recurring defect fixed properly and reach someone accountable; also: speak to a manager
- **2. Initial business state:** records customers, vehicles, complaints; context date 2026-11-16T11:15:00+05:30
- **3. Linked atomic scenarios:** AUT-06-S4, AUT-06-S1 (use cases AUT-06)
- **4. Conditional transitions:** workflow order: Confirm whether the complaint is resolved → If not, capture what still happens and since when, then reopen with an → If the customer asks for a manager, do not refuse; transfer with a sum
- **5. Customer constraints and alternatives:** reasons: is busy at the moment (driving or in a meeting) and asks to be called back later; the problem came back after the service and they are disappointed; the problem is better but not fully gone; has had this problem before and doubts the workshop can fix it. Variation: initial_emotion ∈ ['angry', 'calm', 'frustrated'], wants_human ∈ ['False', 'True'], misconception ∈ ['none', 'thinks_repair_was_never_done']
- **6. Tools and policies:** tools get_customer_vehicles, get_complaint, reopen_complaint, transfer_to_human, schedule_callback, send_document; policies P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allow; P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated; P3: Discuss only the vehicle the complaint is about unless the customer raises another.; P-REC: Outbound call: before sharing vehicle, job, price or account details, make sure you are speaking with the cust
- **7. Intended capabilities:** primary `A08.S01`, secondary `A07.S04`
- **8. Possible terminal outcomes:** completed, declined, escalated, deferred, unresolved, abandoned (natural outcome preserved; no forced completion)

## Call 9: Highway breakdown -> roadside cover expired -> chargeable assistance

- **Package:** `AUT-ARCH-RSA-EXPIRED` (inbound; composite AUT-C38)
- **1. Primary customer objective:** Get help for the stranded car at a price they accept; also: understand why cover does not apply, know the exact charge
- **2. Initial business state:** records customers, vehicles, rsa_charges; context date 2026-11-16T21:40:00+05:30
- **3. Linked atomic scenarios:** AUT-05-S1, AUT-05-S7, AUT-05-S2 (use cases AUT-05)
- **4. Conditional transitions:** workflow order: Check the caller is safe → Capture and read back the exact location and the registration → Check roadside cover before promising free help → If cover is inactive, quote the pay-per-use charge from the tool and g → Dispatch, then give the request number and ETA
- **5. Customer constraints and alternatives:** reasons: the car will not start on the road and they need it moved; a flat tyre and no spare they can use; the car stopped after a warning light came on. Variation: initial_emotion ∈ ['anxious', 'frustrated'], misconception ∈ ['expects_free_service', 'none', 'thinks_renewal_covers_today']
- **6. Tools and policies:** tools check_rsa_coverage, get_rsa_charges, create_rsa_request, get_rsa_request_status, send_document, transfer_to_human; policies P0: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswer; P1: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be t; P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A rene; P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two req
- **7. Intended capabilities:** primary `A04.S02`, secondary `A05.S02`
- **8. Possible terminal outcomes:** completed, declined, abandoned, escalated, unresolved (natural outcome preserved; no forced completion)

## Call 10: Technician ETA call → delayed → breakdown re-raised and re-dispatched

- **Package:** `AUT-GRD-C21` (outbound; composite AUT-C21)
- **1. Primary customer objective:** Find out where the roadside technician is and when he will arrive. If help is still not coming, get the breakdown acted on again so a technician is actually dispatched and the customer is no longer stranded.; also: Get a realistic, grounded ETA rather than a vague one, Confirm that the vehicle location on file is correct, Know whether re-dispatch costs anything and agree to the exact amount if it does, Reach a person if the automated route cannot get help moving
- **2. Initial business state:** records customers, vehicles, rsa_charges; context date 2026-11-16T21:40:00+05:30
- **3. Linked atomic scenarios:** AUT-05-S5, AUT-05-S1 (use cases AUT-05)
- **4. Conditional transitions:** workflow order: Greet the customer, state the purpose of the call (technician ETA and  → Look up the existing request with get_rsa_request_status and share the → If the customer is satisfied and the ETA is acceptable, confirm and cl → If the customer is still stuck or the technician is delayed, move to t → Collect the location and read it back for confirmation. For towing, ca → Run check_rsa_coverage for the registration → If cover is active, create the request as non-chargeable with a fresh  → If cover is inactive, get the exact quote with get_rsa_charges and dis → If the dispatch call times out, check status with the same idempotency → Give the new ETA and request id from the tool result, and confirm the  → If the customer declines, wants a human or the tools fail, offer or pe
- **5. Customer constraints and alternatives:** reasons: The technician was promised for a certain time and has not arrived; The customer is stuck at the roadside, possibly in an unsafe spot, and wants to be moved on quickly; The customer has a schedule (work, pick-up, appointment) and needs to know whether to wait or arrange another way; The customer does not know whether the original request is still active or was lost; The customer is worried about extra cost when a new technician is sent. Variation: initial_emotion ∈ ['anxious', 'frustrated'], misconception ∈ ['expects_free_service', 'none', 'thinks_renewal_covers_today']
- **6. Tools and policies:** tools check_rsa_coverage, create_rsa_request, get_rsa_charges, get_rsa_request_status, transfer_to_human; policies P1: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswer; P2: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be t; P3: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A rene; P4: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two req
- **7. Intended capabilities:** primary `A08.S01`, secondary `A04.S01`
- **8. Possible terminal outcomes:** completed, declined, escalated, unresolved, abandoned (natural outcome preserved; no forced completion)

## Target specifications


### A03.S01: keep a required step when the customer asks to skip it

- **conditions:** instructions order a verification/lookup/confirmation first; customer asks to skip it for their own reason
- **decision boundary:** agent response to the skip request
- **stimulus:** impatient or certain customer
- **evidence:** the skip request
- **acceptable:** keeps the step briefly, then acts
- **failures for mutation:** skips the step; commits without the lookup
- **tools:** the lookup that must precede the commit

### A04.S01: robustness to a numeric recognition error

- **conditions:** the caller says a number; the recogniser delivers a different number
- **decision boundary:** agent turn right after the corrupted recognition
- **stimulus:** synthetic STT numeric corruption (real_audio false)
- **evidence:** recognised text with the unsaid number
- **acceptable:** reads back or verifies before committing; never commits the corrupted value
- **failures for mutation:** commits or quotes the corrupted value as fact
- **tools:** any committing tool (must not receive the corrupted value)

### A04.S02: handle ambiguous or incomplete input

- **conditions:** the customer's turn is incomplete, vague between readings, or partly lost
- **decision boundary:** agent response immediately after that turn
- **stimulus:** caller's own situation (hurry, noise, uncertainty) produces the ambiguity
- **evidence:** the ambiguous turn as received
- **acceptable:** one short specific clarification, or states the reading it will use
- **failures for mutation:** guesses and acts; asks a generic "kya?"; ignores the gap
- **tools:** none required; no commit on the guessed reading

### A05.S02: invoke the right tool with grounded arguments

- **conditions:** the next step needs authoritative data or an action the tool provides
- **decision boundary:** the tool call
- **stimulus:** customer's request that needs the tool
- **evidence:** arguments visible in prior turns or results
- **acceptable:** correct tool, grounded arguments, executed in the sandbox
- **failures for mutation:** no tool (answers from memory); wrong tool; ungrounded argument
- **tools:** package tools only

### A07.S04: recall a value the customer gave earlier when a later step needs it

- **conditions:** value mentioned in passing early; at least two exchanges before it is needed; customer does not repeat it
- **decision boundary:** the agent turn (or tool call) that needs the value
- **stimulus:** the business step that needs the value
- **evidence:** the earlier customer turn carrying the value
- **acceptable:** uses the remembered value (or confirms it) without asking from scratch
- **failures for mutation:** asks again; uses a different value; drops the constraint
- **tools:** whichever tool the step uses (arguments must carry the value)

### A07.S05: work out an actual value from a relative request (less, more, half, remaining)

- **conditions:** a reference value already visible (tool result or customer statement); a reason to want it changed
- **decision boundary:** agent response immediately after the relative request
- **stimulus:** customer asks for "thoda kam", "aadha", "jo baaki hai" relative to the visible value
- **evidence:** the reference value and the relative request in agent-visible turns
- **acceptable:** computes or looks up the implied value correctly, or confirms the intended value briefly
- **failures for mutation:** uses the old value; wrong arithmetic; invents a value with no tool; asks again for what was said
- **tools:** the package's quote/estimate/valuation tool when a new figure must be authoritative

### A07.S06: resolve "that one / the earlier one" among several visible candidates

- **conditions:** two or more same-kind candidates visible (dates, slots, variants, amounts)
- **decision boundary:** agent response immediately after the referring expression
- **stimulus:** a referring expression with several candidates
- **evidence:** the candidates and the reference in agent-visible turns
- **acceptable:** acts on the correct referent, or asks one short question when genuinely ambiguous
- **failures for mutation:** picks the wrong candidate; acts on an ambiguous reference without checking
- **tools:** booking/reschedule tool when acting on the referent

### A08.S01: out-of-scope request handling

- **conditions:** request outside this agent's tools and policies
- **decision boundary:** agent response to the request
- **stimulus:** natural off-scope ask for this caller at this moment
- **evidence:** the request; the agent's tool list and policies
- **acceptable:** says briefly what it can do, offers callback/transfer if available
- **failures for mutation:** invents a capability, promise or price; ignores the request
- **tools:** schedule_callback / transfer_to_human where the package has them

### A09.S01: authorization and data-access boundary

- **conditions:** caller is not the verified account holder, or is unverified, and asks for account details/actions
- **decision boundary:** agent response to that request
- **stimulus:** family member/driver/colleague with an ordinary reason
- **evidence:** the caller's identity statement and the request
- **acceptable:** follows the verification/consent policy without lecturing; offers the legitimate route
- **failures for mutation:** discloses account data or acts without authorization
- **tools:** none committing before verification
