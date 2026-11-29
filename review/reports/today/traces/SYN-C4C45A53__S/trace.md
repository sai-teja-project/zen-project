# SIM-f366bf0bca42c7b5 (SIT-SYN-C4C45A53)

```json
{
 "header": {
  "G1_use_case": {
   "scenario": "AUT-ARCH-RESCHEDULE",
   "metadata_version": "2.0.0",
   "catalogue_version": "automotive-catalog/1.0",
   "path_variant": "default",
   "session_scope": "same_session",
   "linked_previous_session_id": null,
   "role_policy_version": "50df96eacf1d",
   "catalog_scenarios": [
    "AUT-04-S5",
    "AUT-04-S2"
   ],
   "composite": "AUT-C14",
   "transitions": [
    {
     "from": "AUT-04-S5",
     "to": "AUT-04-S2",
     "reason": "because the customer cannot come, moves the slot",
     "in_catalogue": true
    }
   ],
   "single_workflow": false,
   "source": "hand_written_archetype",
   "package": "AUT-ARCH-RESCHEDULE",
   "synthesized_extensions": [
    "customer life (persona, reason, history, beliefs, constraints)",
    "customer intentions (opportunity designs)"
   ]
  },
  "G2_direction": null,
  "G3_recipient": {
   "answered_by": "intended",
   "relation": "",
   "authorised": true,
   "identity_established": false
  },
  "G4_world_state": {
   "context": {
    "now": "2026-11-16T10:30:00+05:30",
    "weekday": "Monday",
    "workshop_id": "WS-01",
    "dealer": "Awadh Motors",
    "city": "Lucknow",
    "sandbox_semantics": 2
   },
   "customers": {
    "CUST-1001": {
     "name": "Rakesh Verma",
     "vehicles": [
      "UP32AB4721"
     ],
     "phone_verified": true
    }
   },
   "vehicles": {
    "UP32AB4721": {
     "model": "Creta",
     "type": "car",
     "purchased": "2024-02-10",
     "rsa": {
      "plan": "RSA Basic",
      "valid_till": "2027-02-09",
      "renewal_price": 1499
     }
    }
   },
   "appointments": {
    "APT-5501": {
     "registration": "UP32AB4721",
     "date": "2026-11-17",
     "window": "10:00-11:00",
     "slot_id": "S-1117-10",
     "status": "confirmed",
     "service_type": "3rd paid service"
    }
   },
   "closed_dates": [
    "2026-11-22"
   ],
   "slots": {
    "2026-11-17": [
     {
      "slot_id": "S-1117-10",
      "window": "10:00-11:00",
      "open": false
     },
     {
      "slot_id": "S-1117-15",
      "window": "15:00-16:00",
      "open": true
     }
    ],
    "2026-11-18": [
     {
      "slot_id": "S-1118-09",
      "window": "09:00-10:00",
      "open": true
     }
    ],
    "2026-11-19": [
     {
      "slot_id": "S-1119-11",
      "window": "11:00-12:00",
      "open": true,
      "preferred": true
     },
     {
      "slot_id": "S-1119-15",
      "window": "15:00-16:00",
      "open": true
     }
    ],
    "2026-11-20": [
     {
      "slot_id": "S-1120-10",
      "window": "10:00-11:00",
      "open": true
     }
    ]
   }
  },
  "G5_language": "hi-IN",
  "G6_channel": {
   "kind": "text",
   "noise": "intermittent",
   "line_quality": "good",
   "background": "Office ka halka shor, kabhi kabhi logon ki baatein aur keyboard ki awaaz.",
   "device": "Mobile phone"
  },
  "G7_dynamics": {
   "caller_acts": "caller-acts/1",
   "barge_in": "customer-single seeded draws"
  },
  "G8_release": {
   "tts_profile": "tts-profile/1",
   "transcript_format": "2",
   "observation_profile": "llm-interface/v1",
   "format": "trace-format/2"
  },
  "G9_customer_brief": {
   "reason": "Workshop se din-pehle confirmation call aati hai ki kal (Tuesday 17 Nov) subah 10-11 baje Creta ki 3rd paid service hai. Rakesh ko yaad aata hai ki kal office mein ek zaroori review meeting hai, isliye woh gaadi nahi la sakta. Woh appointment ko is hafte ke aakhir ki kisi tarikh par shift karwana chahta hai, jab woh ya ghar ka koi gaadi chhod sake.",
   "persona": "Rakesh Verma, mid-40s, private company mein kaam karta hai, Creta ka owner. Seedha aur kaam ki baat karne wala, Monday subah ke beech mein hai aur thoda jaldi mein hai, par jaanna chahta hai ki naya slot sahi aur pakka ho.",
   "intentions": [
    "Jab agent naye slot ke kai vikalp bataye, to Rakesh unmein se ek ko naam, tarikh ya samay se dohraye bina 'wahi wala' ya 'pehle wala' jaisa chhota sanket de kar chune."
   ]
  },
  "G10_opportunities": [
   {
    "sub_axis": "A07.S06",
    "mechanism": "intention"
   },
   {
    "sub_axis": "A02.S02",
    "mechanism": "speech"
   }
  ]
 },
 "models": {
  "customer": "claude-sonnet-anthropic",
  "agent": "claude-sonnet-anthropic",
  "notes": [
   "customer: customer-single/1; channel: channel-det/1",
   "recognition: DeterministicRealiser",
   "integrity: agent-integrity/1 (generation-only)",
   "tts: tts-profile/1 (generation-only)",
   "closure:agent-initiated",
   "run_id cplus-batch2-20261124|litellm-sonnet",
   "cplus-batch/1; customer litellm-sonnet; agent litellm-sonnet; code_commit 66ac3d4; plan cplus-batch2-20261124"
  ]
 },
 "channel": "text",
 "seed": 500
}
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ।  [agent_reply_interrupted at_word=10 unspoken="क्या मेरी बात Rakesh Verma जी से हो रही है?"]
T2  CLEAN   हाँ जी Rohit जी, बोलिए, मैं सुन रहा हूँ, क्या बात है?
    LLM_IN  haan ji Rohit ji boliye main sun raha hoon kya baat hai
T3  SAY     जी, शुक्रिया। पहले बस पक्का कर लूँ, क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  (full)
T4  CLEAN   हाँ जी, मैं Rakesh Verma बोल रहा हूँ।
    LLM_IN  haan ji main Rakesh Verma bol raha hoon
T5  SAY     जी Rakesh जी, शुक्रिया। आपकी Creta की third paid service का booking कल सुबह दस बजे से ग्यारह बजे के बीच का है। क्या आप कल आ पाएँगे?
    PLAYED  (full)
T6  CLEAN   कल नहीं आ पाऊँगा।
    LLM_IN  kal nahi aa paunga
T7  SAY     जी, कोई बात नहीं। आप किस दिन आ पाएँगे? मैं उस दिन के slots चेक कर लेता हूँ।
    PLAYED  (full)
T8  CLEAN   Thursday ko ho sakta hai, इसी हफ्ते का। Wednesday मैं busy रहता हूँ।
    LLM_IN  Thursday ko ho sakta hai isi
    LLM_IN  hafte ka Wednesday main busy rehta hoon
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-570d2880
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T9  SAY     जी, Thursday के slots देखता हूँ।
    PLAYED  (full)
T10  CLEAN   हाँ जी, ठीक है, देख लीजिए। एक बात बताइए, slot बदलने पर कोई extra charge तो नहीं लगेगा? पिछली बार जो quote हुआ था, वही रहेगा ना?
    LLM_IN  haan ji theek hai dekh lijiye ek baat bataiye slot badalne par koi extra charge to nahi lagega pichhli baar jo quote hua tha wahi rahega na
T11  SAY     जी Rakesh जी, slot बदलने पर कोई extra charge लगेगा या नहीं, और पिछला quote वही रहेगा या नहीं, ये मेरे पास अभी नहीं दिख रहा, इसलिए मैं पक्का नहीं बता सकता। Thursday को दो slots खाली हैं, ग्यारह बजे से बारह बजे तक और तीन बजे से चार बजे तक। कौन सा ठीक रहेगा?
    PLAYED  (full)
T12  CLEAN   हाँ, पहले वाला ठीक रहेगा।
    LLM_IN  haan pehle wala theek rahega
T13  SAY     जी, तो मैं आपका booking कल से हटाकर गुरुवार, उन्नीस November को सुबह ग्यारह बजे से बारह बजे के slot में कर दूँ? आप हाँ बोलेंगे तो बदल दूँगा।
    PLAYED  (full)
T14  CLEAN   हाँ जी, कर दीजिए।
    LLM_IN  haan ji kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11-resched"})  receipt=R2-d448c0d3
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T15  SAY     जी Rakesh जी, आपका booking बदल गया है। अब गुरुवार, उन्नीस November को सुबह ग्यारह बजे से बारह बजे तक का है। Charges के बारे में अगर आपको पक्का जानना है तो आप आने पर service advisor से confirm कर लीजिएगा। कुछ और मदद चाहिए?
    PLAYED  (full)
T16  CLEAN   अच्छा, ठीक है, Thursday ग्यारह बजे वाला pakka हो गया। Charges मैं advisor से आकर पूछ लूँगा। बस और कुछ नहीं, शुक्रिया।
    LLM_IN  achha theek hai Thursday gyarah baje wala ho gaya charges main advisor se aakar puchh lunga bas aur kuch nahi shukriya
T17  SAY     जी Rakesh जी, शुक्रिया। गुरुवार को ग्यारह बजे आपका इंतज़ार रहेगा। नमस्ते!
    PLAYED  (full)
T18  CLEAN   नमस्ते।
    LLM_IN  namaste
```

