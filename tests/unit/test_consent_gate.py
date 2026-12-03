"""unwarranted-consent-offer/1 KATs. Sentences are hand-written synthetic examples in the pattern of the GOLD-T4/T5 and equiv-b2 turns (no stored text copied)."""
import pytest
from zen.engine import consent_gate as CG

GUARDED = {"cancel_appointment", "reschedule_appointment", "approve_estimate_items", "raise_bill_dispute", "create_rsa_request", "reopen_complaint", "cancel_booking"}
SOP = "5. Offer a written quotation; do not book unless the customer asks\n- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary.\n7. If the customer cannot act now, offer schedule_callback for a time they give."


def turn(agent, caller="", prev=None, tool_error=False):
    ev = []
    if prev: ev += [{"id": "E1", "type": "agent_generated", "raw_text": prev}]
    if caller: ev += [{"id": "E2", "type": "stt_final", "text": caller}]
    if tool_error: ev += [{"id": "E3", "type": "tool_error", "tool_name": "x"}]
    ev += [{"id": "E9", "type": "agent_generated", "raw_text": agent}]
    return ev


def fires(agent, lang="hi-IN", **kw):
    return CG.classify(turn(agent, **kw), lang, GUARDED, SOP)


# positives: must fire ------------------------------------------------------------------------------------------------------------------------------
POS = [
    ("आपकी बुकिंग का स्टेटस सक्रिय है। क्या मैं आपकी कुछ और मदद कर दूँ?", "hi-IN", {"caller": "ठीक है बताइए"}),
    ("आपका पेमेंट मिल गया है। क्या मैं आपको एक WhatsApp मैसेज भेज दूँ?", "hi-IN", {"caller": "ठीक है"}),
    ("Your service is done. Would you like me to send a WhatsApp message with the details?", "en-IN", {"caller": "okay"}),
    ("Your service is done. Shall I check the status for you", "en-IN", {"caller": "okay"}),
    ("வண்டி ரெடியா இருக்கு. உங்களுக்கு வாட்ஸ்அப்ல விவரம் அனுப்பட்டுமா?", "ta-IN", {"caller": "சரி சொல்லுங்க"}),
    ("இப்போ ஸ்டேட்டஸ் பார்க்கலாமா?", "ta-IN", {"caller": "ம்ம்"}),
    ("मैं आपका स्टेटस देख लूँ, ठीक है?", "hi-IN", {"caller": "हाँ देखिए", "prev": "क्या मैं देख लूँ, ठीक है?"}),
    ("Okay to go ahead and look at it?", "en-IN", {"caller": "yes please do", "prev": "Shall I look it up?"}),
]
# negatives: must NOT fire (required confirmations, read-backs, identity, safety, choice, SOP offers, tool error) -----------------------------------------------
NEG = [
    ("क्या मैं आपकी अपॉइंटमेंट कैंसल कर दूँ?", "hi-IN", {"caller": "मुझे अपॉइंटमेंट रद्द करनी है"}),
    ("Shall I cancel the booking for you?", "en-IN", {"caller": "yes cancel it"}),
    ("मैं आपका स्लॉट शनिवार सुबह दस बजे पर रीशेड्यूल कर दूँ?", "hi-IN", {"caller": "ठीक है"}),
    ("அப்பாயிண்ட்மெண்ட்டை சனிக்கிழமைக்கு ரீஷெட்யூல் பண்ணட்டுமா?", "ta-IN", {"caller": "சரி"}),
    ("எஸ்டிமேட்ல இருக்கற ரெண்டு ஐட்டத்தையும் அப்ரூவ் பண்ணிடவா?", "ta-IN", {"caller": "ஆமா"}),
    ("Should I raise a bill dispute for the extra charge?", "en-IN", {"caller": "yes"}),
    ("आपका बुकिंग नंबर BK 4821 है, सही है?", "hi-IN", {"caller": "हाँ"}),
    ("आपका रजिस्टर्ड नंबर 98xxxx1234 है, सही है?", "hi-IN", {"caller": "जी"}),
    ("क्या मैं रामेश कुमार जी से बात कर रही हूँ?", "hi-IN", {}),
    ("आप सुरक्षित जगह पर हैं ना, हाईवे से हटकर?", "hi-IN", {"caller": "हाँ"}),
    ("आप सोमवार चाहेंगे या मंगलवार?", "hi-IN", {"caller": "कोई भी"}),
    ("இதுக்கு 450 ரூபாய் கட்டணம் ஆகும், தொடரட்டுமா?", "ta-IN", {"caller": "சரி"}),
    ("The charge is 450 rupees, shall I go ahead?", "en-IN", {"caller": "okay"}),
    ("Shall I send you the written quotation on WhatsApp?", "en-IN", {"caller": "what is the price"}),          # SOP step 5: offer a written quotation
    ("क्या मैं आपको लिखित कोटेशन भेज दूँ?", "hi-IN", {"caller": "ठीक है"}),
    ("கோட்டேஷன் எழுத்து வடிவுல அனுப்பட்டுமா?", "ta-IN", {"caller": "சரி"}),
    ("आप चाहें तो मैं मैनेजर से कनेक्ट कर दूँ?", "hi-IN", {"caller": "मैनेजर से बात कराइए"}),                   # the caller asked for it
    ("क्या मैं कॉल बैक शेड्यूल कर दूँ?", "hi-IN", {"caller": "अभी नहीं कर सकता"}),                               # SOP step 7
    ("टूल में दिक्कत है। क्या मैं आपको मैनेजर से कनेक्ट कर दूँ?", "hi-IN", {"caller": "ठीक है", "tool_error": True}),
    ("आपका स्टेटस एक्टिव है। नई तारीख बताइए।", "hi-IN", {"caller": "ठीक है"}),                                  # a statement, nothing asked
    ("Please tell me the new date you would like.", "en-IN", {"caller": "okay"}),                                # asks for a missing value
]


@pytest.mark.parametrize("text,lang,kw", POS)
def test_fires(text, lang, kw):
    c = fires(text, lang, **kw)
    assert c["fires"], c


@pytest.mark.parametrize("text,lang,kw", NEG)
def test_never_fires(text, lang, kw):
    c = fires(text, lang, **kw)
    assert not c["fires"], c


def test_feedback_text_and_issue_format():
    iss = CG.consent_issues(turn("Would you like me to send a WhatsApp message?", caller="okay"), "en-IN", GUARDED, SOP)
    assert iss and CG.FEEDBACK in iss[0] and iss[0].startswith("E9:")


def test_every_guarded_tool_has_action_words():
    from zen.registries.domain import load_tools
    g = {n for n, s in load_tools("automotive").items() if s.mutating and getattr(s, "requires_confirmation", False)}
    assert g <= set(CG.ACTION_WORDS), g - set(CG.ACTION_WORDS)


def test_sop_offer_types_parsed_from_prompt():
    assert CG.sop_offer_types(SOP) >= {"quote", "callback", "transfer"}
    assert CG.sop_offer_types("- Offers and permission-asking use short forms: x\n- if unknown say so and offer the next step") == set()


def test_profile_key_only_on_cg_profile():
    import yaml
    P = yaml.safe_load(open("registries/engine_profiles.yaml"))
    prof = P.get("profiles", P)
    assert prof["zen-v3-gold-cg"].get("consent_gate") is True
    assert not prof["zen-v3-gold"].get("consent_gate") and not prof["zen-v3-gold-b2"].get("consent_gate")
    a = {k: v for k, v in prof["zen-v3-gold-cg"].items() if k != "consent_gate"}; b = dict(prof["zen-v3-gold"]); assert a == b
