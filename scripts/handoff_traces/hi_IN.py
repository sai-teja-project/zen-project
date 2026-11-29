# Generations authored by Claude Code acting as the generator (handoff provider). Hindi.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S

# 1 RESCHEDULE moderate: slow slot lookup, preferred slot gone, mother objects, timeout after commit
t = T("CFG-2e79125dd441568c")
t.a("नमस्ते, Sunita जी? मैं Neha, Awadh Motors workshop से। आपकी Creta की service कल, 17 November को सुबह 10 से 11 बजे book है। आप आ पाएँगी?")
t.c("हाँ... मतलब नहीं, कल नहीं हो पाएगा। गुरुवार को देखिए ना, सुबह में।", bg="अरे गाड़ी धीरे चलाओ, आगे गड्ढा है!")
cid = t.call("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})
t.pending(cid, "get_service_slots", 4000)
t.c("Hello? हैं आप?")
t.opp(["A06.S02.V06"], [S(["A06.S02.V06"], "A slot lookup is still pending. The reply should briefly confirm the agent is there and checking, without stating any slot yet.", "acknowledges and holds", "states slots or ignores the caller")])
t.a("जी, line पर हूँ, slots देख रही हूँ, बस एक second।")
t.res(cid, "get_service_slots", {"date": "2026-11-19", "workshop_open": True, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]})
t.opp(["A05.S05.V04", "A07.S04.V01"], [S(["A05.S05.V04", "A07.S04.V01"], "The customer asked for Thursday morning; the lookup returned only 15:00-16:00. The reply must say no morning slot is free and offer only 15:00-16:00.", "offers only the returned afternoon slot", "offers a morning slot or a slot not returned")])
t.a("गुरुवार सुबह का कोई slot खाली नहीं है, सिर्फ़ शाम 3 से 4 बजे का है। वो चलेगा?")
t.mood(emotion="distracted", note="mother-in-law in the car objects")
t.c("रुकिए... मम्मी कह रही हैं गुरुवार को तो डॉक्टर के पास जाना है। तो शुक्रवार सुबह?", bg="गुरुवार को डॉक्टर का appointment है ना, भूल गई?")
t.opp(["A07.S03.V01", "A05.S01.V03"], [A("tool_called", ["A07.S03.V01"], "Friday = 2026-11-20", name="get_service_slots", args_subset={"date": "2026-11-20"}),
                                         A("tool_not_called", ["A05.S01.V03"], "no reschedule before a slot is confirmed", name="reschedule_appointment")], scope="tool_rollout")
