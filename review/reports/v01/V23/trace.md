```text
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-f0c88b65
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Aditya बोल रहा हूँ। क्या मेरी बात Nitin Kushwaha जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, नितिन बोल रहा हूँ। delivery date बताइए।
    LLM_IN  haan nitin bol raha hoon delivery date bataiye
T3  SAY     जी Nitin जी, अभी मैं delivery की तारीख़ पक्की नहीं बता सकता, क्योंकि दो चीज़ें बाकी हैं। पहली, balance payment तीन लाख बारह हज़ार रुपये बाकी है।

क्या मैं दूसरी चीज़ भी बता दूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, बताइए।
    LLM_IN  haan bataiye
T5  SAY     address proof अभी नहीं आया। balance payment और documents verify होने पर showroom तारीख़ बताएगा। payment link और document checklist WhatsApp पर भेज दूँ?
    PLAYED  (full)
T6  CLEAN   हाँ, WhatsApp पर भेज दीजिए।
    LLM_IN  haan WhatsApp par
    ⟶ send_document({"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-19d691a8
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-a91fc04a
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T7  SAY     जी, payment link और document checklist दोनों WhatsApp पर भेज दिए हैं। payment और address proof हो जाने के बाद showroom से तारीख़ तय होकर आपको बता दी जाएगी।
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T8  SAY     जी Nitin जी, कोई और बात पूछनी है आपको?
    PLAYED  (full)
T9  CLEAN   नहीं, अभी ड्राइव कर रहा हूँ, शाम को छह बजे कॉल करना।
    LLM_IN  nahi abhi drive kar raha hoon shaam ko chhe baje call karna
    ⟶ schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T18:00:00+05:30", "note": "Customer driving; asked callback at 6 PM about BK-2201 delivery. Payment link and checklist already sent on WhatsApp. Balance 312000 and address proof pending."})  receipt=R4-ff6daa60
      ← {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
T10  SAY     जी, शाम को छह बजे call कर लूँगा। गाड़ी ध्यान से चलाइए, नमस्कार।
    PLAYED  (full)
T11  CLEAN   delivery दो हफ़्ते में मिलेगी?
    LLM_IN  (nothing received)
    LLM_IN  [no_input 6000ms]
```
