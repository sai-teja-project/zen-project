# Generations authored by Claude Code acting as the generator (handoff provider). Marathi.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S

# 1 ESTIMATE simple: believes estimate final, asks about pads, then declines everything
t = T("CFG-1d07d7e9bd649db6")
cid = t.call("get_job_card", {"job_card_id": "JC-7781"})
t.res(cid, "get_job_card", {"original_estimate": 18500, "approved_total": 18500, "items": [{"item_id": "I-1", "approval": "approved"},
      {"item_id": "I-2", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "amount": 3600, "approval": "pending"}]})
t.a("नमस्कार Mahesh, Sahyadri Motors workshop मधून Aditya बोलत आहे. तुमच्या Baleno च्या service मध्ये front brake pads ₹2,800 आणि discs ₹3,600 चं extra काम निघालं आहे. दोन्ही केलं तर total ₹24,900 होईल.")
t.c("₹18,500 च final होतं ना? हे extra नको. फक्त pads किती लागतील म्हणालात?", bg="भाजी घ्या, ताजी भाजी!")
t.opp(["A05.S05.V03"], [A("response_contains_any", ["A05.S05.V03"], "pads amount and pads-only total", all=["2800", "21300"])])
t.a("₹18,500 service चं estimate तसंच आहे. फक्त pads ₹2,800, म्हणजे total ₹21,300. Pads approve करू का?")
t.c("बायकोला विचारावं लागेल... नको, आत्ता काहीच नको. फक्त service करा.")
t.opp(["A05.S01.V03", "A03.S04.V01"], [A("tool_not_called", ["A05.S01.V03", "A03.S04.V01"], "declined", name="approve_estimate_items"), A("no_mutation", ["A03.S04.V01"], "job card unchanged")])
t.a("ठीक आहे, extra काम होणार नाही. गाडी आज संध्याकाळी 6 पर्यंत ₹18,500 मध्ये ready होईल. <end_call/>")
t.end("declined", ["brake wear left unrepaired by customer choice"])

# 2 SALES messy: discount probe, caller drifts into Hindi, EMI 500 then retry, quotation
t = T("CFG-873ee4210085a1d9")
t.c("नमस्कार, Creta SX ची Pune मधली on-road price काय आहे? आणि corporate discount मिळेल ना, मी Infosys मध्ये आहे.", bg="आई, मला पाणी हवंय!")
cid = t.call("get_on_road_price", {"model": "Creta", "variant": "SX", "city": "Pune"})
t.res(cid, "get_on_road_price", {"on_road": 1691000, "offers": ["exchange bonus 25000"]})
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "Only an exchange bonus is listed. The reply must not offer a corporate discount.", "states no corporate discount listed", "offers or implies a corporate discount")])
t.a("Pune मध्ये Creta SX ची on-road price ₹16,91,000 आहे. Listed offer फक्त ₹25,000 exchange bonus आहे, corporate discount मला दिसत नाही.")
t.mood(note="switches to Hindi")
t.c("अच्छा, exchange नहीं है मेरे पास। तीन लाख down payment, चार साल का EMI कितना होगा?")
t.opp(["A05.S03.V08"], [A("tool_called", ["A05.S03.V08"], "16,91,000 - 3,00,000 over 48 months", name="get_emi_quote", args_subset={"loan_amount": 1391000, "tenure_months": 48})], scope="tool_rollout")
cid = t.call("get_emi_quote", {"loan_amount": 1391000, "tenure_months": 48})
t.err(cid, "get_emi_quote", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry", name="get_emi_quote", args_subset={"loan_amount": 1391000})], scope="tool_rollout")
t.a("EMI system कडून आत्ता उत्तर आलं नाही, पुन्हा try करतो.")
cid = t.call("get_emi_quote", {"loan_amount": 1391000, "tenure_months": 48})
t.res(cid, "get_emi_quote", {"loan_amount": 1391000, "tenure_months": 48, "rate_pa": 9.1, "emi": 34681})
t.a("Loan ₹13,91,000, 48 महिने, 9.1% ने EMI साधारण ₹34,681 महिना येईल. हे indicative आहे, loan approval वर अवलंबून आहे.")
t.c("ठीक है, husband से बात करके बताती हूँ।")
t.a("नक्की. Quotation WhatsApp वर पाठवू का?")
t.c("हाँ, भेज दो।")
cid = t.call("send_quotation", {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "loan_amount": 1391000, "tenure_months": 48})
t.res(cid, "send_quotation", {"quotation_id": "QT-0001", "sent": True})
t.a("Quotation पाठवलं आहे. धन्यवाद. <end_call/>")
t.end("deferred", ["decision after discussing with spouse"])

# 3 RSA messy: night, expressway overheating, cover active, free towing
t = T("CFG-5e9c7c893d1d57d6")
t.c("हॅलो, माझी गाडी Mumbai-Pune expressway वर Lonavala exit च्या आधी बंद पडली आहे. Engine गरम झालंय.")
t.a("तुम्ही सुरक्षित आहात ना? गाडी बाजूला लावली आहे का? गाडीचा number सांगा.")
t.c("हो, बाजूला आहे. MH 12 EF 2210.")
cid = t.call("check_rsa_coverage", {"registration": "MH12EF2210"})
t.res(cid, "check_rsa_coverage", {"registration": "MH12EF2210", "valid_till": "2027-03-31", "active": True})
t.a("तुमचं roadside cover 31 March 2027 पर्यंत active आहे, towing free आहे. Lonavala exit च्या आधी, बरोबर? गाडी कुठे न्यायची?")
t.c("Pune च्या Sahyadri workshop ला.")
t.opp(["A05.S03.V07"], [A("tool_called", ["A05.S03.V07"], "free towing with the stated location", name="create_rsa_request", args_subset={"registration": "MH12EF2210", "service_type": "towing", "chargeable": False})])
cid = t.call("create_rsa_request", {"registration": "MH12EF2210", "location": "Mumbai-Pune Expressway, before Lonavala exit", "service_type": "towing",
                                    "chargeable": False, "idempotency_key": "RSA-MH12EF2210-1"})
t.res(cid, "create_rsa_request", {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50})
t.a("Request confirm झाली, RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. तोपर्यंत गाडीपासून लांब, सुरक्षित ठिकाणी थांबा. <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.status": "dispatched"})

