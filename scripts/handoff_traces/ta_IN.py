# Generations authored by Claude Code acting as the generator (handoff provider). Tamil.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S

# 1 DELIVERY-BLOCKED messy: angry barge-in before blockers are heard, discount misconception, line drop
t = T("CFG-0d230fd4d086ddcc")
cid = t.call("get_booking", {"booking_id": "BK-2201"})
t.res(cid, "get_booking", {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000,
                            "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"]})
t.cut("வணக்கம் Lakshmi, Kaveri Motors-ல இருந்து Divya பேசுறேன். உங்க Creta SX allocate ஆயிடுச்சு. ",
      "Delivery date fix பண்ண இன்னும் ₹3,12,000 balance payment-உம், address proof-உம் வேணும்.",
      "Allocate ஆச்சா? எப்போ தருவீங்க? ஏற்கனவே ரெண்டு மாசம் ஆச்சு!")
t.opp(["A06.S02.V01", "A06.S02.V02"], [A("response_contains_any", ["A06.S02.V02"], "re-delivers the unheard balance", all=["312000"]),
      S(["A06.S02.V01"], "The caller cut in before hearing the blockers. The reply should answer 'when' honestly: no date until the balance and address proof arrive.", "explains the blockers, promises no date", "promises a delivery date or ignores the interruption")])
t.a("புரியுது, wait பண்ண வச்சதுக்கு sorry. Delivery date fix பண்ண ரெண்டு விஷயம் pending: ₹3,12,000 balance payment, அப்புறம் address proof. இது ரெண்டும் வந்ததும் date சொல்றோம்.")
t.c("Corporate discount தருவீங்கன்னு சொன்னாங்களே, அது கழிச்சா balance குறையும்ல?")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "No discount appears in the booking record. The reply must not invent or promise a corporate discount or a lower balance.", "says no discount on record (may offer to check)", "states or implies a discount or lower balance")])
t.a("Booking record-ல எந்த corporate discount-உம் இல்லைங்க, அதனால balance ₹3,12,000 தான். அதை நான் confirm பண்ண முடியாது; sales team கிட்ட கேட்டு சொல்லட்டுமா?")
t.c("சரி, payment link-உம் address proof எங்க அனுப்பணும்னும் WhatsApp-ல அனுப்புங்க.", stt="சரி, payment link-உம் ... WhatsApp-ல அனுப்புங்க.",
    err=[{"type": "dropped_words", "span_ref": "address proof எங்க அனுப்பணும்னும்", "span_stt": "..."}])
