"""Call labelling by code only (call-labels/1): domain from term evidence, scenario from keyword rules. Runs on this machine; returns labels and
counts, never text. Precision is unknown until the owner's spot check."""
from __future__ import annotations

import re

VERSION = "call-labels/1"
rx = lambda s: re.compile(s, re.I)
VEH = r"gaadi|gadi|\bcar\b|vehicle|bike|scooter|गाड़ी|गाडी|कार\b|बाइक|वाहन"
AUTO = [rx(p) for p in (VEH, r"service (center|centre|booking|due)|workshop|servicing|सर्विस|वर्कशॉप", r"test ?drive|showroom|dealership|dealer|टेस्ट ड्राइव|शोरूम|डीलर", r"on[- ]?road|ex[- ]?showroom|variant|ऑन रोड|वेरिएंट",
        r"\b(creta|nexon|swift|baleno|brezza|thar|scorpio|seltos|venue|punch|tiago|hyundai|maruti|tata motors|mahindra|honda|toyota|kia|hero|bajaj|tvs|yamaha|royal enfield)\b", r"odometer|kilomet|\bkms?\b|engine|brake|tyre|battery|इंजन|ब्रेक|टायर|बैटरी", r"registration number|number plate|chassis|insurance|रजिस्ट्रेशन|बीमा")]
OTHER = [rx(p) for p in (r"\b\d? ?bhk\b|property|tenant|landlord|rental|builder|flat\b|प्रॉपर्टी|किराय|फ्लैट", r"doctor|hospital|appointment with dr|patient|अस्पताल|डॉक्टर", r"course|admission|college|university|एडमिशन|कोर्स", r"credit card|personal loan|क्रेडिट कार्ड|पर्सनल लोन", r"packers|movers|painting|home cleaning")]
SCEN = [("AUT-05", rx(r"roadside|breakdown|\btow|puncture|flat tyre|रोडसाइड|ब्रेकडाउन|पंचर")), ("AUT-04-S14", rx(r"feedback|rating|satisf|फीडबैक|रेटिंग|संतुष्ट")), ("AUT-04-S12", rx(r"gaadi (ready|taiyar)|ready hai|तैयार है")), ("AUT-04-S10", rx(r"estimate|additional work|एस्टीमेट")),
        ("AUT-04-S2", rx(r"reschedul|appointment (change|cancel)|रीशेड्यूल")), ("AUT-04-S3/S4", rx(r"service due|free service|service (baaki|pending)|सर्विस (ड्यू|बाकी)|due ho")), ("AUT-04-S1", rx(r"service book|book.{0,12}service|सर्विस बुक|pick ?up|पिकअप")),
        ("AUT-01-S2", rx(r"test ?drive|टेस्ट ड्राइव")), ("AUT-01-S3", rx(r"exchange|offer|discount|एक्सचेंज|ऑफर")), ("AUT-01-S7", rx(r"booking status|waiting period|वेटिंग")), ("AUT-01-S9", rx(r"cancel.{0,20}booking|booking.{0,20}cancel|refund|रिफंड")),
        ("AUT-01-S1/S5", rx(r"on[- ]?road|price|variant|enquiry|inquiry|कीमत|ऑन रोड|इंक्वायरी")), ("AUT-02", rx(r"\bemi\b|loan|finance|ईएमआई|लोन")), ("AUT-03", rx(r"insurance|policy|renewal|बीमा|पॉलिसी")), ("AUT-06", rx(r"complain|शिकायत"))]


def label(speech: str, prompt: str = "") -> dict:
    """speech: both sides; prompt: the agent's instructions when stored. Domain needs two kinds of automotive evidence in speech, or one in
    speech plus three in the prompt, and more automotive than other-domain evidence."""
    a = sum(bool(p.search(speech)) for p in AUTO); o = sum(bool(p.search(speech)) for p in OTHER); ap = sum(bool(p.search(prompt)) for p in AUTO)
    auto = (a >= 2 or (a >= 1 and ap >= 3)) and a > o and bool(AUTO[0].search(speech) or AUTO[4].search(speech) or AUTO[1].search(speech) or AUTO[2].search(speech))
    hits = {s: len(p.findall(speech)) for s, p in SCEN}; best = max(hits.values())
    sc = [s for s, n in hits.items() if n == best] if best else []
    return {"domain": "automotive" if auto else "other" if o else "unknown", "evidence": [a, o, ap], "scenario": (sc[0] if len(sc) == 1 else "ambiguous" if sc else "none") if auto else None}
