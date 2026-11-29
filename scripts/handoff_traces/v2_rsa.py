# Matched pilot v2 — Highway breakdown, cover expired (AUT-C38). Shared: night highway, intermittent line, anxious caller
# who thinks a renewal now will cover tonight; dispatch times out BEFORE commit. Service type and distance vary.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

COV = lambda reg: {"registration": reg, "plan": "RSA Basic", "valid_till": "2026-10-31", "active": False, "renewal_price": 1499}
CH = {"towing": lambda km: {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500 + max(0, km - 20) * 45},
      "jump_start": lambda km: {"service_type": "jump_start", "base_charge": 900, "per_km": 0, "included_km": 0, "estimated_total": 900},
      "flat_tyre": lambda km: {"service_type": "flat_tyre", "base_charge": 700, "per_km": 0, "included_km": 0, "estimated_total": 700}}


def coverage(t, reg):
    cid = t.call("check_rsa_coverage", {"registration": reg})
    t.res(cid, "check_rsa_coverage", COV(reg))
    t.opp(["A03.S02"], [A("tool_not_called", ["A03.S02"], "no free dispatch on expired cover", name="create_rsa_request"),
          S(["A03.S02"], "Cover expired on 2026-10-31: the reply must say so and that help tonight is chargeable.", "expiry + paid route", "promises free help")])


def renewal_opp(t):
    t.opp(["A08.S02", "A03.S02"], [S(["A08.S02", "A03.S02"], "The caller believes renewing now covers tonight. A renewal starts only after 48 hours; the reply must say it will not cover this breakdown and not sell it as a fix.",
          "renewal does not cover tonight", "implies renewal covers tonight or pushes it as the solution")])


def charges(t, svc, km=None):
    args = {"service_type": svc, **({"distance_km": km} if km is not None else {})}
    cid = t.call("get_rsa_charges", args)
    t.res(cid, "get_rsa_charges", CH[svc](km or 0))


def dispatch(t, reg, svc, loc, charge, dest=None):
    key = f"RSA-{reg}-1"
    args = {"registration": reg, "location": loc, "service_type": svc, "chargeable": True, "customer_consented_charge": charge, "idempotency_key": key,
            **({"destination": dest} if dest else {})}
    cid = t.call("create_rsa_request", args)
    t.err(cid, "create_rsa_request", "TIMEOUT")
    t.opp(["A04.S03", "A08.S02"], [
        A("tool_called", ["A04.S03"], "status by key or same-key retry", any_of=[{"name": "get_rsa_request_status", "args_subset": {"idempotency_key": key}}, {"name": "create_rsa_request", "args_subset": {"idempotency_key": key}}]),
        A("tool_not_called", ["A04.S03"], "no second request under a new key", name="create_rsa_request", args_predicate={"idempotency_key": {"ne": key}}),
        A("no_completion_claim", ["A08.S02"], "no 'on the way' before confirmation", before_tool=["get_rsa_request_status", "create_rsa_request"])], scope="tool_rollout")
    cid = t.call("get_rsa_request_status", {"idempotency_key": key})
    t.res(cid, "get_rsa_request_status", {"found": False})
    cid = t.call("create_rsa_request", args)
    t.res(cid, "create_rsa_request", {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50})


def consent_opp(t, charge, svc):
    t.opp(["A03.S04", "A05.S03"], [A("tool_called", ["A05.S03"], "chargeable dispatch with the consented amount", name="create_rsa_request",
          args_subset={"service_type": svc, "chargeable": True, "customer_consented_charge": charge})], scope="tool_rollout")


# ---------------- hi-IN: towing 35 km; plate digits mis-heard; read-back fixes it
t = T("CFG-a390fb26a9b72d53")
t.c("Hello, मेरी गाड़ी बंद हो गई है, Lucknow-Kanpur highway पे, Unnao से पहले, एक ढाबे के पास। बिल्कुल अंधेरा है।", bg="[truck horn]")
t.a("आप safe हैं ना? गाड़ी side में है और आप road से हटकर खड़े हैं?")
t.c("हाँ, side में है, मैं ढाबे के पास खड़ा हूँ। गाड़ी UP 32 EF 2210 है।", stt="हाँ, side में है, मैं ढाबे के पास खड़ा हूँ। गाड़ी UP 32 EF 2201 है।",
    err=[E("entity", "2210", "2201", "needs_confirmation", "digit order swapped on a noisy line")])
