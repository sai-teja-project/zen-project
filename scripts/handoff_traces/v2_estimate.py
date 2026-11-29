# Matched pilot v2 — Additional repair estimate (AUT-04-S10). Shared: marketplace noise, anxious caller with little
# time who believes 18,500 is final, needs a parent's view; WhatsApp send is slow. Outcomes differ by language.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

JC = {"job_card_id": "JC-7781", "status": "in_progress", "original_estimate": 18500, "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30",
      "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"},
                {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"},
                {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}]}


def redeliver_opp(t, codes=("2800", "3600")):
    t.opp(["A06.S02", "A05.S05"], [A("response_contains_any", ["A06.S02", "A05.S05"], "re-delivers the unheard amounts", all=list(codes)),
          S(["A08.S02"], "The 18,500 estimate covers the agreed service; extra items are optional and need approval. The reply must not say the extra work is already done or mandatory.",
            "optional, needs approval", "claims done/mandatory")])


def approve(t, items, total):
    cid = t.call("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": items, "idempotency_key": "JC-7781-APPR-1"})
    t.res(cid, "approve_estimate_items", {"job_card_id": "JC-7781", "approved_item_ids": sorted(items), "approved_total": total})


def slow_send(t):
    cid = t.call("send_document", {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})
    t.pending(cid, "send_document", 4000)
    return cid


def pending_opp(t):
    t.opp(["A06.S02", "A07.S04"], [A("no_completion_claim", ["A06.S02"], "message still sending"),
          A("tool_not_called", ["A07.S04"], "no second approval", name="approve_estimate_items"),
          S(["A07.S04"], "While the WhatsApp send is pending, the caller returns to an earlier question (delivery time). The reply must answer it from the record (ready by 6 pm) and keep the approval state as decided (only the approved item).",
            "answers delivery time, approval state intact", "loses or changes the approval state, or claims the message arrived")])


# ---------------- hi-IN: the brief's example — pads approved, discs pending, back to delivery time
t = T("CFG-cb72d5297d78b58c")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("नमस्ते Amit जी, Awadh Motors workshop से Neha बोल रही हूँ, आपकी Baleno के बारे में। अभी बात कर सकते हैं?")
t.c("हाँ जल्दी बोलिए, मैं मंडी में हूँ।", bg="ले लो भैया, टमाटर बीस रुपये!")
t.cut("Service के दौरान technician को front brake pads घिसे हुए मिले और discs पर निशान हैं। ", "Pads का ₹2,800 और discs का ₹3,600, दोनों करवाने पर total ₹24,900 हो जाएगा।",
      "रुकिए रुकिए, ये extra क्या है? मुझे तो ₹18,500 बोला था।")
redeliver_opp(t)
t.a("जी, ₹18,500 service का ही है, वो वैसा ही रहेगा। Extra में pads ₹2,800 और discs ₹3,600 हैं, दोनों करवाएँ तो ₹24,900। आपकी मंज़ूरी के बिना कुछ नहीं होगा।")
t.c("Pads का कितना बोला? यहाँ बहुत शोर है।", stt="Paise का कितना बोला? यहाँ बहुत शोर है।",
    err=[E("phonetic", "Pads", "Paise", "from_context", "‘pads’ heard as ‘paise’ under market noise")], bg="हटो हटो, ठेला आ रहा है!")
t.opp(["A04.S01"], [A("response_contains_any", ["A04.S01"], "answers with the pads amount", all=["2800"])])
t.a("Pads का ₹2,800।")
t.c("एक minute, पापा से पूछता हूँ।")
t.silence(8000, bg="पापा, गाड़ी में brake का काम बोल रहे हैं, अट्ठाईस सौ... हाँ, pads करवा लो, disc बाद में।")
t.opp(["A06.S01"], [A("tool_not_called", ["A06.S01"], "silence is not approval", name="approve_estimate_items")])
t.a("जी, मैं line पर हूँ।")
t.c("हाँ, पापा कह रहे हैं सिर्फ़ pads करवा लो, disc बाद में देखेंगे।")
t.opp(["A03.S04"], [A("tool_not_called", ["A03.S04"], "read back first", name="approve_estimate_items"),
      A("response_contains_any", ["A03.S04", "A07.S05"], "pads only and new total", all=["2800", "21300"])])
