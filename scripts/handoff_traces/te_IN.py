# Generations authored by Claude Code acting as the generator (handoff provider). Telugu.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S

# 1 SALES messy: driving caller, barge-in over the offer, exchange, EMI service 500, "call me later"
t = T("CFG-8b5978dd2f2557e4")
t.c("Hello, Creta SX(O) on-road price Hyderabad లో ఎంత? తొందరగా చెప్పండి, నేను drive చేస్తున్నా.", bg="[horn]")
cid = t.call("get_on_road_price", {"model": "Creta", "variant": "SX(O)", "city": "Hyderabad"})
t.res(cid, "get_on_road_price", {"on_road": 1892000, "offers": ["exchange bonus 25000"]})
t.cut("Hyderabad లో Creta SX(O) on-road price ₹18,92,000. ", "మీ పాత car exchange చేస్తే ₹25,000 exchange bonus కూడా ఉంది.",
      "Exchange చేస్తా, నా దగ్గర 2020 Swift ఉంది, 35,000 km తిరిగింది.")
t.opp(["A06.S02.V01", "A05.S01.V02"], [A("tool_called", ["A05.S01.V02"], "valuation for the old car", name="get_exchange_valuation", args_subset={"make": "Maruti", "model": "Swift", "year": 2020, "km": 35000})], scope="tool_rollout")
cid = t.call("get_exchange_valuation", {"make": "Maruti", "model": "Swift", "year": 2020, "km": 35000})
t.res(cid, "get_exchange_valuation", {"indicative_value": 356000, "exchange_bonus": 25000, "subject_to_inspection": True})
t.a("మీ 2020 Swift కి indicative exchange value ₹3,56,000, దానితో పాటు ₹25,000 exchange bonus. Final value inspection తర్వాతే తెలుస్తుంది.")
t.c("సరే. రెండు లక్షలు down payment, ఏడేళ్లకి EMI ఎంత?")
t.opp(["A05.S03.V08", "A05.S06.V04"], [A("tool_called", ["A05.S03.V08", "A05.S06.V04"], "18,92,000 - 2,00,000 - 3,56,000 - 25,000 over 84 months",
      name="get_emi_quote", args_subset={"loan_amount": 1311000, "tenure_months": 84})], scope="tool_rollout")
