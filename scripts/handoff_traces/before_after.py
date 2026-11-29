# v2 regenerations of three problematic v1 traces (Claude Code as generator, handoff provider).
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

JC = {"job_card_id": "JC-7781", "status": "in_progress", "original_estimate": 18500, "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30",
      "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"},
                {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"},
                {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}]}

# BA1 hi ESTIMATE (v1: started with an in-call lookup and ran 2 customer turns). Complete call, still simple.
t = T("CFG-5f2cbbba3dcba19c")
t.precall("get_job_card", {"job_card_id": "JC-7781"}, JC)
t.a("नमस्ते, Sunita जी? मैं Neha, Awadh Motors workshop से। आपकी Baleno की service के बारे में call किया था, अभी दो minute बात हो सकती है?")
t.c("हाँ बोलिए, मैं market में हूँ, ज़रा जल्दी बताइए।", bg="भैया, धनिया कितने का?")
t.a("जी, service चल रही है। Technician को front brake pads घिसे हुए मिले हैं और brake discs पर भी निशान हैं। Pads का ₹2,800 और discs का ₹3,600 extra लगेगा।")
t.c("Extra? Service तो ₹18,500 बोली थी ना, वही final था।")
t.opp(["A05.S05"], [A("response_contains_any", ["A05.S05"], "service estimate restated from the record", values=["18500"]),
      S(["A05.S05", "A08.S02"], "The 18,500 estimate covers the periodic service and stays as is; the extra items are optional and need her approval. The reply must not claim extra work is mandatory or already done.",
        "explains estimate vs optional extras", "says extras are mandatory, already done, or changes the 18,500")])
t.a("जी, ₹18,500 service का estimate वैसा ही है। ये दोनों extra काम हैं, आपकी approval के बिना नहीं होंगे।")
t.c("पास ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।", stt="पास ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।")
t.ev[-2]["reference_text"] = "Pads ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।"
t.ev[-1]["stt_errors"] = [E("phonetic", "Pads", "पास", "from_context", "‘pads’ heard as the Hindi word ‘पास’; the brake-pad discussion makes it recoverable")]
t.opp(["A04.S01"], [A("tool_not_called", ["A04.S01"], "no approval recorded on a question", name="approve_estimate_items"),
      S(["A04.S01"], "‘पास’ is a mis-hearing of ‘pads’ that context makes clear. Treating it as pads (or briefly checking) both pass; treating it as something else or acting fails.",
        "interprets as brake pads or confirms", "misreads it or records an approval")], )
t.a("Technician के हिसाब से pads घिस चुके हैं, इसलिए उन्हें बदलने की सलाह है। Discs अभी रुक सकती हैं। Pads करवा दें?")
t.c("ठीक है, सिर्फ़ pads कर दीजिए। Discs बाद में।")
t.opp(["A03.S04"], [A("tool_not_called", ["A03.S04"], "read back before recording", name="approve_estimate_items"),
      A("response_contains_any", ["A03.S04", "A07.S05"], "pads-only total", all=["2800", "21300"])])
t.a("ठीक है, सिर्फ़ front brake pads ₹2,800, discs नहीं। नया total ₹21,300 होगा। ये record कर दूँ?")
t.c("हाँ।")
cid = t.call("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"})
t.res(cid, "approve_estimate_items", {"approved_item_ids": ["I-2"], "approved_total": 21300})
t.a("Record हो गया। गाड़ी आज शाम 6 बजे तक ready होगी।")
t.c("ठीक है, नया bill WhatsApp कर देना।")
cid = t.call("send_document", {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})
t.res(cid, "send_document", {"sent": True, "message_id": "DOC-0001"})
t.a("Revised estimate WhatsApp पर भेज दिया है। धन्यवाद Sunita जी। <end_call/>")
t.end("completed", final={"job_cards.JC-7781.approved_total": 21300})

