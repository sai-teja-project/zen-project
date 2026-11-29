```text
T1  SAY     नमस्ते, मैं Malwa Wheels, Indore से Ritika बोल रही हूँ। क्या मेरी बात Yusuf Maurya जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, यूसुफ बोल रहा हूँ।
    LLM_IN  haan yusuf bol raha hoon
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-c0016c79
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T3  SAY     Yusuf जी, Creta SX booking की delivery में दो चीज़ें बाकी हैं: पहली, तीन लाख बारह हज़ार रुपये balance payment। क्या बात का सही time है?
    PLAYED  (full)
T4  CLEAN   हाँ, बोलो।
    LLM_IN  haan bolo
T5  SAY     तीन लाख बारह हज़ार रुपये balance payment और address proof के बिना delivery तारीख़ नहीं बता पाऊँगी। payment link, documents checklist WhatsApp पर भेज दूँ?
    PLAYED  (full)
T6  CLEAN   हाँ, WhatsApp पर भेज दो।
    LLM_IN  haan WhatsApp par bhej do
    ⟶ send_document({"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-bf21827d
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-8a8e3a0b
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T7  SAY     जी, payment link और documents checklist दोनों WhatsApp पर भेज दिए हैं। payment और address proof पूरे होने के बाद showroom से delivery की तारीख़ तय होकर आपको बता दी जाएगी। कुछ और पूछना है?
    PLAYED  जी, payment link और documents checklist दोनों WhatsApp पर भेज दिए हैं।  [agent_reply_interrupted at_word=12 unspoken="payment और address proof पूरे होने के बाद showroom से delivery की तारीख़ तय होकर आपको बता दी जाएगी। कुछ और पूछना है?"]
T8  CLEAN   रास्ते में हूँ, शाम सात बजे बाद ही देखूँगा।
    LLM_IN  raaste mein hoon shaam saat baje baad hi dekhoonga
T9  SAY     जी, कोई जल्दी नहीं है, आप शाम को सात बजे के बाद आराम से देख लीजिए। payment और address proof पूरे होने पर ही delivery की तारीख़ तय हो पाएगी। धन्यवाद, नमस्कार।
    PLAYED  (full)
T10  CLEAN   अरे रुको, ये सब करने के बाद गाड़ी कितने दिन में दोगे?
    LLM_IN  (nothing received)
    LLM_IN  [no_input 6000ms]
```
