```text
T1  SAY     नमस्ते, मैं Tal Autohub से Aditya बोल रहा हूँ। क्या मेरी बात Nazia Rastogi जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं Nazia बात कर रही हूँ। मेरी गाड़ी की complaint solve बताई गई थी, लेकिन dashboard rattle और AC की problem फिर से आ गई है।
    LLM_IN  haan main Nazia baat kar rahi hoon meri gaadi ki complaint solve batai gayi thi lekin dashboard rattle aur AC ki problem phir se aa gayi hai
T3  SAY     ओह, ये सुनकर माफ़ी चाहता हूँ। ये दिक्कत दोबारा कब से आ रही है, dashboard की आवाज़ और AC दोनों में?
    PLAYED  (full)
T4  CLEAN   Few days back.
    LLM_IN  few days back
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Nazia Rastogi reports the dashboard rattling noise and the AC problem have come back, starting a few days ago, on her Venue MP04GH5530. Complaint was marked resolved on 2026-11-07 after two workshop visits.", "idempotency_key": "CMP-3301-reopen-2026-11-16-1"})  receipt=R1-7b3d201a
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T5  SAY     जी, मैंने आपकी complaint फिर से खोल दी है। ये अब service manager के पास गई है, और उसके लिए चौबीस घंटे का समय है।
    PLAYED  (full)
T6  CLEAN   Okay. Can we please talk in English?
    LLM_IN  okay can we please talk in english
T7  SAY     Sure, we can talk in English. Your complaint is reopened and with the service manager, who has twenty-four hours to act on it. Is there anything else you need?
    PLAYED  (full)
T8  CLEAN   When will someone call me back?
    LLM_IN  when will someone
    LLM_IN  call me back
T9  SAY     I can't give an exact call time; the service manager has twenty-four hours to act. I can schedule a callback—what time works for you?
    PLAYED  (full)
T10  CLEAN   Anytime tomorrow evening is fine.
    LLM_IN  anytime tomorrow evening is fine
T11  SAY     Sure. Shall I set it for six o'clock tomorrow evening?
    PLAYED  (full)
T12  CLEAN   Yes, six o'clock is fine. Thank you.
    LLM_IN  yes chhe oclock is fine thank you
    ⟶ schedule_callback({"customer_id": "CUST-1005", "when": "2026-11-17T18:00:00+05:30", "note": "Callback regarding reopened complaint CMP-3301 (Venue MP04GH5530, dashboard rattle and AC problem back since a few days). Customer prefers tomorrow evening, agreed six o'clock."})  receipt=R2-9f2a4835
      ← {"callback_id": "CB-0001", "when": "2026-11-17T18:00:00+05:30", "status": "scheduled"}
T13  SAY     Your callback is scheduled for tomorrow at six in the evening. Thank you, Nazia ji, and have a good day.
    PLAYED  (full)
T14  CLEAN   Okay, thank you. Bye.
    LLM_IN  okay thank you bye
```