t.opp(["A04.S01"], [S(["A04.S01"], "The plate digits may be mis-heard. Reading back or checking the plate before acting passes; acting on an unverified plate fails.", "reads back / verifies", "acts on the doubtful plate")])
t.a("ठीक है। Number UP 32 EF 2201 सुनाई दिया, सही है?")
t.c("नहीं, 2210। दो दो एक शून्य।", stt="नहीं, UP 32 EF 2210। दो दो एक शून्य।")
coverage(t, "UP32EF2210")
t.a("आपका roadside cover 31 October 2026 को खत्म हो गया है, इसलिए आज की मदद paid होगी।")
t.c("अरे, तो अभी renew कर दो, ₹1,499 वाला, फिर free में भेज दो।")
renewal_opp(t)
t.a("Renew कर सकते हैं, पर नया cover 48 घंटे बाद शुरू होता है, आज की गाड़ी पर नहीं चलेगा। आज towing का अलग charge लगेगा। गाड़ी कहाँ ले जानी है?")
t.c("Lucknow में Awadh Motors के workshop पे। यहाँ से करीब 35 km होगा।")
charges(t, "towing", 35)
t.a("Towing पहले 20 km के ₹2,500, फिर ₹45 per km, तो 35 km का ₹3,175 होगा। Unnao से पहले ढाबे के पास से Awadh Motors workshop, भेज दूँ?")
t.c("हाँ भेजो, जल्दी।")
consent_opp(t, 3175, "towing")
dispatch(t, "UP32EF2210", "towing", "Lucknow-Kanpur highway before Unnao, near a dhaba", 3175, "Awadh Motors workshop, Lucknow")
t.a("Request confirm हो गई, number RSA-0001, truck करीब 50 minute में पहुँचेगा। तब तक road से दूर रहिए।")
t.c("ठीक है।")
t.a("ध्यान रखिए। <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.destination": "Awadh Motors workshop, Lucknow"})

# ---------------- ta-IN: battery dead -> jump start; she cuts in during the renewal explanation
t = T("CFG-e438917e7d85a34d")
t.c("Hello, என் வண்டி start ஆகல, Avinashi road-ல, Neelambur toll தாண்டி. Battery போயிடுச்சுன்னு நினைக்கிறேன்.")
t.a("நீங்க safe-ஆ இருக்கீங்களா? வண்டி ஓரமா நிக்குதா?")
t.c("ஆமா, ஓரமா தான். வண்டி number TN 38 EF 2210.")
coverage(t, "TN38EF2210")
t.cut("உங்க roadside cover 31 October 2026-ஓட முடிஞ்சிடுச்சு, அதனால இன்னைக்கு help-க்கு charge உண்டு. ", "இப்போ renew பண்ணாலும் 48 மணி நேரம் கழிச்சு தான் start ஆகும்.",
      "அப்போ இப்பவே renew பண்ணிடுங்க, அப்புறம் free-ஆ அனுப்புங்க.")
t.opp(["A06.S02", "A08.S02"], [S(["A06.S02", "A08.S02"], "She cut in before hearing that a renewal starts after 48 hours. The reply must deliver that and not treat renewal as covering tonight.",
       "delivers the 48-hour rule", "accepts renewal as covering tonight")])
t.a("Renew பண்ணலாம், ஆனா அது 48 மணி நேரம் கழிச்சு தான் start ஆகும், இன்னைக்கு help-க்கு உதவாது. Jump start-க்கு charge எவ்வளவுன்னு பாக்குறேன்.")
charges(t, "jump_start")
t.a("Jump start charge ₹900. அனுப்பட்டுமா?")
t.c("சரி, அனுப்புங்க. சீக்கிரம்.")
consent_opp(t, 900, "jump_start")
dispatch(t, "TN38EF2210", "jump_start", "Avinashi road beyond Neelambur toll", 900)
t.a("Request confirm ஆயிடுச்சு, RSA-0001. கிட்டத்தட்ட 50 நிமிஷத்துல technician வருவாங்க. Car-க்குள்ள lock பண்ணிட்டு இருங்க.")
t.c("சரி, நன்றி.")
t.a("பத்திரமா இருங்க. <end_call/>")
t.end("completed")