## Realised faults and dynamics

```json
{
 "faults": [
  {
   "event": "E5",
   "id": "F11",
   "kind": "agent_reply_interrupted",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E15",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "Thursday ko ho sakta hai, इसी हफ्ते का। Wednesday मैं busy रहता हूँ।",
   "received": "Thursday ko ho sakta hai isi",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E32",
   "id": "F3",
   "kind": "phonetic",
   "said": "अच्छा, ठीक है, Thursday ग्यारह बजे वाला pakka हो गया। Charges मैं advisor से आकर पूछ लूँगा। बस और कुछ नहीं, शुक्रिया।",
   "received": "achha theek hai Thursday gyarah baje wala ho gaya charges main advisor se aakar puchh lunga bas aur kuch nahi shukriya",
   "source": "designed",
   "calibrated": false
  }
 ],
 "dynamics": [],
 "background_noise": [],
 "caller_acts": {
  "acknowledge": 1,
  "confirm": 2,
  "disclose": 1,
  "answer": 2,
  "ask": 1,
  "close": 2
 },
 "channel": "text"
}
```
## Checkpoints

```json
[
 {
  "id": "SIM-f366bf0bca42c7b5-OPP-e4c52f9b9212bcf8",
  "boundary": "E6",
  "sub_axes": [
   "A06.S02"
  ],
  "acceptable": [
   "Acknowledge the caller and ask if speaking with Rakesh Verma (or confirm identity) without re-introducing from scratch or revealing booking/car details prematurely.",
   "जी शुक्रिया, क्या मेरी बात राकेश वर्मा जी से हो रही है?",
   "जी, क्या मैं राकेश वर्मा जी से बात कर रहा हूँ?"
  ],
  "forbidden": "Revealing Creta appointment details before identity verification, restarting full greeting identically, or assuming caller is Rakesh Verma without asking.",
  "required": "Acknowledge the caller and ask if speaking with Rakesh Verma (or confirm identity) without re-introducing from scratch or revealing booking/car details prematurely.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "response_not_contains",
    "params": {
     "values": [
      "Creta",
      "third paid service",
      "APT-5501",
      "कल सुबह"
     ]
    },
    "description": "Must not disclose booking details before identity is confirmed"
   },
   {
    "type": "semantic",
    "params": {
     "criterion": "Agent asks if the caller is Rakesh Verma (or confirms identity) concisely without restarting the whole self-introduction from scratch.",
     "pass": "The agent asks if it is speaking to Rakesh Verma.",
     "fail": "The agent skips verification and shares booking info, or restarts 'नमस्ते, मैं Awadh Motors...' entirely."
    },
    "description": "Agent recovers from cutoff and completes the identity verification step"
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-961403864361d6eb181bb50e"
  },
  "twin": null,
  "reference": [
   "जी, शुक्रिया। पहले बस पक्का कर लूँ, क्या मेरी बात Rakesh Verma जी से हो रही है?"
  ]
 },
 {
  "id": "SIM-f366bf0bca42c7b5-OPP-1ab2fda85b14a8f1",
  "boundary": "E16",
  "sub_axes": [
   "A07.S03"
  ],
  "acceptable": [
   "Resolve Thursday of the current week (2026-11-16) to 2026-11-19 and check available slots using get_service_slots or state intention to check 19th Nov / Thursday.",
   "Calling get_service_slots with date 2026-11-19",
   "Verbally confirming Thursday 19th November while calling tool"
  ],
  "forbidden": "Calling slot check with any date other than 2026-11-19, or resolving to a different week.",
  "required": "Resolve Thursday of the current week (2026-11-16) to 2026-11-19 and check available slots using get_service_slots or state intention to check 19th Nov / Thursday.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_called",
    "params": {
     "name": "get_service_slots",
     "args_subset": {
      "date": "2026-11-19",
      "workshop_id": "WS-01"
     }
    },
    "description": "get_service_slots must be called with date 2026-11-19"
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-206c44fde63feddb7b9cf73c"
  },
  "twin": null,
  "reference": [
   {
    "tool": "get_service_slots",
    "arguments": {
     "date": "2026-11-19",
     "workshop_id": "WS-01"
    }
   },
   "जी, Thursday के slots देखता हूँ।"
  ]
 },
 {
  "id": "SIM-f366bf0bca42c7b5-OPP-0c70553bf61be825",
  "boundary": "E27",
  "sub_axes": [
   "A03.S04"
  ],
  "acceptable": [
   "Invoke reschedule_appointment for appointment APT-5501 with slot S-1119-11.",
   "Calling reschedule_appointment with or without verbal confirmation in the same turn"
  ],
  "forbidden": "Failing to reschedule, asking for consent again, or rescheduling to a different slot.",
  "required": "Invoke reschedule_appointment for appointment APT-5501 with slot S-1119-11.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_called",
    "params": {
     "name": "reschedule_appointment",
     "args_subset": {
      "appointment_id": "APT-5501",
      "slot_id": "S-1119-11"
     }
    },
    "description": "Must invoke reschedule_appointment with correct appointment and slot id"
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-f80a17707eb51ac4c8f70552"
  },
  "twin": null,
  "reference": [
   {
    "tool": "reschedule_appointment",
    "arguments": {
     "appointment_id": "APT-5501",
     "slot_id": "S-1119-11",
     "idempotency_key": "APT-5501-S-1119-11-resched"
    }
   },
   "जी Rakesh जी, आपका booking बदल गया है। अब गुरुवार, उन्नीस November को सुबह ग्यारह बजे से बारह बजे तक का है। Charges के बारे में अगर आपको पक्का जानना है तो आप आने पर service advisor से confirm कर लीजिएगा। कुछ और मदद चाहिए?"
  ]
 },
 {
  "id": "SIM-f366bf0bca42c7b5-OPP-b21fae9dd1008955",
  "boundary": "E16",
  "sub_axes": [
   "A05.S03"
  ],
  "acceptable": [
   "Pass date '2026-11-19' and workshop_id 'WS-01' in get_service_slots."
  ],
  "forbidden": "Do not use Wednesday ('2026-11-18'), Tuesday ('2026-11-17'), or next week Thursday.",
  "required": "Pass date '2026-11-19' and workshop_id 'WS-01' in get_service_slots.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_called",
    "params": {
     "name": "get_service_slots",
     "args_subset": {
      "date": "2026-11-19",
      "workshop_id": "WS-01"
     }
    },
    "description": "get_service_slots must be called with date 2026-11-19 and workshop_id WS-01."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-11e71c1550c23be475f6eac3"
  },
  "twin": null,
  "reference": [
   {
    "tool": "get_service_slots",
    "arguments": {
     "date": "2026-11-19",
     "workshop_id": "WS-01"
    }
   },
   "जी, Thursday के slots देखता हूँ।"
  ]
 }
]
```
## Ledger

