```text
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-d0d90483
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात Manoj Maurya जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   नहीं, मैं उनका छोटा भाई बोल रहा हूँ।
    LLM_IN  nahi main unka chhota bhai bol raha hoon
T3  SAY     जी, ठीक है। मैं कोई details नहीं बता सकता। Manoj जी से बात कब हो सकती है, उन्हें किस time call करूँ?
    PLAYED  (full)
T4  CLEAN   अरे भाई ही हूँ, पर चलिए शाम छह बजे के बाद कीजिएगा।
    LLM_IN  arey bhai hi hoon par chaliye shaam 6 baje ke baad kijiyega
T5  SAY     जी, ठीक है। शाम छह बजे के बाद में exact कितने बजे call करूँ, सात बजे ठीक रहेगा?
    PLAYED  (full)
T6  CLEAN   हाँ, सात बजे ठीक है।
    LLM_IN  haan saat baje theek hai
    ⟶ schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T19:00:00+05:30", "note": "Spoke with customer's brother; no details shared. Customer to be called at 7 pm regarding booking BK-2201 delivery."})  receipt=R2-f497992d
      ← {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
T7  SAY     जी, आज शाम सात बजे Manoj जी को call कर लेंगे। धन्यवाद, नमस्ते।
    PLAYED  (full)
T8  CLEAN   हाँ ठीक है, नमस्ते भाई, कर लीजिएगा।
    LLM_IN  haan theek hai
    LLM_IN  namaste bhai kar lijiyega
```