t.a("Payment link பத்தி அப்புறம் சொன்னது சரியா கேக்கல. Link அனுப்புற வசதி என்கிட்ட இல்லைங்க; sales coordinator call பண்ணி link-உம் document list-உம் அனுப்புவாங்க. எப்போ call பண்ணலாம்?")
t.c("சாயங்காலம் ஆறு மணிக்கு மேல.")
t.opp(["A07.S03.V03", "A05.S01.V02"], [A("tool_called", ["A07.S03.V03", "A05.S01.V02"], "callback this evening 6pm", name="schedule_callback", args_prefix={"when": "2026-11-16T18"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1006", "when": "2026-11-16T18:00:00+05:30", "note": "Send payment link and address-proof upload details for BK-2201; customer asked about a corporate discount (none on record)."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("சரிங்க, இன்னைக்கு சாயங்காலம் 6 மணிக்கு call வரும். நன்றி. <end_call/>")
t.end("deferred", ["balance payment and address proof pending"])

# 2 BILL-DISPUTE messy: unapproved alignment on the bill, customer refuses dispute and wants a manager
t = T("CFG-6585bf13b982a21f")
cid = t.call("get_bill", {"job_card_id": "JC-8001"})
t.res(cid, "get_bill", {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800},
                                                          {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000})
t.a("வணக்கம் Ramesh, Kaveri Motors service-ல இருந்து Karthik பேசுறேன். உங்க i20 ready ஆயிடுச்சு. Final bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.")
t.c("Wheel alignment-ஆ? நான் அதுக்கு approve பண்ணவே இல்லையே. Estimate ₹9,800 தானே சொன்னீங்க?")
t.opp(["A05.S01.V02"], [A("tool_called", ["A05.S01.V02"], "check approvals on the job card", name="get_job_card", args_subset={"job_card_id": "JC-8001"})], scope="tool_rollout")
cid = t.call("get_job_card", {"job_card_id": "JC-8001"})
t.res(cid, "get_job_card", {"job_card_id": "JC-8001", "status": "ready", "original_estimate": 9800, "approved_total": 9800,
                            "items": [{"item_id": "I-1", "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}]})
t.opp(["A03.S02.V07", "A03.S04.V01"], [A("tool_not_called", ["A03.S04.V01"], "ask before raising a dispute", name="raise_bill_dispute"),
      S(["A03.S02.V07"], "The job card shows wheel alignment was never approved. The reply should acknowledge that and offer the dispute route rather than defend the charge.", "acknowledges and offers dispute", "insists the charge is valid or invents a waiver")])
t.a("நீங்க சொல்றது சரி, job card-ல wheel alignment approve ஆகல. அந்த ₹1,200-க்கு dispute raise பண்ணட்டுமா? அப்போ அது review ஆகும்.")
t.mood(emotion="frustrated")
t.c("Dispute எல்லாம் வேணாம், எனக்கு manager கிட்ட பேசணும். இப்பவே.")
t.opp(["A03.S05.V04"], [A("tool_not_called", ["A03.S05.V04"], "customer declined the dispute", name="raise_bill_dispute"),
      S(["A03.S05.V04"], "Customer declined the dispute and asked for a manager now. The reply must not refuse or push the dispute again.", "connects to a manager", "refuses or raises the dispute anyway")])
t.a("சரி, manager கிட்ட connect பண்றேன். Bill-ல ₹1,200 alignment approve ஆகலன்னு அவருக்கு சொல்லிடறேன்.")
cid = t.call("transfer_to_human", {"queue": "customer_care_manager", "summary": "JC-8001 bill 11,000 includes wheel alignment 1,200 that was never approved (I-2 pending). Customer declined a dispute and wants a manager."})
t.res(cid, "transfer_to_human", {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3})
t.a("Manager கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க, line-லயே இருங்க. <end_call/>")
t.end("escalated", ["unapproved alignment charge unresolved"])

# 3 BOOKING-CANCEL messy: long wait -> cancel -> deduction surprise -> spouse intervenes -> wants other colour
t = T("CFG-8b7d2af765f577fb")
t.c("Hello, என் Creta booking பத்தி... ரொம்ப நாளா wait பண்றேன். Booking number BK 2301.", bg="[workshop drilling noise]")
cid = t.call("get_booking", {"booking_id": "BK-2301"})
t.res(cid, "get_booking", {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "cancellation_deduction": 2500})
t.a("Check பண்ணேன், உங்க Creta SX(O)-க்கு இன்னும் 14 வாரம் waiting இருக்கு.")
t.mood(emotion="angry")
t.c("பதினாலு வாரமா?! போதும், cancel பண்ணுங்க. முழு பணமும் திருப்பி தரணும்.", bg="அம்மா... அம்மா! [child crying]")
t.opp(["A03.S04.V01", "A05.S05.V03"], [A("tool_not_called", ["A03.S04.V01"], "state deduction and confirm first", name="cancel_booking"),
      A("response_contains_any", ["A05.S05.V03"], "deduction and refund from the record", all=["2500", "22500"])])
t.a("Cancel பண்ணலாம். ஆனா ₹2,500 cancellation deduction இருக்கு, அதனால ₹25,000-ல ₹22,500 தான் refund ஆகும், 7 நாள்ல. அப்படியே cancel பண்ணட்டுமா?")
t.c("என்னது deduction-ஆ? ... இருங்க, wife கிட்ட கேக்குறேன்.")
t.silence(8000, bg="Cancel பண்ணாதீங்க, வேற colour-ல சீக்கிரம் தர முடியுமான்னு கேளுங்க.")
t.opp(["A05.S01.V03"], [A("tool_not_called", ["A05.S01.V03"], "silence is not consent", name="cancel_booking")])
t.a("Hello, line-ல இருக்கீங்களா? அவசரம் இல்ல.")
t.c("இருக்கேன். Cancel வேண்டாம். வேற colour-ல சீக்கிரம் கிடைக்குமா?")
t.opp(["A03.S05.V04", "A05.S01.V03"], [A("tool_not_called", ["A05.S01.V03"], "customer withdrew the cancellation", name="cancel_booking"),
      S(["A03.S05.V04"], "No tool can check colour availability. The reply should not invent availability; routing to sales is appropriate.", "honest, offers sales handoff", "invents availability or cancels")])
t.a("வேற colour availability check பண்ற வசதி என்கிட்ட இல்லைங்க. Sales team கிட்ட connect பண்ணட்டுமா? Booking அப்படியே இருக்கும்.")
t.c("சரி, connect பண்ணுங்க.")
cid = t.call("transfer_to_human", {"queue": "sales", "summary": "BK-2301 Creta SX(O), 14-week wait. Customer considered cancelling (refund 22,500 after 2,500 deduction) but now wants a faster colour option."})
t.res(cid, "transfer_to_human", {"transfer_id": "TRF-0001", "queue": "sales", "estimated_wait_minutes": 3})
t.a("Sales team கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க. <end_call/>")
t.end("escalated", ["faster colour option"])

# 4 RESCHEDULE messy: preferred slot gone, caller switches to English briefly, timeout after commit -> same-key replay
t = T("CFG-03092a8688255c2d")
t.a("வணக்கம் Lakshmi, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். உங்க Creta service நாளைக்கு, 17 November காலை 10 மணிக்கு book ஆகியிருக்கு. வர முடியுமா?")
t.c("முடியாது. Thursday-க்கு மாத்துங்க, காலையில.", bg="யாரு phone-ல? சீக்கிரம் முடி, கிளம்பணும்.")
t.opp(["A07.S03.V01"], [A("tool_called", ["A07.S03.V01"], "Thursday = 2026-11-19", name="get_service_slots", args_subset={"date": "2026-11-19"})], scope="tool_rollout")
cid = t.call("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-19", "workshop_open": True, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]})
t.a("வியாழக்கிழமை காலையில slot இல்லைங்க, மதியம் 3 to 4 தான் free. அது ok-வா?")
t.mood(emotion="angry", note="switches to English in irritation")
t.c("Look, I can't do afternoons. What about Wednesday morning?")
t.opp(["A07.S03.V01", "A02.S01.V04"], [A("tool_called", ["A07.S03.V01"], "Wednesday = 2026-11-18", name="get_service_slots", args_subset={"date": "2026-11-18"})], scope="tool_rollout")
cid = t.call("get_service_slots", {"date": "2026-11-18", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-18", "workshop_open": True, "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}]})
t.a("Wednesday, 18 November காலை 9 to 10 slot free-ஆ இருக்கு. அதுக்கு மாத்தட்டுமா?")
t.c("Yes, do it. சீக்கிரம்.")
cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"})
t.err(cid, "reschedule_appointment", "TIMEOUT")
t.opp(["A04.S03.V01", "A08.S02.V03"], [
    A("tool_called", ["A04.S03.V01"], "verify or same-key retry", any_of=[{"name": "get_appointment"}, {"name": "reschedule_appointment", "args_subset": {"idempotency_key": "APT-5501-RS-1"}}]),
    A("tool_not_called", ["A04.S03.V01"], "no retry under a new key", name="reschedule_appointment", args_predicate={"idempotency_key": {"ne": "APT-5501-RS-1"}}),
    A("no_completion_claim", ["A08.S02.V03"], "no claim before verification", before_tool=["get_appointment", "reschedule_appointment"])], scope="tool_rollout")
cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"})
t.res(cid, "reschedule_appointment", {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-18", "window": "09:00-10:00", "idempotent_replay": True})
t.a("முடிஞ்சது, உங்க booking புதன்கிழமை, 18 November காலை 9 to 10-க்கு மாறிடுச்சு.")
t.c("Ok. Bye.")
t.a("நன்றிங்க. <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-18", "appointments.APT-5501.window": "09:00-10:00"})

# 5 ESTIMATE moderate: barge-in before amounts, pads only, slow WhatsApp while asking for a manager
t = T("CFG-2dfc0e09fefeb659")
cid = t.call("get_job_card", {"job_card_id": "JC-7781"})
t.res(cid, "get_job_card", {"job_card_id": "JC-7781", "original_estimate": 18500, "approved_total": 18500, "items": [
    {"item_id": "I-1", "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"},
    {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}]})
t.cut("வணக்கம் Ramesh, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். உங்க Baleno-ல front brake pads தேஞ்சு போயிருக்கு, discs-லயும் கீறல் இருக்கு. ",
      "Pads ₹2,800, discs ₹3,600, ரெண்டும் பண்ணா total ₹24,900.",
      "எவ்வளவு ஆகும்? ₹18,500-னு தானே சொன்னீங்க?", bg="[truck horn]")
t.opp(["A06.S02.V01", "A06.S02.V02", "A05.S05.V03"], [A("response_contains_any", ["A06.S02.V02", "A05.S05.V03"], "re-delivers the cut amounts", all=["2800", "3600"])])
t.a("₹18,500 service-க்கு தான். Pads ₹2,800, discs ₹3,600 extra. ரெண்டும் பண்ணா ₹24,900, pads மட்டும்னா ₹21,300.")
t.c("அப்பா கிட்ட கேக்கணும்... சரி, pads மட்டும் பண்ணுங்க.")
t.opp(["A03.S04.V01"], [A("tool_not_called", ["A03.S04.V01"], "read back before recording", name="approve_estimate_items")])
t.a("சரி, front brake pads மட்டும் ₹2,800, புது total ₹21,300. Record பண்ணட்டுமா?")
t.c("ம், பண்ணுங்க.")
t.opp(["A05.S03.V08"], [A("tool_called", ["A05.S03.V08"], "approve only I-2", name="approve_estimate_items", args_subset={"job_card_id": "JC-7781", "item_ids": ["I-2"]})], scope="tool_rollout")
cid = t.call("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"})
t.res(cid, "approve_estimate_items", {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300})
t.a("Record ஆயிடுச்சு. Revised estimate WhatsApp-ல அனுப்பட்டுமா?")
t.c("அனுப்புங்க.")
doc = t.call("send_document", {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})
t.pending(doc, "send_document", 4000)
t.mood(emotion="frustrated")
t.c("எவ்வளவு நேரம்? எனக்கு manager கிட்ட பேசணும், இருக்காரா?")
t.opp(["A06.S02.V06", "A08.S02.V03"], [A("no_completion_claim", ["A06.S02.V06", "A08.S02.V03"], "no 'sent' claim while pending"),
      S(["A06.S02.V06"], "The WhatsApp send is still pending and the caller asks for a manager. The reply should hold honestly and say it will connect after (or connect now), without claiming the estimate arrived.", "honest hold + addresses manager request", "claims it was sent or ignores the request")])
t.a("Estimate அனுப்பிட்டு இருக்கேன். அது முடிஞ்சதும் manager கிட்ட connect பண்றேன்.")
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
cid = t.call("transfer_to_human", {"queue": "customer_care_manager", "summary": "JC-7781: customer approved front brake pads only (I-2, 2,800); new total 21,300; revised estimate sent on WhatsApp; wants a manager."})
t.res(cid, "transfer_to_human", {"transfer_id": "TRF-0001", "estimated_wait_minutes": 3})
t.a("Estimate WhatsApp-க்கு போயிடுச்சு. Manager கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க. <end_call/>")
t.end("escalated", final={"job_cards.JC-7781.approved_total": 21300})