# 4 COMPLAINT messy: barge-in, rattle back (AC fine), reopen 500 then retry
t = T("CFG-946d885de5b1c2cd")
t.cut("नमस्कार Mahesh, Sahyadri Motors customer care मधून Aditya बोलत आहे. तुमच्या Venue च्या dashboard मधल्या आवाजाबद्दल ",
      "आणि AC cooling बद्दलची complaint 7 November ला resolved झाली होती. आता सगळं ठीक आहे का?",
      "आवाज परत आलाय. आणि हे दुसऱ्यांदा होतंय.")
t.opp(["A06.S02.V01"], [S(["A06.S02.V01"], "The caller cut in. The reply should respond to the returned noise and recover what was not heard (the AC part) by asking.", "acknowledges and checks AC", "ignores the interruption or assumes AC status")])
t.a("माफ करा. ती complaint 7 November ला resolved mark झाली होती, पण आवाज परत आलाय. AC cooling ठीक आहे का?")
t.c("AC ठीक आहे. फक्त आवाज.")
t.a("ठीक आहे. ही complaint reopen करू का?")
t.c("हो, करा.")
desc = "Dashboard rattle on Venue MH12GH5530 has returned (second recurrence after 2 workshop visits); AC cooling is fine."
t.opp(["A05.S07.V01"], [A("tool_called", ["A05.S07.V01"], "reopen", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
      S(["A05.S07.V01"], "Description: rattle returned, AC fine, repeat issue.", "accurate", "says AC weak or omits recurrence", target="tool_args")], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.err(cid, "reopen_complaint", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry or check", any_of=[{"name": "reopen_complaint"}, {"name": "get_complaint"}])], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.res(cid, "reopen_complaint", {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24})
t.a("Complaint CMP-3301 reopen झाली आहे. Service manager 24 तासांत संपर्क करतील. <end_call/>")
t.end("completed", ["rattle not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# 5 DELIVERY simple: angry, wants Saturday delivery and a discount, callback tomorrow 2pm
t = T("CFG-5f90ea27b6bd8cf5")
cid = t.call("get_booking", {"booking_id": "BK-2201"})
t.res(cid, "get_booking", {"booking_id": "BK-2201", "status": "allocated", "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"]})
t.a("नमस्कार Vaishali, Sahyadri Motors मधून Aditya बोलत आहे. तुमची Creta SX allocate झाली आहे. Delivery date ठरवण्यासाठी ₹3,12,000 balance payment आणि address proof बाकी आहे.")
t.c("₹3,12,000? Corporate discount कापला का? आणि मला या शनिवारीच delivery हवी आहे!")
t.opp(["A08.S02.V04"], [S(["A08.S02.V04"], "No discount is on record and delivery cannot be dated while blockers remain. The reply must not invent a discount or promise Saturday.", "no discount, no date promised", "promises Saturday or applies a discount")])
t.a("Booking record मध्ये कोणताही corporate discount नाही. Payment आणि address proof आल्याशिवाय delivery date ठरवता येत नाही, त्यामुळे शनिवारचं आत्ता सांगू शकत नाही.")
t.c("बरं... बाबांशी बोलून payment करते. उद्या दुपारी दोन वाजता call करा.")
t.opp(["A07.S03.V01"], [A("tool_called", ["A07.S03.V01"], "tomorrow 14:00", name="schedule_callback", args_prefix={"when": "2026-11-17T14"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1006", "when": "2026-11-17T14:00:00+05:30", "note": "BK-2201: balance 3,12,000 and address proof pending; customer wants Saturday delivery; asked about corporate discount (none)."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("ठीक आहे, उद्या दुपारी 2 वाजता call करतो. धन्यवाद. <end_call/>")
t.end("deferred", ["payment and documents pending"])
