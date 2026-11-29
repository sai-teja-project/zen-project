```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Geeta Saxena जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors,  [agent_reply_interrupted at_word=4 unspoken="Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Geeta Saxena जी से हो रही है?"]
T2  CLEAN   हाँ, बोलिए। मैं lab में हूँ, जल्दी बताइए क्या काम है।
    LLM_IN  haan boliye main lab mein hoon jaldi bataiye kya kaam hai
T3  SAY     जी, मैं Awadh Motors से Rohit हूँ, आपकी गाड़ी की service booking के बारे में call किया है। क्या मैं Geeta Saxena जी से बात कर रहा हूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, मैं ही बोल रही हूँ। काम बताइए, समय नहीं है ज़्यादा।
    LLM_IN  haan main hi bol rahi hoon kaam bataiye samay nahi hai zyada
T5  SAY     जी शुक्रिया। कल सुबह दस से ग्यारह बजे आपकी Creta की third paid service की booking है। क्या आप कल आ पाएँगी?
    PLAYED  (full)
T6  CLEAN   नहीं, कल सुबह नहीं हो पाएगा। lab में हूँ, तीन बजे के बाद ही निकल सकती हूँ।
    LLM_IN  nahi kal subah nahi ho payega lab mein hoon teen baje ke baad hi nikal sakti hoon
    ⟶ get_service_slots({"date": "2026-11-17", "workshop_id": "WS-01"})  receipt=R1-52c5d5ba
      ← {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}
T7  SAY     जी, कल तीन से चार बजे का एक slot available है। क्या मैं booking उसी में shift कर दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ, कल तीन से चार बजे कर दीजिए। final confirm कर दीजिए।
    LLM_IN  haan kal teen se char baje kar dijiye final confirm kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1117-15", "idempotency_key": "APT-5501-S-1117-15-reschedule"})  receipt=R2-f8334441
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-17", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T9  SAY     जी, booking हो गई है। कल तीन से चार बजे आपकी Creta की service है, आप workshop आ जाइएगा।
    PLAYED  (full)
T10  CLEAN   ठीक है, मैं कल तीन बजे पहुँच जाऊँगी।
    LLM_IN  theek hai main kal teen baje pahunch jaungi
T11  SAY     जी, ठीक है। कल तीन बजे मिलते हैं, धन्यवाद।
    PLAYED  (full)
T12  CLEAN   हाँ, ठीक है। मैं रख रही हूँ, काम है। नमस्ते।
    LLM_IN  haan theek hai main rakh rahi hoon kaam hai namaste
```