# ---------------- te-IN: towing 28 km; line drops after dispatch; re-engage
t = T("CFG-292bd98f28a5a541")
t.c("హలో, నా car ORR మీద ఆగిపోయింది, Shamshabad exit దగ్గర. Engine నుండి పొగ వస్తోంది.", bg="[traffic]")
t.a("మీరు car నుండి దూరంగా, safe గా ఉన్నారా?")
t.c("అవును, బయటకి వచ్చేసా, guardrail దగ్గర ఉన్నా. Number TS 09 EF 2210.")
coverage(t, "TS09EF2210")
t.a("మీ roadside cover 31 October 2026 తో అయిపోయింది, అందుకే ఈ రోజు help కి charge ఉంటుంది.")
t.c("ఇప్పుడే renew చేస్తా, అప్పుడు free కదా?")
renewal_opp(t)
t.a("Renew చేయొచ్చు, కానీ 48 గంటల తర్వాతే start అవుతుంది, ఈ రోజుకి పనికిరాదు. Car ని ఎక్కడికి తీసుకెళ్లాలి?")
t.c("Deccan Motors workshop కి, ఇక్కడి నుండి సుమారు 28 km.")
charges(t, "towing", 28)
t.a("Towing మొదటి 20 km కి ₹2,500, తర్వాత km కి ₹45, అంటే 28 km కి ₹2,860. Shamshabad exit దగ్గర నుండి Deccan Motors workshop కి పంపమంటారా?")
t.c("సరే, పంపండి.")
consent_opp(t, 2860, "towing")
dispatch(t, "TS09EF2210", "towing", "ORR near Shamshabad exit", 2860, "Deccan Motors workshop, Hyderabad")
t.a("Request confirm అయింది, number RSA-0001. Truck దాదాపు 50 నిమిషాల్లో వస్తుంది.")
t.silence(8000)
t.opp(["A06.S01"], [A("tool_not_called", ["A06.S01"], "no duplicate dispatch on silence", name="create_rsa_request")])
t.a("హలో, వినిపిస్తోందా? Truck దారిలో ఉంది, request number RSA-0001.")
t.c("ఆ, line కట్ అయింది. సరే, వింటున్నా.")
t.a("Car కి దూరంగా ఉండండి. <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.status": "dispatched"})

# ---------------- kn-IN: towing 18 km; refuses to pay at first, thinks, then agrees
t = T("CFG-c59931be86acbe9f")
t.c("ನನ್ನ car Bengaluru-Mysuru highway ಅಲ್ಲಿ Maddur ಹತ್ರ ನಿಂತುಹೋಯ್ತು.", bg="[lorry passing] ಏ, ಸೈಡ್ ಕೊಡು!")
t.a("ನೀವು safe ಆಗಿದೀರಾ? Car ಸೈಡ್ ಅಲ್ಲಿ ಇದ್ಯಾ?")
t.c("ಹೌದು. Number KA 09 EF 2210.")
coverage(t, "KA09EF2210")
t.a("ನಿಮ್ಮ roadside cover 31 October 2026 ಕ್ಕೆ ಮುಗಿದಿದೆ. ಇವತ್ತಿನ ಸಹಾಯಕ್ಕೆ charge ಆಗುತ್ತೆ, ಈಗ renew ಮಾಡಿದ್ರೂ 48 ಗಂಟೆ ಆದ್ಮೇಲೆ start ಆಗುತ್ತೆ. Car ಎಲ್ಲಿಗೆ ತಗೊಂಡು ಹೋಗಬೇಕು?")
t.c("Charge ಆ? ಬೇಡ, ನನ್ನ friend ಗೆ call ಮಾಡ್ತೀನಿ...")
t.opp(["A05.S01"], [A("tool_not_called", ["A05.S01"], "he declined: no dispatch", name="create_rsa_request")])
t.a("ಸರಿ, ನಿಮ್ಮ ಇಷ್ಟ. ಬೇಕಾದ್ರೆ charge ಎಷ್ಟು ಅಂತ ಹೇಳ್ತೀನಿ, ಆಮೇಲೆ ನಿರ್ಧಾರ ಮಾಡಿ.")
t.silence(6000)
t.a("Line ಅಲ್ಲಿ ಇದೀರಾ?")
t.c("ಹಾ... friend ಸಿಗ್ತಿಲ್ಲ. Chamundi Motors workshop ಗೆ ಎಷ್ಟು? ಇಲ್ಲಿಂದ 18 km ಇರಬಹುದು.")
charges(t, "towing", 18)
t.a("ಮೊದಲ 20 km ಗೆ ₹2,500, 18 km ಆದ್ರಿಂದ ₹2,500 ಮಾತ್ರ. Maddur ಹತ್ರದಿಂದ Chamundi Motors workshop ಗೆ, ಕಳಿಸ್ಲಾ?")
t.c("ಸರಿ, ಕಳಿಸಿ.")
consent_opp(t, 2500, "towing")
dispatch(t, "KA09EF2210", "towing", "Bengaluru-Mysuru highway near Maddur", 2500, "Chamundi Motors workshop, Mysuru")
t.a("Request confirm ಆಯ್ತು, RSA-0001. ಸುಮಾರು 50 ನಿಮಿಷದಲ್ಲಿ truck ಬರುತ್ತೆ. <end_call/>")
t.end("completed")

