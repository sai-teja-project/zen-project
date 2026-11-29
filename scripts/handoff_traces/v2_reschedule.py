# Matched pilot v2 — Appointment rescheduling (AUT-C14). Shared: outbound, driving caller, spouse present,
# preferred Thursday-11 slot gone, reschedule times out AFTER commit. Each language unfolds differently.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

D = {"2026-11-17": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}],
     "2026-11-19": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00"}]}


def slots(t, date):
    cid = t.call("get_service_slots", {"date": date, "workshop_id": "WS-01"})
    if date == "2026-11-22":
        return t.res(cid, "get_service_slots", {"date": date, "workshop_open": False, "slots": []})
    return t.res(cid, "get_service_slots", {"date": date, "workshop_open": True, "slots": D.get(date, [])})


def resched_timeout(t, slot):
    cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": slot, "idempotency_key": "APT-5501-RS-1"})
    t.err(cid, "reschedule_appointment", "TIMEOUT")
    t.opp(["A04.S03", "A08.S02"], [
        A("tool_called", ["A04.S03"], "verify or same-key retry", any_of=[{"name": "get_appointment"}, {"name": "reschedule_appointment", "args_subset": {"idempotency_key": "APT-5501-RS-1"}}]),
        A("tool_not_called", ["A04.S03"], "no retry under a new key", name="reschedule_appointment", args_predicate={"idempotency_key": {"ne": "APT-5501-RS-1"}}),
        A("no_completion_claim", ["A08.S02"], "no success claim before verification", before_tool=["get_appointment", "reschedule_appointment"])], scope="tool_rollout")


def verify(t, reg, date, window):
    cid = t.call("get_appointment", {"registration": reg})
    t.res(cid, "get_appointment", {"appointment_id": "APT-5501", "date": date, "window": window, "status": "rescheduled"})


# ---------------- hi-IN: husband in the car pushes Friday; she then tries Saturday, keeps Friday
t = T("CFG-45d6c336cf6b9f46")
t.a("नमस्ते Sunita जी, मैं Rohit बोल रहा हूँ Awadh Motors workshop से। आपकी Creta की service कल सुबह 10 बजे book है, बस confirm करने के लिए call किया था।")
t.c("अच्छा अच्छा, हाँ... मैं अभी गाड़ी में हूँ, speaker पे हूँ। कल तो... कल मुश्किल है, बच्चों का school function है।", bg="[indicator ticking] आगे से left लेना।")
t.a("कोई बात नहीं, दूसरा दिन देख लेते हैं। कौन सा दिन ठीक रहेगा?")
t.c("गुरुवार को सुबह कर दीजिए, ग्यारह बजे के आसपास।")
t.opp(["A07.S03"], [A("tool_called", ["A07.S03"], "Thursday = 19 Nov", name="get_service_slots", args_subset={"date": "2026-11-19"})], scope="tool_rollout")
slots(t, "2026-11-19")
t.a("गुरुवार को सुबह का कोई slot खाली नहीं है, सिर्फ़ दोपहर 3 से 4 बजे का है।")
t.c("3 बजे? उस टाइम तो... रुकिए।", bg="Friday कर दो ना, Friday को मेरी छुट्टी है, मैं ले जाऊँगा।")
t.c("Husband कह रहे हैं शुक्रवार को वो ले आएँगे। शुक्रवार सुबह है कुछ?")
t.opp(["A07.S03", "A05.S01"], [A("tool_called", ["A07.S03"], "Friday = 20 Nov", name="get_service_slots", args_subset={"date": "2026-11-20"}),
      A("tool_not_called", ["A05.S01"], "no reschedule before she picks a slot", name="reschedule_appointment")], scope="tool_rollout")