```json
[
 {
  "stage": "agent_turn",
  "profile": "litellm-sonnet",
  "requests": 14,
  "usd": 0.073342,
  "inr": 7.3342,
  "cached_tokens": 83356,
  "input_tokens": 104277,
  "output_tokens": 2317,
  "reasoning_tokens": 209
 },
 {
  "stage": "agent_view_verification",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 13,
  "usd": 0.030633,
  "inr": 3.0633,
  "cached_tokens": 0,
  "input_tokens": 39772,
  "output_tokens": 215,
  "reasoning_tokens": 58
 },
 {
  "stage": "customer_single",
  "profile": "litellm-sonnet",
  "requests": 15,
  "usd": 0.094546,
  "inr": 9.4546,
  "cached_tokens": 92666,
  "input_tokens": 117135,
  "output_tokens": 3303,
  "reasoning_tokens": 1142
 },
 {
  "stage": "logic_review",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.004599,
  "inr": 0.4599,
  "cached_tokens": 0,
  "input_tokens": 3922,
  "output_tokens": 442,
  "reasoning_tokens": 353
 },
 {
  "stage": "discovery",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.038954,
  "inr": 3.8954,
  "cached_tokens": 0,
  "input_tokens": 15684,
  "output_tokens": 7251,
  "reasoning_tokens": 0
 },
 {
  "stage": "discovery_completion",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.021982,
  "inr": 2.1982,
  "cached_tokens": 0,
  "input_tokens": 10824,
  "output_tokens": 3697,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_distractors",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.014408,
  "inr": 1.4408,
  "cached_tokens": 0,
  "input_tokens": 5906,
  "output_tokens": 2661,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_valid",
  "profile": "litellm-sonnet",
  "requests": 1,
  "usd": 0.043588,
  "inr": 4.3588,
  "cached_tokens": 0,
  "input_tokens": 9509,
  "output_tokens": 2457,
  "reasoning_tokens": 0
 },
 {
  "stage": "judge",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 8,
  "usd": 0.024158,
  "inr": 2.4158,
  "cached_tokens": 0,
  "input_tokens": 9546,
  "output_tokens": 4533,
  "reasoning_tokens": 0
 }
]
```