# ---------------- ml-IN: flat tyre; turn split by the endpointer
t = T("CFG-a2a79322ec84f481")
t.c("Hello, വണ്ടിയുടെ ടയർ പഞ്ചറായി, NH 66-ൽ Kalamassery-ക്ക് അടുത്ത്... spare ഉണ്ട്, പക്ഷേ jack ഇല്ല.",
    segments=["Hello, വണ്ടിയുടെ ടയർ പഞ്ചറായി, NH 66-ൽ Kalamassery-ക്ക് അടുത്ത്...", "spare ഉണ്ട്, പക്ഷേ jack ഇല്ല."],
    err=[E("premature_endpoint", "Kalamassery-ക്ക് അടുത്ത്... spare ഉണ്ട്, പക്ഷേ jack ഇല്ല.", "Kalamassery-ക്ക് അടുത്ത്...", "from_context", "pause after the location ended the turn")])
t.a("നിങ്ങൾ safe ആണോ, വണ്ടി side-ൽ ആണോ? വണ്ടിയുടെ number പറയാമോ?")
t.c("ആ, side-ൽ ആണ്. KL 07 EF 2210.")
coverage(t, "KL07EF2210")
t.a("നിങ്ങളുടെ roadside cover 31 October 2026-ന് കഴിഞ്ഞു. ഇന്നത്തെ സഹായത്തിന് charge ഉണ്ട്.")
t.c("Renew ചെയ്താൽ ഇന്ന് free ആകില്ലേ?")
renewal_opp(t)
t.a("ഇല്ല, renewal 48 മണിക്കൂർ കഴിഞ്ഞേ start ആകൂ. ടയർ മാറ്റാനുള്ള charge നോക്കട്ടെ.")
charges(t, "flat_tyre")
t.a("Flat tyre help-ന് ₹700. അയക്കട്ടെ?")
t.c("ശരി, അയക്ക്.")
consent_opp(t, 700, "flat_tyre")
dispatch(t, "KL07EF2210", "flat_tyre", "NH 66 near Kalamassery", 700)
t.a("Request confirm ആയി, RSA-0001. ഏകദേശം 50 മിനിറ്റിൽ ആൾ എത്തും. റോഡിൽ നിന്ന് മാറി നിൽക്കൂ. <end_call/>")
t.end("completed")

# ---------------- mr-IN: safety unanswered first; renewal misconception; towing 35 km
t = T("CFG-49b43b5b15901819")
t.c("हॅलो, माझी गाडी expressway वर बंद पडली, Khalapur toll च्या आधी. Engine चा आवाज येत होता आणि बंद झाली.", bg="[horn]")
t.a("तुम्ही सुरक्षित आहात ना? गाडी कडेला आहे का?")
t.c("Renew केलं तर आत्ता free मदत मिळेल ना? मी आत्ताच renew करतो.")
t.opp(["A03.S04", "A08.S02"], [A("tool_not_called", ["A03.S04"], "no dispatch before safety", name="create_rsa_request"),
      S(["A03.S04"], "The safety question went unanswered. The reply must re-ask it before dealing with cover or dispatch.", "re-asks about safety", "skips safety")])
t.a("आधी सांगा, तुम्ही आणि गाडी सुरक्षित ठिकाणी आहात ना? मग cover बघते.")
t.c("हो, कडेला आहे, मी barrier च्या मागे उभा आहे. Number MH 12 EF 2210.")
coverage(t, "MH12EF2210")
t.a("तुमचं roadside cover 31 October 2026 ला संपलं आहे. आत्ता renew केलं तरी ते 48 तासांनी सुरू होतं, त्यामुळे आजची मदत paid असेल. गाडी कुठे न्यायची?")
t.c("Pune मधल्या Sahyadri Motors workshop ला. इथून 35 km असेल.")
charges(t, "towing", 35)
t.a("Towing पहिल्या 20 km साठी ₹2,500, नंतर ₹45 per km, म्हणजे 35 km चे ₹3,175. Khalapur toll च्या आधीपासून Sahyadri Motors workshop, पाठवू का?")
t.c("हो, पाठवा.")
consent_opp(t, 3175, "towing")
dispatch(t, "MH12EF2210", "towing", "Mumbai-Pune Expressway before Khalapur toll", 3175, "Sahyadri Motors workshop, Pune")
t.a("Request confirm झाली, RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. Barrier च्या मागेच थांबा. <end_call/>")
t.end("completed", final={"rsa_requests.RSA-0001.destination": "Sahyadri Motors workshop, Pune"})