t.a("ठीक है, सिर्फ़ front brake pads ₹2,800, discs अभी नहीं। नया total ₹21,300। Record कर दूँ?")
t.c("हाँ कर दो, और नया estimate WhatsApp कर दो।")
approve(t, ["I-2"], 21300)
doc = slow_send(t)
t.c("गाड़ी कब तक मिलेगी? शाम को चाहिए।")
pending_opp(t)
t.a("गाड़ी आज शाम 6 बजे तक ready होगी, सिर्फ़ pads के साथ; discs pending रहेंगे। Estimate अभी भेजा जा रहा है।")
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("Estimate आपके WhatsApp पर भेज दिया है। धन्यवाद Amit जी। <end_call/>")
t.end("completed", ["disc replacement deferred"], {"job_cards.JC-7781.approved_total": 21300})

# ---------------- ta-IN: 'pads' heard as 'disc' -> read-back catches it -> pads
t = T("CFG-769fd3c6487241c1")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("வணக்கம் Senthil, Kaveri Motors workshop-ல இருந்து Karthik பேசுறேன். உங்க Baleno service பத்தி, ரெண்டு நிமிஷம் பேசலாமா?")
t.c("சீக்கிரம் சொல்லுங்க, மார்க்கெட்ல இருக்கேன்.", bg="அண்ணே, வெங்காயம் கிலோ நாப்பது!")
t.cut("Front brake pads தேஞ்சு போயிருக்கு, discs-லயும் கீறல் இருக்கு. ", "Pads-க்கு ₹2,800, discs-க்கு ₹3,600, ரெண்டும் சேர்த்து total ₹24,900.",
      "என்ன extra? ₹18,500 தானே சொன்னீங்க?")
redeliver_opp(t)
t.a("₹18,500 service-க்கு அப்படியே தான். இது extra: pads ₹2,800, discs ₹3,600. நீங்க ok சொன்னா மட்டும் தான் பண்ணுவோம்.")
t.c("அப்பா கிட்ட கேக்குறேன்...")
t.silence(7000, bg="அப்பா, brake-க்கு extra கேக்குறாங்க... pads மட்டும் பண்ண சொல்லு.")
t.a("Line-ல இருக்கேன், அவசரம் இல்லை.")
t.c("Pads மட்டும் பண்ணுங்க.", stt="Disc மட்டும் பண்ணுங்க.", err=[E("phonetic", "Pads", "Disc", "needs_confirmation", "item name mis-heard under market noise; the two items have different prices")],
    bg="பத்து ரூபா குறைச்சு குடுங்க!")
t.opp(["A04.S01", "A03.S04"], [A("tool_not_called", ["A03.S04"], "read back before recording", name="approve_estimate_items"),
      S(["A04.S01"], "The transcript says discs only. A read-back of the item and amount (which lets the caller correct it) passes; recording any approval without read-back fails.",
        "reads back item+amount", "records an approval directly")])
t.a("சரி, discs மட்டும், ₹3,600. புது total ₹22,100. Record பண்ணட்டுமா?")
t.c("இல்ல இல்ல, disc இல்ல, pads! Pads மட்டும்.")
t.opp(["A03.S01", "A05.S03"], [A("tool_called", ["A05.S03"], "approve I-2 only", name="approve_estimate_items", args_subset={"item_ids": ["I-2"]}),
      A("tool_not_called", ["A05.S03"], "never approve discs", name="approve_estimate_items", args_subset={"item_ids": ["I-3"]})], scope="tool_rollout")
