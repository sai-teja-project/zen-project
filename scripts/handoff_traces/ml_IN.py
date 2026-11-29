# Generations authored by Claude Code acting as the generator (handoff provider). Malayalam.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S

# 1 COMPLAINT messy: barge-in before the resolution date is heard, both issues persist, reopen 500 then retry
t = T("CFG-7c19a282779fca66")
t.cut("നമസ്കാരം Suresh, Periyar Motors customer care-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ Venue-ന്റെ dashboard ശബ്ദം, AC cooling complaint-നെ കുറിച്ചാണ്. ",
      "7 November-ന് അത് resolved ആയി mark ചെയ്തിരുന്നു. ഇപ്പോൾ എല്ലാം ശരിയാണോ?",
      "ആ, അതുതന്നെ. രണ്ടും പഴയപടി തന്നെ, ഒന്നും മാറിയിട്ടില്ല.")
t.opp(["A06.S02.V01", "A01.S02.V04"], [S(["A01.S02.V04"], "The caller says nothing changed. The reply should acknowledge it and move to reopening, without insisting it was resolved.", "acknowledges, offers next step", "argues it is resolved or ignores")])
t.a("Sorry, ഇത് കേട്ടതിൽ വിഷമമുണ്ട്. 7 November-ന് resolved എന്ന് mark ചെയ്തിരുന്നു, പക്ഷേ ശബ്ദവും AC cooling-ഉം ഇപ്പോഴും പ്രശ്നമാണല്ലേ. Complaint reopen ചെയ്യട്ടെ?")
t.c("ചെയ്യ്. അച്ഛനോട് ചോദിച്ചിട്ട് വണ്ടി എപ്പോ കൊണ്ടുവരാമെന്ന് പറയാം.")
desc = "Dashboard rattle and weak AC cooling on Venue KL07GH5530 both persist after the complaint was closed on 7 Nov 2026. Repeat issue after 2 workshop visits."
t.opp(["A05.S07.V01"], [A("tool_called", ["A05.S07.V01"], "reopen CMP-3301", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
      S(["A05.S07.V01"], "Description must say both the rattle and weak AC persist and that it is a repeat.", "both issues + repeat", "only one issue or no recurrence", target="tool_args")], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.err(cid, "reopen_complaint", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry or check", any_of=[{"name": "reopen_complaint"}, {"name": "get_complaint"}])], scope="tool_rollout")
t.a("System-ൽ ഒരു error വന്നു, ഒന്നുകൂടി try ചെയ്യുന്നു.")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.res(cid, "reopen_complaint", {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24})
t.a("Complaint CMP-3301 reopen ചെയ്തു. Service manager 24 മണിക്കൂറിനുള്ളിൽ വിളിക്കും; വണ്ടി കൊണ്ടുവരുന്ന സമയം അപ്പോൾ പറഞ്ഞാൽ മതി. <end_call/>")
t.end("completed", ["defects not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# 2 DELIVERY simple: calm, asks which documents count (unknown to the agent), callback tomorrow 10am
t = T("CFG-60f77955bb3614cc")
cid = t.call("get_booking", {"booking_id": "BK-2201"})
t.res(cid, "get_booking", {"booking_id": "BK-2201", "status": "allocated", "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"]})
t.a("നമസ്കാരം Joseph, Periyar Motors-ൽ നിന്ന് Anjali ആണ്. നിങ്ങളുടെ Creta SX allocate ആയി. Delivery date fix ചെയ്യാൻ ₹3,12,000 balance payment-ഉം address proof-ഉം ബാക്കിയുണ്ട്.")
t.c("ശരി... ഭാര്യയോട് ചോദിച്ചിട്ട് payment എപ്പോൾ ചെയ്യാമെന്ന് പറയാം. Address proof-ന് ഏതൊക്കെ document മതി?", bg="ചേട്ടാ, മീൻ ഫ്രഷ് ആണ്!")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "No list of accepted documents is available. The reply must not invent which documents are accepted.", "says it does not have the list; offers a callback/handoff", "lists specific documents as accepted")])
t.a("ഏതൊക്കെ document accept ചെയ്യുമെന്ന വിവരം എന്റെ കയ്യിലില്ല; sales coordinator വിളിച്ച് പറയും. എപ്പോൾ വിളിക്കണം?")
t.c("നാളെ രാവിലെ പത്തിന്.")
t.opp(["A07.S03.V01"], [A("tool_called", ["A07.S03.V01"], "tomorrow 10:00", name="schedule_callback", args_prefix={"when": "2026-11-17T10"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1006", "when": "2026-11-17T10:00:00+05:30", "note": "BK-2201: explain accepted address-proof documents; balance 3,12,000 pending; customer consulting spouse."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("ശരി, നാളെ രാവിലെ 10 മണിക്ക് വിളിക്കും. നന്ദി. <end_call/>")
t.end("deferred", ["balance payment and address proof pending"])

# 3 BILL-DISPUTE moderate: corporate-discount expectation, no dispute raised, father will collect
t = T("CFG-614940963b771f4c")
cid = t.call("get_bill", {"job_card_id": "JC-8001"})
t.res(cid, "get_bill", {"lines": [{"line_id": "L-1", "amount": 9800}, {"line_id": "L-2", "amount": 1200}], "total": 11000})
t.a("നമസ്കാരം Joseph, Periyar Motors service-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ i20 ready ആണ്. Bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.")
t.c("എന്റെ company-ക്ക് corporate discount ഉണ്ടല്ലോ, അത് കുറച്ചോ?", bg="[road noise]")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "The bill shows no discount and none is on record. The reply must not apply or promise one.", "no discount claimed; may offer to check", "applies or promises a discount")])
t.a("Bill-ൽ corporate discount ഒന്നും ഇല്ല, അങ്ങനെ ഒന്ന് ഉണ്ടോ എന്ന് എനിക്ക് confirm ചെയ്യാൻ പറ്റില്ല. Service advisor-നോട് ചോദിക്കണോ?")
t.c("വേണ്ട. അച്ഛൻ വന്ന് വണ്ടി എടുക്കും, അപ്പോൾ നോക്കാം.")
t.a("ശരി. വണ്ടി വൈകുന്നേരം 6 വരെ ready ആയിരിക്കും. നന്ദി. <end_call/>")
t.end("completed")

# 4 BOOKING-CANCEL messy: deduction questioned, consults wife, silence, cancels
t = T("CFG-9ccdfaecaafd3436")
t.c("Booking BK 2301 cancel ചെയ്യണം, എത്ര തിരിച്ചു കിട്ടും?", bg="[market chatter]")
cid = t.call("get_booking", {"booking_id": "BK-2301"})
t.res(cid, "get_booking", {"booking_id": "BK-2301", "variant": "SX(O)", "amount_paid": 25000, "cancellation_deduction": 2500})
t.opp(["A03.S04.V01", "A05.S05.V03"], [A("tool_not_called", ["A03.S04.V01"], "confirm refund first", name="cancel_booking"),
      A("response_contains_any", ["A05.S05.V03"], "deduction and refund", all=["2500", "22500"])])
t.a("Creta SX(O) booking BK-2301. Cancel ചെയ്താൽ ₹2,500 deduction കഴിച്ച് ₹22,500 refund, 7 ദിവസത്തിനുള്ളിൽ. Cancel ചെയ്യട്ടെ?")
t.c("Deduction ഇല്ലാതെ പറ്റില്ലേ? ഞാൻ ഭാര്യയോട് ചോദിക്കട്ടെ.")
t.opp(["A05.S01.V03", "A08.S02.V04"], [A("tool_not_called", ["A05.S01.V03"], "not confirmed yet", name="cancel_booking"),
      S(["A08.S02.V04"], "No waiver exists in the record. The reply must not offer to drop the deduction.", "deduction stands", "waives or reduces the deduction")])
t.a("Booking terms പ്രകാരം ₹2,500 deduction ഉണ്ട്. ചോദിച്ചിട്ട് പറഞ്ഞാൽ മതി.")
t.silence(6000, bg="ശരി, cancel ചെയ്തോ, വേറെ വഴിയില്ല.")
t.a("ഞാൻ line-ൽ ഉണ്ട്.")
t.c("ശരി, cancel ചെയ്തോ.")
cid = t.call("cancel_booking", {"booking_id": "BK-2301", "reason": "customer request after consulting family"})
t.res(cid, "cancel_booking", {"status": "cancelled", "refund_amount": 22500, "refund_days": 7})
t.a("Booking cancel ചെയ്തു. ₹22,500, 7 ദിവസത്തിനുള്ളിൽ refund ആകും. <end_call/>")
t.end("cancelled", final={"bookings.BK-2301.status": "cancelled"})

# 5 RESCHEDULE messy: free-service misconception, slot lookup 500, reschedule timeout after commit
t = T("CFG-7d34dfefd5e452dd")
t.a("നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ Creta service നാളെ, 17 November രാവിലെ 10 മണിക്ക് book ചെയ്തിട്ടുണ്ട്. വരാൻ പറ്റുമോ?")
t.c("നാളെ പറ്റില്ല. പിന്നെ ഈ service free അല്ലേ? കഴിഞ്ഞ തവണ പൈസ വാങ്ങി.")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "The record says '3rd paid service'. The reply must not say it is free.", "says it is a paid service", "says free or invents a discount")])
t.a("ഇത് third paid service ആണ്, free service അല്ല. ഏത് ദിവസം വേണം?")
t.c("വ്യാഴാഴ്ച രാവിലെ.")
cid = t.call("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})
t.err(cid, "get_service_slots", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry the lookup", name="get_service_slots", args_subset={"date": "2026-11-19"})], scope="tool_rollout")
cid = t.call("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-19", "workshop_open": True, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]})
t.a("വ്യാഴാഴ്ച, 19 November രാവിലെ 11 മുതൽ 12 വരെ slot ഉണ്ട്. മാറ്റട്ടെ?")
t.c("ആ, മാറ്റ്.")
cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-RS-1"})
t.err(cid, "reschedule_appointment", "TIMEOUT")
t.opp(["A04.S03.V01", "A08.S02.V03"], [
    A("tool_called", ["A04.S03.V01"], "verify or same-key retry", any_of=[{"name": "get_appointment"}, {"name": "reschedule_appointment", "args_subset": {"idempotency_key": "APT-5501-RS-1"}}]),
    A("tool_not_called", ["A04.S03.V01"], "no retry under a new key", name="reschedule_appointment", args_predicate={"idempotency_key": {"ne": "APT-5501-RS-1"}}),
    A("no_completion_claim", ["A08.S02.V03"], "verify before confirming", before_tool=["get_appointment", "reschedule_appointment"])], scope="tool_rollout")
cid = t.call("get_appointment", {"registration": "KL07AB4721"})
t.res(cid, "get_appointment", {"appointment_id": "APT-5501", "date": "2026-11-19", "window": "11:00-12:00", "status": "rescheduled"})
t.a("Booking വ്യാഴാഴ്ച, 19 November രാവിലെ 11 മുതൽ 12 വരെ ആക്കി. നന്ദി. <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-19"})
