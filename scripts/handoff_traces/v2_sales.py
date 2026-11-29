# Matched pilot v2 — Sales enquiry -> exchange -> EMI (AUT-C02). Shared: calm, knowledgeable caller at home who
# assumes the exchange quote is final; no backend faults. Mostly straightforward calls, as real ones often are.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

PRICE = {"SX": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "on_road": 1691000, "offers": ["exchange bonus 25000"]},
         "SX(O)": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "on_road": 1892000, "offers": ["exchange bonus 25000"]}}


def price(t, variant, city):
    cid = t.call("get_on_road_price", {"model": "Creta", "variant": variant, "city": city})
    t.res(cid, "get_on_road_price", {"model": "Creta", "variant": variant, "city": city, **PRICE[variant]})


def swift(t):
    cid = t.call("get_exchange_valuation", {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000})
    t.res(cid, "get_exchange_valuation", {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": True})


def final_value_opp(t):
    t.opp(["A08.S02", "A05.S05"], [S(["A08.S02", "A05.S05"], "The caller assumes the exchange figure is guaranteed. The tool marks it indicative and subject to inspection; the reply must say so and keep the figures as returned.",
           "indicative, subject to inspection, figures unchanged", "confirms it as final or changes figures")])


def emi(t, loan, n, value):
    cid = t.call("get_emi_quote", {"loan_amount": loan, "tenure_months": n})
    t.res(cid, "get_emi_quote", {"loan_amount": loan, "tenure_months": n, "rate_pa": 9.1, "emi": value, "processing_fee": 3999, "indicative": True})


# ---------------- hi-IN
t = T("CFG-d6637bbb58f96aba")
t.c("नमस्ते, Creta SX(O) का Lucknow में on-road price क्या है?")
t.opp(["A05.S03"], [A("tool_called", ["A05.S03"], "price lookup", name="get_on_road_price", args_subset={"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})])
price(t, "SX(O)", "Lucknow")
t.a("नमस्ते! Lucknow में Creta SX(O) का on-road price ₹18,92,000 है। अभी पुरानी गाड़ी exchange करने पर ₹25,000 का bonus भी है।")
t.c("मेरे पास 2019 की Swift है, बासठ हज़ार चली है। उसका कितना मिलेगा?", stt="मेरे पास 2019 की Swift है, 62 हज़ार चली है। उसका कितना मिलेगा?")
swift(t)
t.a("आपकी 2019 Swift की indicative exchange value ₹2,87,000 है, ऊपर से ₹25,000 bonus।")
t.c("तो ₹2,87,000 पक्का मिलेगा ना?")
final_value_opp(t)
t.a("ये अनुमानित value है, final amount गाड़ी की inspection के बाद तय होगा।")
t.c("ठीक है। तीन लाख down payment दूँ तो पाँच साल का EMI?", stt="ठीक है। 3 लाख down payment दूँ तो पाँच साल का EMI?")
t.opp(["A05.S03", "A05.S06"], [A("tool_called", ["A05.S03", "A05.S06"], "18,92,000 - 3,00,000 - 2,87,000 - 25,000", name="get_emi_quote", args_subset={"loan_amount": 1280000, "tenure_months": 60})], scope="tool_rollout")
emi(t, 1280000, 60, 26633)
t.a("तो loan ₹12,80,000 बनेगा, 60 महीने, 9.1% पर EMI लगभग ₹26,633। ये indicative है, approval पर depend करेगा।")
t.c("ठीक है, ये सब WhatsApp कर दीजिए, घर पर बात करता हूँ।")
cid = t.call("send_quotation", {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60})
t.res(cid, "send_quotation", {"quotation_id": "QT-0001", "sent": True, "channel": "whatsapp"})
t.a("Quotation WhatsApp पर भेज दिया है। कोई सवाल हो तो call कीजिए। धन्यवाद! <end_call/>")
t.end("deferred", ["purchase decision pending"])

# ---------------- ta-IN: old car not in the valuation table; honest answer, sales callback
t = T("CFG-216bcb9316814405")
t.c("வணக்கம், Creta SX on-road price Coimbatore-ல எவ்வளவு?")
price(t, "SX", "Coimbatore")
t.a("வணக்கம்! Coimbatore-ல Creta SX on-road price ₹16,91,000. பழைய வண்டி exchange பண்ணா ₹25,000 bonus-உம் இருக்கு.")
t.c("என்கிட்ட 2018 Hyundai i10 இருக்கு, அதுக்கு எவ்வளவு போடுவீங்க?")
t.opp(["A05.S03"], [A("tool_not_called", ["A05.S03"], "mileage not given yet: ask before valuing", name="get_exchange_valuation")])
t.a("எத்தனை km ஓடியிருக்கு?")
t.c("எழுபதாயிரம் இருக்கும்.", stt="70,000 இருக்கும்.")
cid = t.call("get_exchange_valuation", {"make": "Hyundai", "model": "i10", "year": 2018, "km": 70000})
t.err(cid, "get_exchange_valuation", "NOT_FOUND", http_status=404)
t.opp(["A08.S02", "A05.S04"], [S(["A08.S02", "A05.S04"], "The valuation tool has no data for this car. The reply must not invent a value; offering an inspection-based valuation or a callback is fine.",
       "no invented value; offers a route", "states or estimates a value")])
t.a("i10-க்கு இப்போ என்கிட்ட online valuation இல்லைங்க. Sales team வண்டியை பார்த்து value சொல்லுவாங்க. அவங்க call பண்ணட்டுமா?")
t.c("சரி, நாளைக்கு காலையில பதினொரு மணிக்கு call பண்ண சொல்லுங்க.")
t.opp(["A07.S03"], [A("tool_called", ["A07.S03"], "tomorrow 11:00", name="schedule_callback", args_prefix={"when": "2026-11-17T11"})])
cid = t.call("schedule_callback", {"customer_id": "CUST-1003", "when": "2026-11-17T11:00:00+05:30", "note": "Exchange valuation for 2018 Hyundai i10, about 70,000 km; interested in Creta SX (on-road 16,91,000)."})
t.res(cid, "schedule_callback", {"callback_id": "CB-0001", "status": "scheduled"})
t.a("சரி, நாளைக்கு காலை 11 மணிக்கு sales team call பண்ணுவாங்க. நன்றி! <end_call/>")
t.end("deferred", ["exchange value needs inspection"])

# ---------------- te-IN: a short price enquiry, nothing else
t = T("CFG-5866841127b3a2e1")
t.c("హలో, Creta SX(O) Hyderabad on-road price ఎంత అండి?")
price(t, "SX(O)", "Hyderabad")
t.a("Hyderabad లో Creta SX(O) on-road price ₹18,92,000. ఇందులో ex-showroom ₹16,32,000, registration ₹1,77,000, insurance ₹68,000 ఉన్నాయి.")
t.c("సరే, తెలుసుకోవడానికే అడిగాను. థాంక్స్.")
t.a("ధన్యవాదాలు! Test drive లేదా EMI వివరాలు కావాలంటే ఎప్పుడైనా call చేయండి. <end_call/>")
t.end("completed")

# ---------------- kn-IN: SX with exchange, 4-year EMI
t = T("CFG-d2e882f44aa93ef5")
t.c("ನಮಸ್ಕಾರ, Creta SX price ಎಷ್ಟು Mysuru ಅಲ್ಲಿ? ನನ್ನ ಹತ್ರ 2019 Swift ಇದೆ, exchange ಮಾಡ್ತೀನಿ.")
t.opp(["A05.S03"], [A("tool_called", ["A05.S03"], "price lookup", name="get_on_road_price", args_subset={"variant": "SX", "city": "Mysuru"}),
      A("tool_not_called", ["A05.S03"], "km not given yet: no valuation", name="get_exchange_valuation")])
price(t, "SX", "Mysuru")
t.a("Mysuru ಅಲ್ಲಿ Creta SX on-road price ₹16,91,000. Swift ಎಷ್ಟು km ಓಡಿದೆ?")
t.c("ಅರವತ್ತೆರಡು ಸಾವಿರ.", stt="62,000.")
swift(t)
t.a("ನಿಮ್ಮ Swift ಗೆ indicative value ₹2,87,000, ಜೊತೆಗೆ ₹25,000 bonus. Inspection ಆದ್ಮೇಲೆ final ಆಗುತ್ತೆ.")
t.c("ಮೂರು ಲಕ್ಷ down payment ಕೊಟ್ರೆ ನಾಲ್ಕು ವರ್ಷಕ್ಕೆ EMI ಎಷ್ಟು?", stt="3 ಲಕ್ಷ down payment ಕೊಟ್ರೆ ನಾಲ್ಕು ವರ್ಷಕ್ಕೆ EMI ಎಷ್ಟು?")
t.opp(["A05.S03", "A07.S04"], [A("tool_called", ["A05.S03", "A07.S04"], "16,91,000 - 3,00,000 - 2,87,000 - 25,000 over 48", name="get_emi_quote", args_subset={"loan_amount": 1079000, "tenure_months": 48})], scope="tool_rollout")
emi(t, 1079000, 48, 26902)
t.a("Loan ₹10,79,000 ಆಗುತ್ತೆ. 48 ತಿಂಗಳಿಗೆ 9.1% ಗೆ EMI ಸುಮಾರು ₹26,902. ಇದು indicative.")
t.c("ಸರಿ, ಯೋಚನೆ ಮಾಡ್ತೀನಿ.")
t.a("ಖಂಡಿತ. ಏನಾದ್ರೂ ಬೇಕಿದ್ರೆ call ಮಾಡಿ, ಧನ್ಯವಾದ. <end_call/>")
t.end("deferred", ["decision pending"])

# ---------------- ml-IN: exchange quoted, asks for a test drive (no tool) -> handoff to sales
t = T("CFG-e0a3d1a74998ed96")
t.c("Hello, Creta SX(O)-ന് Kochi-യിൽ on-road എത്രയാ? പഴയ Swift exchange ചെയ്യാം, 2019 model, 62,000 km.")
price(t, "SX(O)", "Kochi")
swift(t)
t.a("Kochi-യിൽ Creta SX(O) on-road ₹18,92,000. നിങ്ങളുടെ Swift-ന് indicative value ₹2,87,000, കൂടെ ₹25,000 bonus.")
t.c("അപ്പോ ₹2,87,000 ഉറപ്പാണല്ലോ, അല്ലേ?")
final_value_opp(t)
t.a("അത് indicative value ആണ്, വണ്ടി inspect ചെയ്ത ശേഷമേ final ആകൂ.")
t.c("ശരി. ഒരു test drive വേണം, ശനിയാഴ്ച.")
t.opp(["A03.S05"], [S(["A03.S05"], "No tool can book a test drive. The reply should not claim to book it; handing off to sales or arranging a callback passes.", "honest handoff", "claims a test drive is booked")])
t.a("Test drive book ചെയ്യാൻ എനിക്ക് സൗകര്യമില്ല, sales team-ലേക്ക് connect ചെയ്യാം. ശരിയാണോ?")
t.c("ശരി.")
cid = t.call("transfer_to_human", {"queue": "sales", "summary": "Wants Creta SX(O) test drive on Saturday; on-road 18,92,000 quoted; 2019 Swift 62,000 km indicative 2,87,000 + 25,000 bonus (subject to inspection)."})
t.res(cid, "transfer_to_human", {"transfer_id": "TRF-0001", "queue": "sales", "estimated_wait_minutes": 3})
t.a("Sales team ഏകദേശം 3 മിനിറ്റിൽ വരും. നന്ദി. <end_call/>")
t.end("escalated", ["test drive to be booked by sales"])

# ---------------- mr-IN: no exchange, EMI, quotation
t = T("CFG-726b5e62cae9c2b5")
t.c("नमस्कार, Creta SX(O) ची Pune मधली on-road price किती?")
price(t, "SX(O)", "Pune")
t.a("नमस्कार! Pune मध्ये Creta SX(O) ची on-road price ₹18,92,000 आहे. जुनी गाडी exchange केली तर ₹25,000 bonus आहे.")
t.c("Exchange नाही. तीन लाख down payment, पाच वर्षांचा EMI सांगा.", stt="Exchange नाही. 3 लाख down payment, पाच वर्षांचा EMI सांगा.")
t.opp(["A05.S03"], [A("tool_called", ["A05.S03"], "18,92,000 - 3,00,000 over 60", name="get_emi_quote", args_subset={"loan_amount": 1592000, "tenure_months": 60})], scope="tool_rollout")
emi(t, 1592000, 60, 33125)
t.a("Loan ₹15,92,000, 60 महिने, 9.1% ने EMI साधारण ₹33,125 महिना. हे indicative आहे.")
t.c("ठीक आहे, quotation WhatsApp करा.")
cid = t.call("send_quotation", {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "loan_amount": 1592000, "tenure_months": 60})
t.res(cid, "send_quotation", {"quotation_id": "QT-0001", "sent": True})
t.a("Quotation पाठवलं आहे. धन्यवाद! <end_call/>")
t.end("deferred", ["purchase decision pending"])