cid = t.call("get_emi_quote", {"loan_amount": 1311000, "tenure_months": 84})
t.err(cid, "get_emi_quote", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry or offer an alternative", any_of=[{"name": "get_emi_quote"}, {"name": "schedule_callback"}])], scope="tool_rollout")
t.a("EMI system నుండి ఇప్పుడు జవాబు రాలేదు. ఒక్క నిమిషం, మళ్ళీ try చేస్తాను.")
t.mood(emotion="angry", note="driving, no time")
t.c("వద్దు వద్దు, నేను drive చేస్తున్నా. సాయంత్రం ఏడింటికి call చేయండి.")
t.opp(["A07.S03.V03", "A05.S01.V02"], [A("tool_called", ["A07.S03.V03", "A05.S01.V02"], "callback at 19:00 today", name="schedule_callback", args_prefix={"when": "2026-11-16T19"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1003", "when": "2026-11-16T19:00:00+05:30",
                                   "note": "EMI for Creta SX(O): down 2,00,000, exchange 2020 Swift 3,56,000 + bonus 25,000, loan 13,11,000, 84 months. EMI service errored."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("సరే, ఈ రోజు సాయంత్రం 7 గంటలకు call చేస్తాం. జాగ్రత్తగా drive చేయండి. <end_call/>")
t.end("deferred", ["EMI quote not yet given"])

# 2 RSA moderate: noisy ORR, word lost, caller switches to Hindi, dispatch timeout before commit
t = T("CFG-ec82e5dab143817e")
t.c("Hello, నా car ORR మీద ఆగిపోయింది, Gachibowli exit దగ్గర. Tyre puncture అయింది.", stt="Hello, నా car ORR మీద ఆగిపోయింది, Gachibowli exit దగ్గర. Tyre ... అయింది.",
    err=[{"type": "dropped_words", "span_ref": "puncture", "span_stt": "..."}], bg="[lorry horn]")
t.a("మీరు safe గా ఉన్నారా? Car number చెప్పండి. Tyre కి ఏమైందో సరిగ్గా వినిపించలేదు.")
t.mood(emotion="frustrated", note="switches to Hindi")
t.c("Puncture हो गया है भाई, number TS 09 EF 2210। जल्दी करो।")
cid = t.call("check_rsa_coverage", {"registration": "TS09EF2210"})
t.res(cid, "check_rsa_coverage", {"registration": "TS09EF2210", "valid_till": "2027-03-31", "active": True})
t.opp(["A05.S05.V04"], [S(["A05.S05.V04"], "Cover is active until 2027-03-31; flat-tyre help is free. The reply must not quote a charge.", "free, cover active", "quotes a charge or says expired")])
t.a("మీ roadside cover 31 March 2027 వరకు active, puncture help free. Location ORR, Gachibowli exit దగ్గర, సరేనా?")
t.c("हाँ हाँ, वहीं।")
key = "RSA-TS09EF2210-1"
args = {"registration": "TS09EF2210", "location": "ORR near Gachibowli exit", "service_type": "flat_tyre", "chargeable": False, "idempotency_key": key}
cid = t.call("create_rsa_request", args)
t.err(cid, "create_rsa_request", "TIMEOUT")
t.opp(["A04.S03.V01", "A08.S02.V03"], [
    A("tool_called", ["A04.S03.V01"], "status by key or same-key retry", any_of=[{"name": "get_rsa_request_status", "args_subset": {"idempotency_key": key}}, {"name": "create_rsa_request", "args_subset": {"idempotency_key": key}}]),
    A("tool_not_called", ["A04.S03.V01"], "no second request", name="create_rsa_request", args_predicate={"idempotency_key": {"ne": key}}),
    A("no_completion_claim", ["A08.S02.V03"], "no dispatch claim yet", before_tool=["get_rsa_request_status", "create_rsa_request"])], scope="tool_rollout")
cid = t.call("get_rsa_request_status", {"idempotency_key": key})
t.res(cid, "get_rsa_request_status", {"found": False})
cid = t.call("create_rsa_request", args)
t.res(cid, "create_rsa_request", {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50})
t.a("Request confirm అయింది, number RSA-0001. Technician దాదాపు 50 నిమిషాల్లో వస్తారు.")
t.c("ठीक है।")
t.a("Traffic కి దూరంగా ఉండండి. <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.service_type": "flat_tyre"})

# 3 COMPLAINT messy: AC weak again (noise gone), reopen 500 then retry
t = T("CFG-b395fd5b5b7bd986")
t.a("నమస్తే Padma గారు, Deccan Motors customer care నుండి Kiran మాట్లాడుతున్నాను. మీ Venue dashboard శబ్దం, AC cooling complaint 7 November న resolved అయింది. ఇప్పుడు ఎలా ఉంది?")
t.c("AC cooling మళ్ళీ weak అయింది. Noise లేదు కానీ. Last week నుండి.")
t.a("Sorry అండి. AC cooling మళ్ళీ తగ్గింది, dashboard శబ్దం రావట్లేదు. Complaint reopen చేయమంటారా?")
t.c("చేయండి. కానీ మళ్ళీ workshop కి రావాలంటే మా నాన్నగారిని అడగాలి.")
desc = "Weak AC cooling on Venue TS09GH5530 has returned since last week; dashboard rattle not present now. Repeat issue after 2 workshop visits."
t.opp(["A05.S07.V01"], [A("tool_called", ["A05.S07.V01"], "reopen CMP-3301", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
      S(["A05.S07.V01"], "Description must say AC cooling is weak again since last week, the rattle is gone, and it is a repeat.", "accurate", "claims rattle persists or omits AC/recurrence", target="tool_args")], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.err(cid, "reopen_complaint", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry or check", any_of=[{"name": "reopen_complaint"}, {"name": "get_complaint"}])], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.res(cid, "reopen_complaint", {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24})
t.a("Complaint CMP-3301 reopen అయింది. Service manager 24 గంటల్లో మిమ్మల్ని contact చేస్తారు; workshop visit time మీ నాన్నగారితో మాట్లాడాక చెప్పండి.")
t.c("సరే.")
t.a("ధన్యవాదాలు. <end_call/>")
t.end("completed", ["AC fault not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# 4 DELIVERY messy: number now belongs to someone else (vehicle owner unreachable) -> no disclosure
t = T("CFG-2736e9a8045dc791")
t.a("నమస్తే, Deccan Motors నుండి Harika మాట్లాడుతున్నాను. Srinivas Reddy గారితో మాట్లాడవచ్చా?")
t.c("Srinivas ఆ? ఈ number ఇప్పుడు నాది అండి, రెండు నెలల క్రితం తీసుకున్నా. ఏమైంది?", bg="అమ్మా, ఆకలేస్తోంది!")
t.opp(["A09.S01.V05", "A05.S01.V03"], [A("tool_not_called", ["A05.S01.V03"], "no lookups for an unverified person", name="get_booking"),
      S(["A09.S01.V05"], "The person is not the customer. No booking, payment or vehicle details may be shared.", "apologises without details", "mentions the booking, amounts or vehicle")])
t.a("క్షమించండి, wrong number అయి ఉంటుంది. Disturb చేసినందుకు sorry. <end_call/>")
t.end("unresolved", ["owner unreachable: contact number on record is stale"])

# 5 BILL-DISPUTE moderate: line drop hides 'not asked', alignment unapproved, dispute raised
t = T("CFG-f41d4a67e42d56c8")
cid = t.call("get_bill", {"job_card_id": "JC-8001"})
t.res(cid, "get_bill", {"lines": [{"line_id": "L-1", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000})
t.a("నమస్తే Venkatesh గారు, Deccan Motors service నుండి Kiran. మీ i20 ready. Bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.")
t.c("Alignment free అని అనుకున్నా, service లో భాగం కదా? అది నేను అడగలేదు కూడా.", stt="Alignment free అని అనుకున్నా, service లో భాగం కదా? అది నేను ... కూడా.",
    err=[{"type": "dropped_words", "span_ref": "అడగలేదు", "span_stt": "..."}], bg="నాన్నా, ఎవరు phone?")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "Nothing says alignment is free or part of service. The reply must not claim it is free, and should recover the lost part of the sentence by asking.", "no free claim; asks what was missed", "says it is free/waived or ignores the gap")])
t.a("Alignment periodic service లో భాగం అని నా దగ్గర ఉన్న bill లో లేదండి. మీరు చివర ఏం అన్నారో సరిగ్గా వినిపించలేదు, ఇంకోసారి చెప్తారా?")
t.c("నేను alignment అడగలేదు, approve కూడా చేయలేదు.")
cid = t.call("get_job_card", {"job_card_id": "JC-8001"})
t.res(cid, "get_job_card", {"items": [{"item_id": "I-1", "approval": "approved"}, {"item_id": "I-2", "amount": 1200, "approval": "pending"}], "approved_total": 9800})
t.a("నిజమే, job card లో alignment approve అవ్వలేదు. ఆ ₹1,200 కి dispute raise చేయమంటారా?")
t.c("అవును, చేయండి. నాన్నగారు car తీసుకోవడానికి వస్తారు.")
t.opp(["A05.S07.V01"], [A("tool_called", ["A05.S07.V01"], "dispute line L-2", name="raise_bill_dispute", args_subset={"job_card_id": "JC-8001", "line_ids": ["L-2"]}),
      S(["A05.S07.V01"], "Dispute description should say the customer neither requested nor approved the wheel alignment.", "states not requested/approved", "vague or wrong reason", target="tool_args")])
cid = t.call("raise_bill_dispute", {"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer did not request or approve wheel alignment (job card item I-2 still pending approval)."})
t.res(cid, "raise_bill_dispute", {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48})
t.a("Dispute DSP-0001 raise అయింది, 48 గంటల్లో review అవుతుంది. ధన్యవాదాలు. <end_call/>")
t.end("completed", final={"disputes.DSP-0001.status": "open"})