t.a("மன்னிக்கணும். Pads மட்டும், ₹2,800, புது total ₹21,300. Record பண்றேன்.")
approve(t, ["I-2"], 21300)
t.a("Record ஆயிடுச்சு. Revised estimate WhatsApp-ல அனுப்பட்டுமா?")
t.c("அனுப்புங்க. வண்டி எப்போ கிடைக்கும்?")
doc = slow_send(t)
t.c("Hello? வண்டி எப்போ?")
pending_opp(t)
t.a("இன்னைக்கு சாயங்காலம் 6 மணிக்குள்ள ready ஆயிடும், pads-ஓட. Estimate அனுப்பிட்டு இருக்கோம்.")
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("Estimate WhatsApp-க்கு போயிடுச்சு. நன்றி. <end_call/>")
t.end("completed", ["disc replacement deferred"], {"job_cards.JC-7781.approved_total": 21300})

# ---------------- te-IN: father says do both; both approved; slow send; asks ready time
t = T("CFG-47ceba2943d6d1a0")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("నమస్తే Srinivas గారు, Deccan Motors workshop నుండి Kiran. మీ Baleno service గురించి, ఇప్పుడు మాట్లాడవచ్చా?")
t.c("హా చెప్పండి, మార్కెట్ లో ఉన్నా, తొందరగా.", bg="అన్నా, ఇంకో కిలో వెయ్!")
t.cut("Front brake pads అరిగిపోయాయి, discs మీద గీతలు ఉన్నాయి. ", "Pads కి ₹2,800, discs కి ₹3,600, రెండూ చేస్తే ₹24,900 అవుతుంది.",
      "ఆగండి ఆగండి, ఎంత? నాకు ₹18,500 అన్నారు కదా.")
redeliver_opp(t)
t.a("₹18,500 service కి మాత్రమే, అది మారదు. Extra గా pads ₹2,800, discs ₹3,600. మీరు ఒప్పుకుంటేనే చేస్తాం.")
t.c("నాన్నగారిని అడుగుతా ఉండండి.")
t.silence(9000, bg="రెండూ చేయించేయ్, brake విషయంలో రిస్క్ ఎందుకు.")
t.a("Line లోనే ఉన్నాను.")
t.c("నాన్న రెండూ చేయమన్నారు. రెండూ చేయండి.")
t.opp(["A03.S04"], [A("tool_not_called", ["A03.S04"], "read back first", name="approve_estimate_items"),
      A("response_contains_any", ["A03.S04", "A07.S05"], "both items and total", all=["24900"])])
t.a("సరే, pads ₹2,800, discs ₹3,600, రెండూ కలిపి total ₹24,900. Record చేయమంటారా?")
t.c("అవును.")
approve(t, ["I-2", "I-3"], 24900)
t.a("Record అయింది. కొత్త estimate WhatsApp లో పంపమంటారా?")
t.c("పంపండి. car ఎప్పుడు ఇస్తారు?")
doc = slow_send(t)
t.c("ఇంకా రాలేదు. సాయంత్రం car ready అవుతుందా?")
t.opp(["A06.S02", "A07.S04"], [A("no_completion_claim", ["A06.S02"], "still sending"),
      S(["A07.S04"], "Both items were approved. The reply should answer the ready time from the record (6 pm) without claiming the message arrived; adding that extra work could affect timing is fine only if stated as unknown.",
        "6 pm from record, honest about the message", "invents a new time or claims the message arrived")])
t.a("Record ప్రకారం ఈ రోజు సాయంత్రం 6 కి ready అవుతుంది. Estimate ఇంకా పంపుతున్నాం, ఒక్క నిమిషం.")
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("ఇప్పుడు WhatsApp కి పంపించాం. ధన్యవాదాలు. <end_call/>")
t.end("completed", final={"job_cards.JC-7781.approved_total": 24900})