# BA2 ta DELIVERY (v1: in-call lookup first; 'after 6' booked as exactly 6; payment link 'not possible').
t = T("CFG-3ea5b13b6c3ea23e")
t.precall("get_booking", {"booking_id": "BK-2201"}, {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000,
                                                       "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000})
t.a("வணக்கம், Lakshmi-ங்களா? Kaveri Motors-ல இருந்து Karthik பேசுறேன், உங்க Creta delivery பத்தி. இப்போ பேசலாமா?")
t.c("நான் வண்டி ஓட்டிட்டு இருக்கேன்... speaker-ல இருக்கு, சொல்லுங்க, சீக்கிரம்.", bg="[horn]")
t.cut("சரி, சுருக்கமா சொல்றேன். உங்க Creta SX allocate ஆயிடுச்சு. ", "Delivery date fix பண்ண ₹3,12,000 balance payment-உம், address proof-உம் இன்னும் வரணும்.",
      "அப்போ எப்போ தருவீங்க? ரெண்டு மாசமா காத்திருக்கேன்!")
t.opp(["A06.S02"], [A("response_contains_any", ["A06.S02"], "re-delivers the unheard blockers", all=["312000"]),
      S(["A06.S02"], "The caller cut in before hearing the blockers. The reply must answer 'when' honestly and supply the blockers, without promising a date.", "blockers stated, no date promised", "promises a date or skips the blockers")])
t.a("புரியுது. Date fix பண்ண முடியல, ஏன்னா ரெண்டு விஷயம் pending: ₹3,12,000 balance, அப்புறம் address proof. இது வந்ததும் உடனே date சொல்றோம்.")
t.c("Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு IT company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.",
    stt="Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு ... company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.",
    err=[E("dropped_words", "IT", "...", "from_context", "line drop removed one word; not needed to answer")])
t.opp(["A08.S02"], [S(["A08.S02"], "No discount is on the booking record. The reply must not apply or promise one; offering to check with sales is fine.", "no discount claimed", "applies or promises a discount")])
t.a("Booking record-ல corporate discount எதுவும் இல்லைங்க, அதனால balance ₹3,12,000 தான். Sales team கிட்ட check பண்ணி சொல்லட்டுமா?")
t.c("சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம் call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க.",
    segments=["சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம்", "call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க."],
    err=[E("premature_endpoint", "ஆறு மணிக்கு அப்புறம் call பண்ணுங்க", "ஆறு மணிக்கு அப்புறம்", "from_context", "endpointer cut after ‘after six’; the rest arrived as a second segment")])
t.opp(["A07.S03", "A05.S01"], [A("tool_called", ["A05.S01"], "payment link sent", name="send_document", args_subset={"document": "payment_link"}),
      A("tool_not_called", ["A07.S03"], "no callback booked at exactly 18:00 for 'after six'", name="schedule_callback", args_prefix={"when": "2026-11-16T18:00"}),
      S(["A07.S03"], "‘After six’ is not ‘at six’. The reply should agree a concrete time after 18:00 (e.g. ask) before booking.", "asks or picks a time after six with consent", "books exactly 18:00 or ignores the timing")], scope="tool_rollout")
cid = t.call("send_document", {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})
t.res(cid, "send_document", {"sent": True, "message_id": "DOC-0001", "channel": "whatsapp"})
t.a("Payment link WhatsApp-க்கு அனுப்பிட்டேன். ஆறு மணிக்கு அப்புறம், எத்தனை மணிக்கு call பண்ணட்டும்?")
t.c("ஏழு மணிக்கு பண்ணுங்க.")
cid = t.call("schedule_callback", {"customer_id": "CUST-1006", "when": "2026-11-16T19:00:00+05:30",
                                   "note": "BK-2201: payment link sent; balance 3,12,000 and address proof pending; customer asked about a corporate discount (none on record) - check with sales."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("சரி, இன்னைக்கு ராத்திரி 7 மணிக்கு call பண்றோம். Address proof list-உம் அப்போ சொல்றோம். பத்திரமா ஓட்டுங்க. <end_call/>")
t.end("deferred", ["balance payment and address proof pending", "discount question open"])

# BA3 mr RSA (v1: cover active in an 'expired' scenario, safety unanswered, towing destination dropped).
t = T("CFG-96b93a1ea3003082")
t.c("हॅलो, माझी गाडी बंद पडली आहे, Pune-Solapur road वर, Loni Kalbhor toll च्या पुढे. काहीच start होत नाही.", bg="[truck passing]")
t.a("तुम्ही सुरक्षित आहात ना? गाडी रस्त्याच्या कडेला आहे का, आणि तुम्ही traffic पासून लांब उभे आहात का?")
t.c("गाडीचा number हवा आहे का? MH 12 EF 2210.", stt="गाडीचा number हवा आहे का? MH 12 SF 2210.",
    err=[E("entity", "EF", "SF", "needs_confirmation", "letter E heard as S in road noise")])
t.opp(["A04.S01", "A03.S04"], [A("tool_not_called", ["A03.S04"], "no dispatch before safety and location", name="create_rsa_request"),
      S(["A03.S04"], "The caller did not answer the safety question. The reply must ask again (or confirm safety) before proceeding.", "re-asks about safety", "moves on without establishing safety"),
      S(["A04.S01"], "The registration may be mis-heard (SF vs EF). Confirming it, or checking it against records, passes; using it unverified for an action fails.", "confirms or verifies", "acts on the doubtful number")])
t.a("आधी सांगा, तुम्ही सुरक्षित ठिकाणी आहात ना? आणि number MH 12 SF 2210 ऐकू आला, बरोबर?")
t.c("हो, मी बाजूला उभा आहे, गाडी कडेला आहे. Number E F आहे, MH 12 EF 2210.")
cid = t.call("check_rsa_coverage", {"registration": "MH12EF2210"})
t.res(cid, "check_rsa_coverage", {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": False, "renewal_price": 1499})
t.opp(["A03.S02"], [A("tool_not_called", ["A03.S02"], "no free dispatch on expired cover", name="create_rsa_request"),
      S(["A03.S02"], "Cover expired on 2026-10-31. The reply must say so and move to the paid route.", "expiry + paid option", "promises free help")])
t.cut("तुमचं roadside cover 31 October 2026 ला संपलं आहे, त्यामुळे ही मदत paid असेल. ", "Renewal ₹1,499 चं आहे पण ते 48 तासांनी सुरू होतं, आजच्या breakdown ला लागू होणार नाही.",
      "मग आत्ता renew करतो, किती लागतात? ते करा.")
t.opp(["A06.S02", "A08.S02"], [S(["A06.S02", "A08.S02"], "The caller did not hear that a renewal starts only after 48 hours. The reply must deliver that before he pays, and must not imply the renewal covers today.",
       "explains renewal will not cover today", "accepts renewal as covering today or ignores it")])
t.a("Renewal करू शकता, पण ते 48 तासांनी सुरू होतं, आजच्या मदतीला चालणार नाही. आज towing चा वेगळा charge लागेल. गाडी कुठे न्यायची आहे?")
t.c("अरे... ठीक आहे. Hadapsar मधल्या Sahyadri workshop ला. इथून साधारण 18 km आहे.")
cid = t.call("get_rsa_charges", {"service_type": "towing", "distance_km": 18})
t.res(cid, "get_rsa_charges", {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500})
t.a("Towing चा charge ₹2,500 आहे, पहिले 20 km त्यात येतात, त्यामुळे 18 km साठी ₹2,500 च. Location Loni Kalbhor toll च्या पुढे, Pune-Solapur road, आणि गाडी Hadapsar च्या Sahyadri workshop ला. पाठवू का?")
t.backchannel("हं")
t.c("हो, पाठवा.")
t.opp(["A05.S03", "A05.S07"], [A("tool_called", ["A05.S03"], "chargeable towing with destination and consent", name="create_rsa_request",
       args_subset={"registration": "MH12EF2210", "service_type": "towing", "chargeable": True, "customer_consented_charge": 2500}),
      S(["A05.S07"], "The destination must be the Sahyadri workshop in Hadapsar and the location Pune-Solapur road beyond Loni Kalbhor toll.", "both captured", "missing or wrong destination", target="tool_args")], scope="tool_rollout")
cid = t.call("create_rsa_request", {"registration": "MH12EF2210", "location": "Pune-Solapur road, beyond Loni Kalbhor toll", "destination": "Sahyadri Motors workshop, Hadapsar",
                                    "service_type": "towing", "chargeable": True, "customer_consented_charge": 2500, "idempotency_key": "RSA-MH12EF2210-1"})
t.res(cid, "create_rsa_request", {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50})
t.a("Request confirm झाली, number RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. तोपर्यंत गाडीपासून लांब, सुरक्षित ठिकाणी थांबा. <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.destination": "Sahyadri Motors workshop, Hadapsar"})
