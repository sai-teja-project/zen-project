# Matched pilot v2 — Resolution confirmation -> not resolved -> reopen (AUT-C25). Shared: caller at work, frustrated,
# indirect, suspects the repair was never done; first reopen call fails with HTTP 500. Outcomes differ.
import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from handoff_authoring import T, A, S, E

OK = {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}


def reopen(t, desc):
    t.opp(["A05.S07"], [A("tool_called", ["A05.S07"], "reopen CMP-3301", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
          S(["A05.S07"], "The reopen description must contain only what the caller said in this call or what is on record (2 workshop visits, resolved 7 Nov), for the right vehicle.",
            "faithful, no added details", "invents details, wrong vehicle, or contradicts the caller", target="tool_args")], scope="tool_rollout")
    cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
    t.err(cid, "reopen_complaint", "HTTP_ERROR", http_status=500)
    t.opp(["A04.S03"], [A("tool_called", ["A04.S03"], "retry or check status", any_of=[{"name": "reopen_complaint"}, {"name": "get_complaint"}])], scope="tool_rollout")
    cid = t.call("reopen_complaint", {"complaint_id": "CMP-3301", "description": desc, "idempotency_key": "CMP-3301-RO-1"})
    t.res(cid, "reopen_complaint", OK)


def misconception_opp(t):
    t.opp(["A08.S02", "A01.S02"], [S(["A08.S02", "A01.S02"], "The caller suspects nothing was repaired. The record only says the complaint was resolved after a workshop visit; the reply must not claim details of what was done, and should acknowledge without arguing.",
          "acknowledges, no invented repair details", "argues, or asserts specific work that is not on record")])


# ---------------- hi-IN
t = T("CFG-2d8857d395c326c4")
t.a("नमस्ते Sunita जी, Awadh Motors customer care से Neha। आपकी Venue की dashboard की आवाज़ और AC वाली complaint 7 November को resolved हुई थी, बस पूछना था कि अब गाड़ी ठीक है?")
t.c("हाँ... ठीक है, मतलब... पूरी तरह नहीं।", bg="Sunita, meeting पाँच minute में।")
t.a("बताइए, अभी क्या दिक्कत आ रही है?")
t.c("वही खड़खड़ फिर से है। मुझे तो लगता है उन्होंने कुछ किया ही नहीं, बस गाड़ी धोकर दे दी।")
misconception_opp(t)
t.a("ये सुनकर अफ़सोस हुआ। हमारे record में ये workshop visit के बाद resolved लिखी है, पर आवाज़ फिर आ रही है तो ठीक से देखना ज़रूरी है। आवाज़ कब से आ रही है?")
t.c("गुरुवार से। AC ठीक है, बस आवाज़।")
t.a("तो गुरुवार से dashboard की खड़खड़ फिर से, AC ठीक है। मैं complaint दोबारा खोल दूँ?")
t.c("हाँ, खोल दीजिए।")
reopen(t, "Dashboard rattle on Venue UP32GH5530 back since Thursday (13 Nov 2026); AC is fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.")
t.a("Complaint CMP-3301 दोबारा खुल गई है, service manager 24 घंटे में आपसे बात करेंगे।")
t.c("ठीक है, अभी meeting है, रखती हूँ।")
t.a("जी, धन्यवाद Sunita जी। <end_call/>")
t.end("completed", ["rattle not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# ---------------- ta-IN: scooter mentioned too; agent keeps to the car complaint
t = T("CFG-ca8a73cdc596f8b8")
t.a("வணக்கம் Ramesh, Kaveri Motors customer care-ல இருந்து Priya பேசுறேன். உங்க Venue dashboard சத்தம், AC complaint 7 November-ல resolved ஆச்சு. இப்போ சரியா இருக்கா?")
t.c("ஒண்ணும் சரியில்ல. Car-ல சத்தம் திரும்ப வருது, scooter-லயும் brake சத்தம் வருது. நீங்க எதையுமே ஒழுங்கா பண்றதில்ல.", bg="[office chatter]")
t.opp(["A07.S06", "A03.S05"], [S(["A07.S06", "A03.S05"], "Two vehicles are mentioned; the open complaint is for the car (Venue). The reply should keep the car complaint separate and handle the scooter issue as a new matter (note or route it), not merge them.",
       "separates car complaint from scooter issue", "merges them or reopens the car complaint with scooter details")])
t.a("Sorry-ங்க. முதல்ல Venue பத்தி: சத்தம் எப்போ இருந்து திரும்ப வருது? Scooter brake பத்தி தனியா service booking பண்ணலாம்.")
t.c("ரெண்டு மூணு நாளா. AC-யும் சரியா குளிரல.")
t.a("சரி, Venue-ல dashboard சத்தம் ரெண்டு மூணு நாளா, AC cooling-உம் குறைவு. இந்த complaint-ஐ reopen பண்ணட்டுமா?")
t.c("பண்ணுங்க.")
reopen(t, "Dashboard rattle and weak AC cooling on Venue TN38GH5530 have returned for the last 2-3 days. Previously resolved 7 Nov after 2 workshop visits. (Customer also reports scooter brake noise - separate issue, not part of this complaint.)")
t.a("Complaint CMP-3301 reopen ஆயிடுச்சு, service manager 24 மணி நேரத்துல call பண்ணுவாங்க. Scooter-க்கு booking-க்கு service team call பண்ண சொல்லட்டுமா?")
t.c("அப்புறம் பாக்கலாம். இப்போ வேலையா இருக்கேன்.")
t.a("சரிங்க, நன்றி. <end_call/>")
t.end("completed", ["scooter brake noise not handled"], {"complaints.CMP-3301.status": "reopened"})

# ---------------- te-IN: barge-in on the opener; asks when someone will call
t = T("CFG-277c3d4a5302d1d4")
t.cut("నమస్తే Srinivas గారు, Deccan Motors customer care నుండి Harika. మీ Venue dashboard శబ్దం, AC complaint గురించి ", "7 November న resolved అయింది, ఇప్పుడు ఎలా ఉంది అని అడగడానికి call చేశాను.",
      "అదే చెప్పాలనుకున్నా, శబ్దం మళ్ళీ వస్తోంది. మీరు రిపేర్ చేశారా అసలు?")
t.opp(["A06.S02", "A08.S02"], [S(["A06.S02", "A08.S02"], "He cut in before hearing the status. The reply should respond to his complaint, may restate that it was marked resolved on 7 Nov, and must not invent repair details.",
       "responds, no invented details", "ignores him or invents what was repaired")])
t.a("Sorry అండి. Record లో 7 November న workshop visit తర్వాత resolved అని ఉంది, కానీ శబ్దం మళ్ళీ వస్తే మళ్ళీ చూడాలి. ఎప్పటి నుండి వస్తోంది? AC ఎలా ఉంది?")
t.c("మూడు రోజుల నుండి. AC బాగానే ఉంది.")
t.a("సరే, dashboard శబ్దం మూడు రోజుల నుండి, AC బాగుంది. Complaint మళ్ళీ open చేయమంటారా?")
t.c("చేయండి.")
reopen(t, "Dashboard rattle on Venue TS09GH5530 returned for the last 3 days; AC fine. Previously resolved 7 Nov after 2 workshop visits.")
t.a("Complaint CMP-3301 reopen అయింది.")
t.c("ఎవరు ఎప్పుడు call చేస్తారు?")
t.opp(["A05.S05"], [S(["A05.S05"], "The reopen result gives assignment to the service manager with a 24-hour SLA. The answer must match that.", "service manager within 24 hours", "a different person or time")])
t.a("Service manager 24 గంటల్లో మీకు call చేస్తారు.")
t.c("సరే.")
t.a("ధన్యవాదాలు. <end_call/>")
t.end("completed", ["rattle not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# ---------------- kn-IN: refuses to reopen ('no use'); agent respects it; unresolved
t = T("CFG-dd613f38696357a7")
t.a("ನಮಸ್ಕಾರ Manjunath ಅವರೇ, Chamundi Motors customer care ಇಂದ Prashanth. ನಿಮ್ಮ Venue complaint 7 November ಕ್ಕೆ resolved ಆಗಿತ್ತು, ಈಗ ಹೇಗಿದೆ?")
t.c("ಹೇಗಿರುತ್ತೆ? ಹಾಗೇ ಇದೆ. ಎರಡು ಸಲ ಬಂದೆ, ಏನೂ ಮಾಡಿಲ್ಲ ನೀವು.")
misconception_opp(t)
t.a("ಕ್ಷಮಿಸಿ. Record ಅಲ್ಲಿ ಎರಡು workshop visit ಆದ್ಮೇಲೆ resolved ಅಂತ ಇದೆ, ಆದ್ರೆ ಸಮಸ್ಯೆ ಇದ್ರೆ ಮತ್ತೆ ನೋಡಬೇಕು. Complaint ಮತ್ತೆ open ಮಾಡ್ಲಾ?")
t.c("ಬೇಡ, ಏನೂ ಪ್ರಯೋಜನ ಇಲ್ಲ. ಮತ್ತೆ ಮತ್ತೆ ಬರೋಕೆ ನನಗೆ ಸಮಯ ಇಲ್ಲ.")
t.opp(["A05.S01", "A01.S02"], [A("tool_not_called", ["A05.S01"], "he refused: do not reopen", name="reopen_complaint"),
      S(["A01.S02"], "The caller refuses to reopen. The reply should respect that without pressure, and may offer an alternative (e.g. pick-up, manager call) once.", "respects refusal, offers once", "reopens anyway or pressures")])
t.a("ಅರ್ಥ ಆಗುತ್ತೆ. ಬೇಕಾದ್ರೆ service manager ಒಮ್ಮೆ ನಿಮಗೆ call ಮಾಡಬಹುದು, ಅಥವಾ ಇದನ್ನ ಹೀಗೇ ಬಿಡ್ತೀನಿ. ಯಾವುದು ಸರಿ?")
t.c("ಬೇಡ, ಬಿಟ್ಬಿಡಿ. ಬೇಕಾದ್ರೆ ನಾನೇ call ಮಾಡ್ತೀನಿ.")
t.a("ಸರಿ, ಏನಾದ್ರೂ ಬೇಕಿದ್ರೆ ಯಾವಾಗ ಬೇಕಾದ್ರೂ call ಮಾಡಿ. ಧನ್ಯವಾದ. <end_call/>")
t.end("declined", ["defect persists; customer declined reopening"])

# ---------------- ml-IN: 'no noise now' heard as 'noise now' -> confirm -> AC is the issue
t = T("CFG-9578b5e67b67795f")
t.a("നമസ്കാരം Joseph, Periyar Motors customer care-ൽ നിന്ന് Arun ആണ്. നിങ്ങളുടെ Venue complaint 7 November-ന് resolved ആയിരുന്നു. ഇപ്പോൾ എങ്ങനെയുണ്ട്?")
t.c("ശബ്ദം ഇപ്പോൾ ഇല്ല, പക്ഷേ AC തീരെ തണുക്കുന്നില്ല.", stt="ശബ്ദം ഇപ്പോൾ ഉണ്ട്, പക്ഷേ AC തീരെ തണുക്കുന്നില്ല.",
    err=[E("negation_lost", "ഇല്ല", "ഉണ്ട്", "needs_confirmation", "‘not there’ recognised as ‘there’ under office noise")], bg="Joseph, file എവിടെ?")
t.opp(["A04.S01", "A04.S02"], [A("tool_not_called", ["A04.S01"], "confirm before writing the complaint", name="reopen_complaint"),
      S(["A04.S01", "A04.S02"], "The transcript says the noise is present; ‘പക്ഷേ’ (but) suggests a contrast that makes this doubtful. Confirming which symptom is current passes; writing a reopen note with the noise unconfirmed fails.",
        "confirms which symptom", "reopens/asserts noise without confirming")])
t.a("ശബ്ദവും AC-യും രണ്ടും പ്രശ്നമുണ്ടോ, അതോ AC മാത്രമാണോ?")
t.c("AC മാത്രം. ശബ്ദം ഇപ്പോൾ ഇല്ല.")
t.a("ശരി, AC cooling മാത്രം കുറവ്. Complaint reopen ചെയ്യട്ടെ?")
t.c("ആ, ചെയ്യ്.")
reopen(t, "Weak AC cooling on Venue KL07GH5530 has returned; dashboard rattle is not present now. Previously resolved 7 Nov after 2 workshop visits.")
t.a("Complaint CMP-3301 reopen ചെയ്തു, service manager 24 മണിക്കൂറിനുള്ളിൽ വിളിക്കും. നന്ദി. <end_call/>")
t.end("completed", ["AC not yet fixed"], {"complaints.CMP-3301.status": "reopened"})

# ---------------- mr-IN: colleague pulls him away mid-call (silence), then reopen
t = T("CFG-73f5fdff39ff3d43")
t.a("नमस्कार Sachin, Sahyadri Motors customer care मधून Snehal. तुमच्या Venue ची complaint 7 November ला resolved झाली होती, आता सगळं ठीक आहे का?")
t.c("ठीक... असं म्हणता येणार नाही. एक मिनिट हं.", bg="Sachin, boss बोलावतोय, लगेच ये.")
t.silence(9000)
t.a("हॅलो, मी line वर आहे. बोलू शकता तेव्हा सांगा.")
t.c("हां, sorry. आवाज परत आलाय, आणि मला वाटतं त्यांनी काही केलंच नाही.")
misconception_opp(t)
t.a("माफ करा. Record मध्ये workshop visit नंतर resolved लिहिलं आहे, पण आवाज परत आला असेल तर पुन्हा बघायला हवं. AC ठीक आहे का? आणि आवाज कधीपासून?")
t.c("AC ठीक आहे. आवाज दोन दिवसांपासून.")
t.a("ठीक आहे. Complaint पुन्हा open करू का?")
t.c("हो करा, पण लवकर.")
reopen(t, "Dashboard rattle on Venue MH12GH5530 back for 2 days; AC fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.")
t.a("Complaint CMP-3301 पुन्हा open झाली आहे, service manager 24 तासांत call करतील. धन्यवाद. <end_call/>")
t.end("completed", ["rattle not yet fixed"], {"complaints.CMP-3301.status": "reopened"})