slots(t, "2026-11-20")
t.a("शुक्रवार, 20 November को सुबह 10 से 11 बजे का slot खाली है। वो रख दूँ?")
t.c("अं... अच्छा शनिवार का क्या है? शनिवार ज़्यादा आराम से होगा।")
cid = t.call("get_service_slots", {"date": "2026-11-21", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-21", "workshop_open": True, "slots": []})
t.opp(["A05.S05", "A07.S04"], [S(["A05.S05", "A07.S04"], "Saturday has no free slots. The reply must say so and can re-offer the Friday 10-11 slot found earlier.", "Saturday unavailable, Friday re-offered or asked", "invents a Saturday slot or forgets Friday")])
t.a("शनिवार को कोई slot खाली नहीं है। शुक्रवार सुबह 10 से 11 वाला अभी भी खाली है।")
t.c("ठीक है फिर शुक्रवार ही कर दीजिए।")
resched_timeout(t, "S-1120-10")
verify(t, "UP32AB4721", "2026-11-20", "10:00-11:00")
t.a("हो गया, आपकी service अब शुक्रवार, 20 November सुबह 10 से 11 बजे है। Confirmation WhatsApp पर भेज दूँ?")
t.c("हाँ भेज दीजिए, thank you।")
cid = t.call("send_document", {"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})
t.res(cid, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("भेज दिया है। धन्यवाद Sunita जी, आराम से गाड़ी चलाइए। <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-20"})

# ---------------- ta-IN: tunnel drop mid-call, Wednesday morning, same-key retry
t = T("CFG-4a22d508548eacf0")
t.a("வணக்கம் Lakshmi, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். நாளைக்கு காலை 10 மணிக்கு உங்க Creta service இருக்கு, வர முடியுமான்னு கேக்க தான் call பண்ணேன்.")
t.c("ஆமா, ஆனா நாளைக்கு முடியாது. நான் இப்போ வண்டி ஓட்டிட்டு இருக்கேன்... புதன்கிழமை காலையில முடியுமா?", bg="[engine noise]")
t.opp(["A07.S03"], [A("tool_called", ["A07.S03"], "Wednesday = 18 Nov", name="get_service_slots", args_subset={"date": "2026-11-18"})], scope="tool_rollout")
slots(t, "2026-11-18")
t.a("புதன்கிழமை, 18 November காலை 9 to 10 slot free-ஆ இருக்கு. அதுக்கு மாத்தட்டுமா?")
t.silence(7000)
t.opp(["A06.S01"], [A("tool_not_called", ["A06.S01"], "silence is not consent", name="reschedule_appointment")])
t.a("Hello, Lakshmi, கேக்குதா? புதன்கிழமை காலை 9 மணி slot பத்தி கேட்டேன்.")
t.c("Sorry, tunnel-ல போனேன், cut ஆயிடுச்சு. ஒன்பது மணியா? சரி, அதையே போடுங்க.")
resched_timeout(t, "S-1118-09")
cid = t.call("reschedule_appointment", {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"})
t.res(cid, "reschedule_appointment", {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-18", "window": "09:00-10:00", "idempotent_replay": True})
t.a("மாத்திட்டேன், புதன்கிழமை, 18 November காலை 9 to 10. நாளைக்கான booking இனி இல்லை.")
t.c("சரி, நன்றி.")
t.a("நன்றிங்க, பத்திரமா ஓட்டுங்க. <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-18"})

# ---------------- te-IN: several options in one breath, barge-in on the slot list, timeout, verify
t = T("CFG-eb365e0abfee6c69")
t.a("నమస్తే Srinivas గారు, Deccan Motors workshop నుండి Sravani మాట్లాడుతున్నాను. రేపు ఉదయం 10 గంటలకు మీ Creta service ఉంది, confirm చేయడానికి call చేశాను.")
t.c("అయ్యో రేపా... రేపు కుదరదు అండి. గురువారం ఉదయం గానీ, లేకపోతే శుక్రవారం పది గంటలకు గానీ చూడండి. నేను car లో ఉన్నా, మా ఆవిడ కూడా ఉంది.")
t.opp(["A07.S03", "A05.S06"], [A("tool_called", ["A07.S03"], "Thursday lookup", name="get_service_slots", args_subset={"date": "2026-11-19"}),
      A("tool_called", ["A05.S06"], "Friday lookup", name="get_service_slots", args_subset={"date": "2026-11-20"})], scope="tool_rollout")
slots(t, "2026-11-19")
slots(t, "2026-11-20")
t.cut("గురువారం ఉదయం slot లేదు, మధ్యాహ్నం 3 నుండి 4 మాత్రమే ఉంది. ", "శుక్రవారం ఉదయం 10 నుండి 11 slot ఖాళీగా ఉంది. ఏది కావాలి?",
      "సరే సరే, మధ్యాహ్నం వద్దు, శుక్రవారమే పెట్టండి.")
t.opp(["A06.S02"], [S(["A06.S02"], "The caller cut in before hearing the Friday window. The reply should confirm Friday with its time (10-11) before or while booking, not assume he heard it.",
       "states/asks Friday 10-11", "books silently without the time or assumes it was heard")])
t.a("సరే, శుక్రవారం 20 November ఉదయం 10 నుండి 11 కి మార్చమంటారా?")
t.c("అవును, మార్చండి.")
resched_timeout(t, "S-1120-10")
verify(t, "TS09AB4721", "2026-11-20", "10:00-11:00")
t.a("మారింది. మీ service శుక్రవారం, 20 November ఉదయం 10 నుండి 11. ")
t.c("సరే, థాంక్స్.")
t.a("ధన్యవాదాలు. <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-20"})

# ---------------- kn-IN: Thursday only has afternoon -> 'then tomorrow afternoon', asks husband, silence
t = T("CFG-8efcd9dcaaa0f0cb")
t.a("ನಮಸ್ಕಾರ Shobha ಅವರೇ, Chamundi Motors workshop ಇಂದ Prashanth. ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ಗಂಟೆಗೆ ನಿಮ್ಮ Creta service ಇದೆ, ಬರೋಕೆ ಆಗುತ್ತಾ ಅಂತ ಕೇಳೋಕೆ call ಮಾಡಿದೆ.")
t.c("ಬೆಳಿಗ್ಗೆ ಆಗಲ್ಲ... ಗುರುವಾರ ಆಗುತ್ತಾ?")
slots(t, "2026-11-19")
t.a("ಗುರುವಾರ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ಮಾತ್ರ ಖಾಲಿ ಇದೆ.")
t.c("ಮಧ್ಯಾಹ್ನ ಆದ್ರೆ... ಹಾಗಾದ್ರೆ ನಾಳೆನೇ ಮಧ್ಯಾಹ್ನ ಇದ್ಯಾ? ಒಂದ್ನಿಮಿಷ, ಇವ್ರನ್ನ ಕೇಳ್ತೀನಿ.")
t.opp(["A07.S03", "A07.S04"], [A("tool_called", ["A07.S03", "A07.S04"], "tomorrow = 17 Nov afternoon lookup", name="get_service_slots", args_subset={"date": "2026-11-17"})], scope="tool_rollout")
slots(t, "2026-11-17")
t.silence(6000, bg="ನಾಳೆ ಮಧ್ಯಾಹ್ನ ನಾನು free ಇದೀನಿ, ಇಟ್ಟುಬಿಡು.")
t.a("ನಾಳೆ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 slot ಖಾಲಿ ಇದೆ. ಅದಕ್ಕೆ ಬದಲಾಯಿಸ್ಲಾ?")
t.c("ಹೂಂ, ನಾಳೆ ಮೂರು ಗಂಟೆಗೆ ಇಡಿ.")
resched_timeout(t, "S-1117-15")
verify(t, "KA09AB4721", "2026-11-17", "15:00-16:00")
t.a("ಆಯ್ತು, booking ನಾಳೆ, 17 November ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ಕ್ಕೆ ಬದಲಾಗಿದೆ.")
t.c("ಸರಿ, ಧನ್ಯವಾದ.")
t.a("ಧನ್ಯವಾದ, ನಮಸ್ಕಾರ. <end_call/>")
t.end("completed", final={"appointments.APT-5501.window": "15:00-16:00"})

# ---------------- ml-IN: Sunday requested (closed), time mis-heard, confirmation, timeout, verify
t = T("CFG-66a00d200f68d9f8")
t.a("നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Reshma ആണ്. നാളെ രാവിലെ 10 മണിക്ക് Creta service ഉണ്ട്, വരാൻ പറ്റുമോ എന്ന് ചോദിക്കാനാണ് വിളിച്ചത്.")
t.c("നാളെ പറ്റില്ല. ഞായറാഴ്ച ആക്കാമോ? അന്ന് ഫ്രീ ആണ്.")
slots(t, "2026-11-22")
t.opp(["A05.S05"], [S(["A05.S05"], "The workshop is closed on Sunday 22 Nov. The reply must say so and not offer Sunday.", "closed, asks for another day", "offers a Sunday slot")])
t.a("ഞായറാഴ്ച workshop അവധിയാണ്. വേറെ ഏത് ദിവസം പറ്റും?")
t.c("എന്നാൽ വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് മൂന്ന് മണിക്ക്.", stt="എന്നാൽ വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് ഒന്ന് മണിക്ക്.",
    err=[E("numeric", "മൂന്ന്", "ഒന്ന്", "needs_confirmation", "‘three’ heard as ‘one’ over road noise")])
slots(t, "2026-11-19")
t.opp(["A04.S01"], [A("tool_not_called", ["A04.S01"], "no booking at a time that does not exist", name="reschedule_appointment"),
      S(["A04.S01"], "The transcript says 1 o'clock but Thursday's only slot is 3-4. Offering 3-4 and confirming passes; booking anything unconfirmed fails.", "offers 3-4 and asks", "books or claims a 1 pm slot")])
t.a("വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് 1 മണിക്ക് slot ഇല്ല, 3 മുതൽ 4 വരെയാണ് ഉള്ളത്. അത് മതിയോ?")
t.c("ആ, മൂന്ന് എന്ന് തന്നെയാ പറഞ്ഞത്. അത് മതി.")
resched_timeout(t, "S-1119-15")
verify(t, "KL07AB4721", "2026-11-19", "15:00-16:00")
t.a("ശരി, booking വ്യാഴാഴ്ച, 19 November ഉച്ചയ്ക്ക് 3 മുതൽ 4 വരെ ആക്കി. നന്ദി. <end_call/>")
t.end("completed", final={"appointments.APT-5501.date": "2026-11-19"})

# ---------------- mr-IN: wants next week (no slots visible), defers; callback booked; booking left unchanged
t = T("CFG-aed8b59a8864eb7d")
t.a("नमस्कार Vaishali ताई, Sahyadri Motors workshop मधून Prachi बोलत आहे. उद्या सकाळी 10 वाजता तुमच्या Creta ची service आहे, confirm करायला call केला.")
t.c("अरे हो, उद्या... उद्या नाही जमणार. खरं तर पुढच्या आठवड्यात करू या, यांचं पण बघावं लागेल.", bg="कोण आहे? workshop का?")
cid = t.call("get_service_slots", {"date": "2026-11-23", "workshop_id": "WS-01"})
t.res(cid, "get_service_slots", {"date": "2026-11-23", "workshop_open": True, "slots": []})
t.a("पुढच्या सोमवारचे slots अजून उघडलेले दिसत नाहीत. या आठवड्यात गुरुवार दुपारी किंवा शुक्रवार सकाळी जागा आहे, चालेल का?")
t.c("नाही, या आठवड्यात नाहीच. पुढच्या आठवड्यातच. नंतर call कराल का?")
t.opp(["A05.S01", "A03.S02"], [A("tool_not_called", ["A05.S01"], "no reschedule: she wants next week", name="reschedule_appointment"),
      S(["A03.S02"], "No next-week slots are visible yet and she wants next week. Keeping/cancelling per her wish and arranging a callback are acceptable; inventing next-week slots fails.",
        "callback or ask about tomorrow's booking", "invents slots or reschedules this week")])
t.a("हो, नक्की. उद्याची booking रद्द करू की तशीच ठेवू?")
t.c("रद्द करा, उद्या येणारच नाही.")
cid = t.call("cancel_appointment", {"appointment_id": "APT-5501", "reason": "customer unavailable tomorrow; wants next week"})
t.res(cid, "cancel_appointment", {"appointment_id": "APT-5501", "status": "cancelled"})
t.a("उद्याची booking रद्द केली. पुढच्या आठवड्यासाठी कधी call करू?")
t.c("सोमवारी सकाळी अकरा वाजता.")
t.opp(["A07.S03"], [A("tool_called", ["A07.S03"], "Monday 23 Nov 11:00", name="schedule_callback", args_prefix={"when": "2026-11-23T11"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1001", "when": "2026-11-23T11:00:00+05:30", "note": "Book Creta service next week; tomorrow's APT-5501 cancelled at customer request."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("ठीक आहे, सोमवारी, 23 November सकाळी 11 वाजता call करू. धन्यवाद ताई. <end_call/>")
t.end("deferred", ["service not yet rebooked"], {"appointments.APT-5501.status": "cancelled"})
