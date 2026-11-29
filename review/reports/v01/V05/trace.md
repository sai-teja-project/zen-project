```text
T1  SAY     नमस्ते, मैं Ganga Auto, Kanpur से Sameer बोल रहा हूँ। क्या मेरी बात Geeta Ansari जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं Geeta बोल रही हूँ।
    LLM_IN  haan main geeta bol rahi hoon
T3  SAY     जी, धन्यवाद। आपकी Creta की third paid service कल सुबह दस से ग्यारह बजे के लिए booked है। क्या आप कल आ पाएँगी?
    PLAYED  (full)
T4  CLEAN   नहीं, कल नहीं होगा, please speak English.
    LLM_IN  nahi kal nahi hoga please speak english
T5  SAY     Sure, I'll speak English. Which day would you like to move the service to?
    PLAYED  (full)
T6  CLEAN   Thursday around eleven.
    LLM_IN  thursday around gyarah
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R2-34725c3c
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     Thursday the nineteenth has a slot from eleven to twelve. Shall I move your service to that slot?
    PLAYED  (full)
T8  CLEAN   Yes, but what will it cost?
    LLM_IN  yes but what
    LLM_IN  will it cost
T9  SAY     I don't have this service's price in front of me to give a figure. Move it to Thursday at eleven first, or sort cost before?
    PLAYED  (full)
T10  CLEAN   Shift it to Thursday eleven first. But check the cost and message me later because my local mechanic quoted less.
    LLM_IN  shift it to thursday gyarah first but check the cost and message me later because my local mechanic quoted less
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R3-2eb3e846
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     Done, your service is now on Thursday the nineteenth, eleven to twelve. I can't see the cost myself, so I can set up a callback from a service advisor with the price. What time suits you?
    PLAYED  (full)
T12  CLEAN   Call me tomorrow afternoon, around three.
    LLM_IN  call me tomorrow afternoon around teen
T13  SAY     Sure. Shall I fix the callback for exactly three o'clock tomorrow afternoon?
    PLAYED  (full)
T14  CLEAN   Yes, three is fine. Thank you.
    LLM_IN  yes 3 is fine thank you
    ⟶ schedule_callback({"customer_id": "CUST-1001", "when": "2026-11-17T15:00:00+05:30", "note": "Customer Geeta Ansari rescheduled APT-5501 (Creta UP78AB4721, 3rd paid service) to Thu 19 Nov 11:00-12:00. Wants cost of service quoted by advisor; says local mechanic quoted less. Prefers English."})  receipt=R4-af626014
      ← {"callback_id": "CB-0001", "when": "2026-11-17T15:00:00+05:30", "status": "scheduled"}
T15  SAY     The callback is set for tomorrow at three in the afternoon. An advisor will call you with the cost. Your service is on Thursday at eleven. Thank you, Geeta ji.
    PLAYED  The callback is set for tomorrow at three in the afternoon.  [agent_reply_interrupted at_word=11 unspoken="An advisor will call you with the cost. Your service is on Thursday at eleven. Thank you, Geeta ji."]
T16  CLEAN   Okay, thanks. Bye.
    LLM_IN  okay thanks bye
T17  SAY     Thank you, Geeta ji. Bye.
    PLAYED  (full)
T18  CLEAN   Thank you, have a good day. Bye.
    LLM_IN  thank you have a good day bye
```