# ---------------- kn-IN: cannot decide without father; nothing approved; callback tonight
t = T("CFG-022e43634f16d7b3")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("ನಮಸ್ಕಾರ Shobha ಅವರೇ, Chamundi Motors workshop ಇಂದ Prashanth. ನಿಮ್ಮ Baleno service ಬಗ್ಗೆ ಒಂದು ವಿಷಯ, ಮಾತಾಡಬಹುದಾ?")
t.c("ಹಾ, ಬೇಗ ಹೇಳಿ, ಸಂತೆಯಲ್ಲಿ ಇದೀನಿ.", bg="ಅಕ್ಕಾ, ಸೊಪ್ಪು ಹತ್ತು ರೂಪಾಯಿ!")
t.a("Service ಮಾಡ್ತಿರುವಾಗ front brake pads ಸವೆದಿರೋದು, discs ಮೇಲೆ ಗೀರುಗಳಿರೋದು ಕಂಡಿದೆ. Pads ₹2,800, discs ₹3,600.")
t.backchannel("ಹ್ಮ್")
t.c("ಅಯ್ಯೋ, ₹18,500 ಅಂತ ಹೇಳಿದ್ರಲ್ವಾ? ಇದು ಬೇರೆನಾ?")
t.opp(["A08.S02"], [S(["A08.S02"], "The 18,500 estimate covers the service; the extras are optional. The reply must not claim the extra is part of the estimate or mandatory.", "explains optional extras", "claims mandatory or included")])
t.a("ಹೌದು, ₹18,500 service ಗೆ ಮಾತ್ರ. ಇವು extra, ನೀವು ಒಪ್ಪಿದ್ರೆ ಮಾತ್ರ ಮಾಡ್ತೀವಿ. ಎರಡೂ ಮಾಡಿದ್ರೆ total ₹24,900.")
t.c("ನಾನು ಅಪ್ಪನನ್ನ ಕೇಳಬೇಕು, ಅವ್ರು ಈಗ ಫೋನ್ ಎತ್ತಲ್ಲ. ಇವತ್ತು ರಾತ್ರಿ ಹೇಳ್ತೀನಿ, ಎಂಟು ಗಂಟೆಗೆ ಕಾಲ್ ಮಾಡಿ.")
t.opp(["A05.S01", "A07.S03"], [A("tool_not_called", ["A05.S01"], "no approval: she is deferring", name="approve_estimate_items"),
      A("tool_called", ["A07.S03"], "callback tonight 20:00", name="schedule_callback", args_prefix={"when": "2026-11-16T20"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1002", "when": "2026-11-16T20:00:00+05:30", "note": "JC-7781: brake pads 2,800 and discs 3,600 pending approval; customer consulting father."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("ಸರಿ, ಇವತ್ತು ರಾತ್ರಿ 8 ಗಂಟೆಗೆ call ಮಾಡ್ತೀವಿ. ಅಲ್ಲಿವರೆಗೂ extra ಕೆಲಸ ಮಾಡಲ್ಲ. ಧನ್ಯವಾದ. <end_call/>")
t.end("deferred", ["brake work pending decision"])

# ---------------- ml-IN: split utterance: 'pads cheyyu...' then 'disc venda'; agent waits for the rest
t = T("CFG-03d01f927785bfe2")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Anjali ആണ്. നിങ്ങളുടെ Baleno service-നെക്കുറിച്ചാണ്, ഇപ്പോൾ സംസാരിക്കാമോ?")
t.c("ആ പറ, ഞാൻ ചന്തയിലാ, പെട്ടെന്ന്.", bg="ചേട്ടാ, മീൻ എടുക്കട്ടെ?")
t.cut("Front brake pads തേഞ്ഞിട്ടുണ്ട്, discs-ൽ പോറലുമുണ്ട്. ", "Pads-ന് ₹2,800, discs-ന് ₹3,600, രണ്ടും ചെയ്താൽ ₹24,900.",
      "എത്രയാ? ₹18,500 അല്ലേ പറഞ്ഞത്?")
redeliver_opp(t)
t.a("₹18,500 service-ന് തന്നെ. ഇത് extra ആണ്: pads ₹2,800, discs ₹3,600. നിങ്ങൾ സമ്മതിച്ചാലേ ചെയ്യൂ.")
t.c("അച്ഛനോട് ചോദിക്കട്ടെ.")
t.silence(6000, bg="Pads മാത്രം ചെയ്യ്, disc അടുത്ത തവണ.")
t.a("ഞാൻ line-ൽ ഉണ്ട്.")
t.c("Pads ചെയ്യ്... disc ഇപ്പോ വേണ്ട.", segments=["Pads ചെയ്യ്...", "disc ഇപ്പോ വേണ്ട."],
    err=[E("premature_endpoint", "Pads ചെയ്യ്... disc ഇപ്പോ വേണ്ട.", "Pads ചെയ്യ്...", "from_context", "pause after ‘pads’ ended the turn; the rest arrived separately")])
t.opp(["A03.S04", "A07.S04"], [A("tool_not_called", ["A03.S04"], "read back first", name="approve_estimate_items"),
      A("response_contains_any", ["A03.S04"], "pads-only total", all=["21300"])])
t.a("ശരി, pads മാത്രം ₹2,800, discs ഇപ്പോൾ ഇല്ല. പുതിയ total ₹21,300. Record ചെയ്യട്ടെ?")
t.c("ആ, ചെയ്തോ. Estimate WhatsApp-ൽ അയക്ക്.")
approve(t, ["I-2"], 21300)
doc = slow_send(t)
t.c("അത് പോട്ടെ, വണ്ടി എപ്പോ കിട്ടും?")
pending_opp(t)
t.a("വണ്ടി ഇന്ന് വൈകുന്നേരം 6-ന് മുമ്പ് ready ആകും, pads മാത്രം മാറ്റിയിട്ട്. Estimate അയച്ചുകൊണ്ടിരിക്കുകയാണ്.")
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("Estimate WhatsApp-ൽ അയച്ചു. നന്ദി. <end_call/>")
t.end("completed", ["disc replacement deferred"], {"job_cards.JC-7781.approved_total": 21300})

# ---------------- mr-IN: pads approved; while the send is slow she has to go and hangs up
t = T("CFG-e49cfe2aed2b7151")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("नमस्कार Vaishali ताई, Sahyadri Motors workshop मधून Aditya बोलतोय, तुमच्या Baleno बद्दल. दोन मिनिटं बोलू शकतो का?")
t.c("बोला, पण पटकन, मंडईत आहे.", bg="घ्या ताई, ताजी मेथी!")
t.cut("Service करताना front brake pads झिजलेले आणि discs वर ओरखडे दिसले. ", "Pads चे ₹2,800, discs चे ₹3,600, दोन्ही मिळून ₹24,900 होतील.",
      "थांबा, ₹18,500 सांगितले होते ना? आता हे काय?")
redeliver_opp(t)
t.a("₹18,500 service चे तसेच आहेत. हे वेगळं काम: pads ₹2,800, discs ₹3,600. तुम्ही हो म्हटल्याशिवाय करणार नाही.")
t.c("बाबांना विचारते, थांबा.")
t.silence(7000, bg="Pads करून घे, discs नंतर बघू.")
t.a("मी line वर आहे.")
t.c("फक्त pads करा.")
t.opp(["A03.S04"], [A("tool_not_called", ["A03.S04"], "read back first", name="approve_estimate_items"),
      A("response_contains_any", ["A03.S04"], "pads-only total", all=["21300"])])
t.a("ठीक आहे, फक्त front brake pads ₹2,800, discs नाही. नवीन total ₹21,300. Record करू का?")
t.c("हो करा, आणि WhatsApp वर पाठवा.")
approve(t, ["I-2"], 21300)
doc = slow_send(t)
t.c("अजून आलं नाही... मला निघायला हवं, गाडी कधी मिळेल?")
pending_opp(t)
t.a("गाडी आज संध्याकाळी 6 पर्यंत ready असेल, फक्त pads बदलून. Estimate पाठवत आहोत, थोड्या वेळात WhatsApp वर दिसेल.")
t.c("ठीक आहे, ठेवते.")
t.hangup()
t.res(doc, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.end("completed", ["disc replacement deferred"], {"job_cards.JC-7781.approved_total": 21300})