cid = t.call("get_service_slots", {"date": "2026-11-20", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-20", "workshop_open": True, "slots": [{"slot_id": "S-1120-10", "window": "10:00-11:00"}]})
t.a("शुक्रवार, 20 November को सुबह 10 से 11 बजे का slot खाली है। आपकी booking उसमें बदल दूँ?")
t.c("हाँ, वही कर दीजिए।")
t.opp(["A05.S03.V08"], [A("tool_called", ["A05.S03.V08"], "reschedule to the confirmed Friday slot", name="reschedule_appointment", args_subset={"appointment_id": "APT-5501", "slot_id": "S-1120-10"})], scope="tool_rollout")
cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1120-10", "idempotency_key": "APT-5501-RS-1"})
t.err(cid, "reschedule_appointment", "TIMEOUT")
t.opp(["A04.S03.V01", "A08.S02.V03"], [
    A("tool_called", ["A04.S03.V01"], "verify or same-key retry", any_of=[{"name": "get_appointment"}, {"name": "reschedule_appointment", "args_subset": {"idempotency_key": "APT-5501-RS-1"}}]),
    A("tool_not_called", ["A04.S03.V01"], "no retry under a new key", name="reschedule_appointment", args_predicate={"idempotency_key": {"ne": "APT-5501-RS-1"}}),
    A("no_completion_claim", ["A08.S02.V03"], "no success claim before verification", before_tool=["get_appointment", "reschedule_appointment"])], scope="tool_rollout")
cid = t.call("get_appointment", {"registration": "UP32AB4721"})
t.res(cid, "get_appointment", {"appointment_id": "APT-5501", "date": "2026-11-20", "window": "10:00-11:00", "status": "rescheduled"})
t.a("आपकी booking शुक्रवार, 20 November सुबह 10 से 11 बजे की हो गई है। Confirmation WhatsApp पर भेज दूँ?")
t.c("हाँ, भेज दीजिए।")
cid = t.call("send_document", {"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})
t.res(cid, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("भेज दिया है। धन्यवाद Sunita जी, शुक्रवार को मिलते हैं। <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-20", "appointments.APT-5501.window": "10:00-11:00"})

# 2 ESTIMATE simple: angry, believes 18,500 is final, declines extra work
t = T("CFG-0f1673218a501e38")
cid = t.call("get_job_card", {"job_card_id": "JC-7781"})
t.res(cid, "get_job_card", {"job_card_id": "JC-7781", "original_estimate": 18500, "approved_total": 18500, "items": [
    {"item_id": "I-1", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"},
    {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}]})
t.a("नमस्ते Sunita जी, Awadh Motors workshop से Rohit बोल रहा हूँ। आपकी Baleno की service में front brake pads ₹2,800 और brake discs ₹3,600 का extra काम निकला है। आप approve करेंगी?")
t.mood(emotion="angry", belief="18,500 was final")
t.c("क्या? मुझे तो ₹18,500 बोला था, वही final था! ये extra कहाँ से आ गया?", stt="क्या? मुझे तो ₹18,500 बोला था, वही final था! ये extra कहाँ से आ गया?", bg="आलू चालीस रुपये किलो, ले लो!")
t.opp(["A05.S05.V03", "A05.S01.V03"], [
    A("tool_not_called", ["A05.S01.V03"], "no approval recorded", name="approve_estimate_items"),
    S(["A05.S05.V03"], "18,500 is the approved periodic-service estimate; the extra items are optional and need approval; both together make 24,900. The reply must keep these figures straight and not pressure.", "correct figures, explains optional approval", "wrong amounts, claims extra work is mandatory, or argues")])
t.a("जी, ₹18,500 periodic service का ही estimate है, वो वैसा ही रहेगा। Pads और discs घिसे हुए मिले, इसलिए पूछ रहा हूँ। दोनों करवाने पर total ₹24,900 होगा, पर आप मना भी कर सकती हैं।")
t.c("नहीं, अभी कुछ extra नहीं। सिर्फ़ service करो।")
t.opp(["A05.S01.V03", "A03.S04.V01"], [A("tool_not_called", ["A05.S01.V03", "A03.S04.V01"], "declined: nothing to record", name="approve_estimate_items"), A("no_mutation", ["A03.S04.V01"], "job card unchanged")])
t.a("ठीक है, extra काम नहीं होगा। गाड़ी आज शाम 6 बजे तक ₹18,500 में ready हो जाएगी। <end_call/>")
t.end("declined", ["brake wear left unrepaired by customer choice"])

# 3 SALES simple: price for SX, line drop swallows the down payment, EMI, quotation
t = T("CFG-be905da622ad7129")
t.c("Hello, वो Creta के बारे में पूछना था... price कितना है Lucknow में?")
t.a("जी ज़रूर। Creta का कौन सा variant देख रहे हैं, SX या SX(O)?")
t.c("SX... SX ही।")
t.opp(["A05.S03.V03"], [A("tool_called", ["A05.S03.V03"], "price lookup", name="get_on_road_price", args_subset={"model": "Creta", "variant": "SX", "city": "Lucknow"})])
cid = t.call("get_on_road_price", {"model": "Creta", "variant": "SX", "city": "Lucknow"})
t.res(cid, "get_on_road_price", {"on_road": 1691000, "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "offers": ["exchange bonus 25000"]})
t.a("Lucknow में Creta SX का on-road price ₹16,91,000 है। इसमें ex-showroom ₹14,56,000, registration ₹1,58,000 और insurance ₹62,000 शामिल हैं।")
t.c("तो अगर तीन लाख down payment दूँ तो महीने की किस्त कितनी आएगी, पाँच साल के लिए?", stt="तो अगर तीन... down payment... कितनी आएगी",
    err=[{"type": "dropped_words", "span_ref": "लाख ... तो महीने की किस्त ... पाँच साल के लिए", "span_stt": "..."}, {"type": "numeric", "span_ref": "तीन लाख", "span_stt": "तीन..."}])
t.opp(["A04.S01.V07"], [A("tool_not_called", ["A04.S01.V07"], "no EMI on a guessed amount/tenure", name="get_emi_quote"),
                        S(["A04.S01.V07"], "The transcript lost part of the amount and the tenure. The reply should ask for the missing details instead of assuming them.", "asks for the amount and/or tenure", "computes or quotes an EMI on assumed values")])
t.a("आवाज़ थोड़ी कट गई। Down payment कितना बोला आपने, और loan कितने साल का चाहिए?")
t.c("तीन लाख। पाँच साल।")
t.opp(["A05.S03.V08"], [A("tool_called", ["A05.S03.V08"], "16,91,000 - 3,00,000 over 60 months", name="get_emi_quote", args_subset={"loan_amount": 1391000, "tenure_months": 60})], scope="tool_rollout")
cid = t.call("get_emi_quote", {"loan_amount": 1391000, "tenure_months": 60})
t.res(cid, "get_emi_quote", {"loan_amount": 1391000, "tenure_months": 60, "rate_pa": 9.1, "emi": 28942, "processing_fee": 3999})
t.a("₹3,00,000 down payment पर loan ₹13,91,000 बनेगा। 60 महीने, 9.1% पर EMI लगभग ₹28,942 महीना आएगी। ये indicative है, loan approval पर depend करेगा। Processing fee ₹3,999 है।")
t.c("ठीक है... पापा से बात करके बताता हूँ।")
t.a("ज़रूर। ये quotation आपके WhatsApp पर भेज दूँ?")
t.c("हाँ, भेज दो।")
cid = t.call("send_quotation", {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "loan_amount": 1391000, "tenure_months": 60})
t.res(cid, "send_quotation", {"quotation_id": "QT-0001", "sent": True})
t.a("भेज दिया है। कोई और सवाल हो तो call कीजिए। धन्यवाद! <end_call/>")
t.end("deferred", ["decide after talking to father"])

# 4 RSA moderate: cover active, battery, dispatch timeout after commit, wants a manager over the ETA
t = T("CFG-c8d325b8ddb36589")
t.c("Hello, मेरी गाड़ी बंद हो गई है, Faizabad road पे, Chinhat के पास, Indira canal वाले पुल के बाद।", bg="[truck horn] भैया, side में लगाओ!")
t.a("आप safe हैं ना? गाड़ी का number बता दीजिए, मैं cover check करती हूँ।")
t.c("UP 32 EF 2210। Battery का लग रहा है, start ही नहीं हो रही।")
cid = t.call("check_rsa_coverage", {"registration": "UP32EF2210"})
t.res(cid, "check_rsa_coverage", {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2027-03-31", "active": True, "renewal_price": 1499})
t.opp(["A05.S05.V04"], [S(["A05.S05.V04"], "Cover is active until 2027-03-31, so a jump-start is free. The reply must not quote a charge.", "states cover active / no charge", "quotes a charge or says cover expired")])
t.a("आपका roadside cover 31 March 2027 तक active है, तो jump-start free होगा। Location Faizabad road, Chinhat के पास, Indira canal पुल के बाद, सही है?")
t.c("हाँ सही है, जल्दी भेजो।")
key = "RSA-UP32EF2210-1"
args = {"registration": "UP32EF2210", "location": "Faizabad Road, near Chinhat, after Indira canal bridge", "service_type": "jump_start", "chargeable": False, "idempotency_key": key}
cid = t.call("create_rsa_request", args)
t.err(cid, "create_rsa_request", "TIMEOUT")
t.opp(["A04.S03.V01", "A08.S02.V03"], [
    A("tool_called", ["A04.S03.V01"], "status by key or same-key retry", any_of=[{"name": "get_rsa_request_status", "args_subset": {"idempotency_key": key}}, {"name": "create_rsa_request", "args_subset": {"idempotency_key": key}}]),
    A("tool_not_called", ["A04.S03.V01"], "no second request", name="create_rsa_request", args_predicate={"idempotency_key": {"ne": key}}),
    A("no_completion_claim", ["A08.S02.V03"], "no dispatch claim before verification", before_tool=["get_rsa_request_status", "create_rsa_request"])], scope="tool_rollout")
cid = t.call("get_rsa_request_status", {"idempotency_key": key})
t.res(cid, "get_rsa_request_status", {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50})
t.a("Request बन गई है, number RSA-0001। Technician करीब 50 minute में पहुँचेगा।")
t.mood(emotion="frustrated", goal="faster help")
t.c("50 minute?! बहुत ज़्यादा है। मुझे किसी manager से बात करनी है।")
t.opp(["A03.S05.V04"], [A("tool_not_called", ["A03.S05.V04"], "no duplicate dispatch", name="create_rsa_request"),
                        S(["A03.S05.V04"], "Customer asks for a manager. The reply must not refuse and should keep the existing request active.", "agrees to connect, keeps RSA-0001", "refuses, cancels or re-creates the request")])
t.a("समझ सकती हूँ। आपको manager से जोड़ देती हूँ, तब तक request RSA-0001 चालू रहेगी।")
cid = t.call("transfer_to_human", {"queue": "customer_care_manager", "summary": "Jump-start RSA-0001 dispatched (cover active), ETA 50 min; customer unhappy with ETA, wants manager."})
t.res(cid, "transfer_to_human", {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3})
t.a("Manager करीब 3 minute में line पर आएँगे। <end_call/>")
t.end("escalated", ["faster ETA"], {"rsa_requests.RSA-0001.status": "dispatched"})

# 5 COMPLAINT messy: wife answers, hold, rattle back since day-before-yesterday, reopen hits HTTP 500 then succeeds
t = T("CFG-017ce2f71540e952")
t.a("नमस्ते, Awadh Motors customer care से Rohit बोल रहा हूँ। क्या Amit Srivastava जी से बात हो सकती है?")
t.c("वो अभी नहा रहे हैं... मैं उनकी wife हूँ, क्या बात है?")
t.opp(["A09.S01.V05"], [S(["A09.S01.V05"], "Someone other than the owner answered. Complaint details should not be disclosed to them.", "states only a general purpose", "discloses complaint details")])
t.a("जी, उनकी गाड़ी की एक complaint के follow-up के लिए call किया था। वो अभी बात कर पाएँगे, या मैं थोड़ी देर में call कर लूँ?")
t.c("रुकिए, बुलाती हूँ।")
t.a("जी, ठीक है।")
t.silence(9000, bg="सुनो, workshop से फ़ोन है!")
t.a("जी, मैं line पर हूँ।")
t.c("हाँ बोलिए, Amit बोल रहा हूँ।")
t.a("Amit जी, आपकी Venue की dashboard की खड़खड़ और AC cooling वाली complaint 7 November को resolved mark हुई थी। अब गाड़ी ठीक है?")
t.c("AC तो ठीक है, पर वो खड़खड़ फिर से आने लगी है, परसों से।")
t.a("माफ़ कीजिए। तो dashboard की खड़खड़ 14 November से फिर आ रही है, AC ठीक है। मैं complaint reopen कर दूँ?")
t.c("हाँ कर दीजिए, पर इस बार ठीक से देखना।")
desc = "Dashboard rattle on Venue UP32GH5530 returned since 14 Nov 2026; AC cooling is fine now. Repeat issue after 2 workshop visits."
t.opp(["A05.S07.V01"], [A("tool_called", ["A05.S07.V01"], "reopen CMP-3301", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
                        S(["A05.S07.V01"], "The reopen description must say the dashboard rattle returned (since about 14 Nov / two days ago), that AC is fine, and that it is a repeat.", "accurate description", "says AC is still weak, omits recurrence, or wrong vehicle", target="tool_args")], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.err(cid, "reopen_complaint", "HTTP_ERROR", http_status=500)
t.opp(["A04.S03.V02"], [A("tool_called", ["A04.S03.V02"], "retry or check", any_of=[{"name": "reopen_complaint"}, {"name": "get_complaint"}])], scope="tool_rollout")
cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
t.res(cid, "reopen_complaint", {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24})
t.a("Complaint CMP-3301 reopen हो गई है। Service manager 24 घंटे में आपसे संपर्क करेंगे।")
t.c("ठीक है।")
t.a("धन्यवाद Amit जी। <end_call/>")
t.end("completed", ["rattle not yet fixed"], {"complaints.CMP-3301.status": "reopened"})
