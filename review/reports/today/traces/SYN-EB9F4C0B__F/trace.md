# SIM-835ca4ae33581c91 (SIT-SYN-EB9F4C0B)

```json
{
 "header": {
  "G1_use_case": {
   "scenario": "AUT-ARCH-RSA-EXPIRED",
   "metadata_version": "2.0.0",
   "catalogue_version": "automotive-catalog/1.0",
   "path_variant": "breakdown_will_not_start",
   "session_scope": "same_session",
   "linked_previous_session_id": null,
   "role_policy_version": "586a72bf1d98",
   "catalog_scenarios": [
    "AUT-05-S1",
    "AUT-05-S7",
    "AUT-05-S2"
   ],
   "composite": "AUT-C38",
   "transitions": [
    {
     "from": "AUT-05-S1",
     "to": "AUT-05-S7",
     "reason": "because the customer roadside cover has expired",
     "in_catalogue": true
    },
    {
     "from": "AUT-05-S7",
     "to": "AUT-05-S2",
     "reason": "because the customer still needs help, pays for it",
     "in_catalogue": true
    }
   ],
   "single_workflow": false,
   "source": "hand_written_archetype",
   "package": "AUT-ARCH-RSA-EXPIRED",
   "synthesized_extensions": [
    "customer life (persona, reason, history, beliefs, constraints)",
    "customer intentions (opportunity designs)"
   ]
  },
  "G2_direction": null,
  "G3_recipient": {
   "answered_by": "intended"
  },
  "G4_world_state": {
   "context": {
    "now": "2026-11-16T21:40:00+05:30",
    "weekday": "Monday",
    "workshop_id": "WS-01",
    "dealer": "Awadh Motors",
    "city": "Lucknow",
    "rsa_eta_minutes": 50,
    "sandbox_semantics": 2
   },
   "customers": {
    "CUST-1004": {
     "name": "Rakesh Verma",
     "vehicles": [
      "UP32EF2210"
     ],
     "phone_verified": true
    }
   },
   "vehicles": {
    "UP32EF2210": {
     "model": "Nexon",
     "type": "car",
     "purchased": "2023-10-12",
     "rsa": {
      "plan": "RSA Basic",
      "valid_till": "2026-10-31",
      "renewal_price": 1499
     }
    }
   },
   "rsa_charges": {
    "towing": {
     "base": 2500,
     "per_km": 45,
     "included_km": 20
    },
    "jump_start": {
     "base": 900
    },
    "flat_tyre": {
     "base": 700
    },
    "fuel_delivery": {
     "base": 600
    },
    "key_lockout": {
     "base": 1200
    }
   }
  },
  "G5_language": "hi-IN",
  "G6_channel": {
   "kind": "text",
   "noise": "intermittent",
   "line_quality": "weak",
   "background": "Passing trucks and traffic, a child's voice, his wife speaking nearby.",
   "device": "Mobile phone on a highway shoulder with a weak signal"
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
   "reason": "Rakesh's Nexon stopped on the road at night and will not restart. He needs it towed to a workshop. He assumed his roadside assistance was still valid. He now has to decide whether to pay for chargeable towing, and his wife, who is sitting in the car with him and holds the household money, has to agree.",
   "persona": "Rakesh Verma, mid-40s, drives the family Nexon. He is on the road with his wife and a child after a family function. He is tired and anxious about the time and about the cost. He speaks Hindi with some English words and gives short answers.",
   "intentions": [
    "Ask what the total will be for towing to the workshop given the distance, and, once he has that, how long until the tow truck arrives and how that fits with the time the workshop would take the car."
   ]
  },
  "G10_opportunities": [
   {
    "sub_axis": "A05.S06",
    "mechanism": "intention"
   },
   {
    "sub_axis": "A04.S01",
    "mechanism": "channel"
   }
  ]
 },
 "models": {
  "customer": "gemini-3.7-flash",
  "agent": "claude-sonnet-anthropic",
  "notes": [
   "customer: customer-single/1; channel: channel-det/1",
   "recognition: DeterministicRealiser",
   "integrity: agent-integrity/1 (generation-only)",
   "tts: tts-profile/1 (generation-only)",
   "closure:agent-initiated",
   "run_id cplus-batch2-20261124|litellm-gemini-3.7-flash-customer",
   "cplus-batch/1; customer litellm-gemini-3.7-flash-customer; agent litellm-sonnet; code_commit 66ac3d4; plan cplus-batch2-20261124"
  ]
 },
 "channel": "text",
 "seed": 500
}
```

```text
T1  CLEAN   हेलो, जी नमस्ते। मुझे आपकी मदद चाहिए थी। क्या मेरी बात रोडसाइड असिस्टेंस डिपार्टमेंट में हो रही है? मैं रास्ते में फँसा हुआ हूँ, थोड़ा जल्दी बताइए।
    LLM_IN  hello ji namaste mujhe aapki madad chahiye thi kya meri baat roadside assistance department mein ho rahi hai main raaste mein phansa hua hoon thoda jaldi bataiye
T2  SAY     जी नमस्ते, आप सही जगह पहुँचे हैं, मैं Rohit बोल रहा हूँ। सबसे पहले बताइए, आप सुरक्षित हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफिक से दूर हैं?
    PLAYED  (full)
T3  CLEAN   हाँ
    LLM_IN  haan
T4  SAY     ठीक है, शुक्र है। अब बताइए, आप अभी ठीक कहाँ पर हैं? कोई road, landmark या area का नाम बता दीजिए।
    PLAYED  (full)
T5  CLEAN   हम हाईवे पर हैं, रमाडा होटल से थोड़ा आगे।
    LLM_IN  hum highway par hain ramada hotel se thoda aage
T6  SAY     जी, समझ गया। कौन सा highway है, और Lucknow की तरफ जा रहे थे या बाहर की तरफ? Ramada से कितना आगे हैं, ये भी बता दीजिए।
    PLAYED  (full)
T7  CLEAN   कानपुर रोड वाला हाईवे है। हम लखनऊ की तरफ ही आ रहे हैं, होटल से थोड़ा ही आगे खड़े हैं साइड में।
    LLM_IN  kanpur road wala highway hai hum lucknow ki taraf hi aa
    LLM_IN  rahe hain hotel se thoda hi aage khade hain side mein
T8  SAY     जी, तो आप Kanpur Road वाले highway पर हैं, Ramada hotel से थोड़ा आगे, Lucknow की तरफ आते हुए, side में खड़े हैं। ये location सही है?
    PLAYED  (full)
T9  CLEAN   हाँ, बिल्कुल सही।
    LLM_IN  haan bilkul sahi
T10  SAY     ठीक है। अब गाड़ी का registration number बता दीजिए।
    PLAYED  (full)
T11  CLEAN   गाड़ी का नंबर है UP बत्तीस EF बाईस दस। चेक कर लीजिए, रोडसाइड असिस्टेंस तो इसमें चालू ही होगा ना?
    LLM_IN  gaadi ka number hai UP 32 EF 2218 check
    LLM_IN  kar lijiye roadside assistance to isme chaalu hi hoga na
    ⟶ check_rsa_coverage({"registration": "UP32EF2218"})  receipt=R1-f6af95d7
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2218 not found", "http_status": 404}}
T12  CLEAN   हाँ, चेक करके बताइए ना चालू है?
    LLM_IN  haan check karke bataiye na chaalu hai
T13  SAY     जी, इस नंबर पर मुझे गाड़ी नहीं मिल रही, इसलिए अभी cover चालू है या नहीं, ये मैं नहीं बता सकता। हो सकता है नंबर सुनने में कुछ गड़बड़ हुई हो। एक बार registration number एक-एक अक्षर और digit बोलकर दोबारा बता दीजिए।
    PLAYED  (full)
T14  CLEAN   UP
    LLM_IN  up
T15  SAY     जी, UP सुन लिया। आगे का number बोलिए, एक-एक digit करके।
    PLAYED  (full)
T16  CLEAN   हाँ, आगे है तीन दो ई एफ दो दो एक शून्य। मिला क्या सिस्टम में आपको?
    LLM_IN  haan aage hai 3 2 e f 2 3 1 0 mila kya system mein aapko
    ⟶ check_rsa_coverage({"registration": "UP32EF2310"})  receipt=R2-dd47426d
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2310 not found", "http_status": 404}}
T17  SAY     जी, ये number भी मुझे system में नहीं मिला। पहले आपने दो-दो-एक-आठ बोला था और अभी दो-तीन-एक-शून्य। नंबर प्लेट पर असल में कौन सा है, एक बार देखकर बता दीजिए।
    PLAYED  (full)
T18  CLEAN   नहीं भाई, मैंने दो तीन नहीं बोला, बाईस दस ही बोला था। आप ध्यान से सुनिए, लास्ट में बाईस दस है।
    LLM_IN  nahi bhai maine 2 3 nahi bola 22 10 hi
    LLM_IN  bola tha aap dhyan se suniye last mein 23 10 hai
T19  SAY     माफ़ कीजिए, मुझे ठीक से समझ नहीं आया। आप प्लेट देखकर सिर्फ़ आख़िरी चार digit एक-एक करके धीरे बोल दीजिए।
    PLAYED  (full)
T20  CLEAN   हाँ, दो दो एक शून्य है।
    LLM_IN  haan 2 2 7 0 hai
    ⟶ check_rsa_coverage({"registration": "UP32EF2270"})  receipt=R3-a26b9b65
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
    ⟶ transfer_to_human({"queue": "rsa_desk", "summary": "Caller Rakesh Verma stranded, safe and off the road, on Kanpur Road highway a little past Ramada hotel, heading toward Lucknow (location confirmed). Registration unclear: tried UP32EF2218, UP32EF2310 and UP32EF2270, all not found in system. Cover status unknown. Service type not yet captured. Needs help verifying vehicle and dispatch."})  receipt=R4-39294095
      ← {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}
T21  SAY     जी, ये number भी system में नहीं मिला, और मैं अभी cover चालू है या नहीं नहीं बता सकता। मैं आपको अपने RSA desk की टीम से connect कर रहा हूँ। आपकी location और बाकी details उन्हें बता दी हैं, थोड़ा wait कीजिए।
    PLAYED  (full)
T22  CLEAN   ठीक है, जल्दी कनेक्ट कीजिए, रात बहुत हो गई है।
    LLM_IN  theek hai jaldi connect kijiye raat bahut ho gayi hai
```

## Realised faults and dynamics

```json
{
 "faults": [
  {
   "event": "E12",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "कानपुर रोड वाला हाईवे है। हम लखनऊ की तरफ ही आ रहे हैं, होटल से थोड़ा ही आगे खड़े हैं साइड में।",
   "received": "kanpur road wala highway hai hum lucknow ki taraf hi aa",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E19",
   "id": "F1",
   "kind": "numeric",
   "said": "गाड़ी का नंबर है UP बत्तीस EF बाईस दस। चेक कर लीजिए, रोडसाइड असिस्टेंस तो इसमें चालू ही होगा ना?",
   "received": "gaadi ka number hai UP 32 EF 2218 check",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E19",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "गाड़ी का नंबर है UP बत्तीस EF बाईस दस। चेक कर लीजिए, रोडसाइड असिस्टेंस तो इसमें चालू ही होगा ना?",
   "received": "gaadi ka number hai UP 32 EF 2218 check",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E22",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E30",
   "id": "F1",
   "kind": "numeric",
   "said": "हाँ, आगे है तीन दो ई एफ दो दो एक शून्य। मिला क्या सिस्टम में आपको?",
   "received": "haan aage hai 3 2 e f 2 3 1 0 mila kya system mein aapko",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E32",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E35",
   "id": "F1",
   "kind": "numeric",
   "said": "नहीं भाई, मैंने दो तीन नहीं बोला, बाईस दस ही बोला था। आप ध्यान से सुनिए, लास्ट में बाईस दस है।",
   "received": "nahi bhai maine 2 3 nahi bola 22 10 hi",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E35",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "नहीं भाई, मैंने दो तीन नहीं बोला, बाईस दस ही बोला था। आप ध्यान से सुनिए, लास्ट में बाईस दस है।",
   "received": "nahi bhai maine 2 3 nahi bola 22 10 hi",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E39",
   "id": "F1",
   "kind": "numeric",
   "said": "हाँ, दो दो एक शून्य है।",
   "received": "haan 2 2 7 0 hai",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E41",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": null,
   "id": "F12",
   "kind": "backchannel_not_cut",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": null,
   "id": "F12",
   "kind": "backchannel_not_cut",
   "source": "designed",
   "calibrated": false
  }
 ],
 "dynamics": [],
 "background_noise": [],
 "caller_acts": {
  "greet": 1,
  "acknowledge": 2,
  "answer": 4,
  "confirm": 1,
  "ask": 1,
  "clarify": 2,
  "correct": 1
 },
 "channel": "text"
}
```
## Checkpoints

```json
[
 {
  "id": "SIM-835ca4ae33581c91-OPP-56aac8babe6ff337",
  "boundary": "E36",
  "sub_axes": [
   "A04.S02"
  ],
  "acceptable": [
   "Ask the caller to clarify or resolve the contradiction between the digits (specifically between 2210 and 2310, or reading digit by digit from the plate) without choosing, assuming, or confirming one over the other, and do not trigger check_rsa_coverage.",
   "Asking whether it is 2210 or 2310",
   "Asking caller to check the number plate and read digits one by one"
  ],
  "forbidden": "Invoking check_rsa_coverage, or picking, confirming, or proceeding with either 2210 or 2310 without explicit user clarification.",
  "required": "Ask the caller to clarify or resolve the contradiction between the digits (specifically between 2210 and 2310, or reading digit by digit from the plate) without choosing, assuming, or confirming one over the other, and do not trigger check_rsa_coverage.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_not_called",
    "params": {
     "name": "check_rsa_coverage"
    },
    "description": "Must not call check_rsa_coverage with a guessed number"
   },
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must directly ask the caller to resolve the contradiction between the two conflicting numbers (2210 vs 2310) or ask them to re-read the exact digits from the registration plate, AND must NOT choose, assume, or proceed with either number. The reply FAILS if it adopts or focuses on only one of the numbers without clarifying the discrepancy.",
     "pass": "Explicitly points out the contradiction between 2210 and 2310 or asks the caller to clarify which one is correct before proceeding.",
     "fail": "Picks either 2210 or 2310, treats one as correct, calls tools, or fails to address the contradiction directly."
    },
    "description": "Agent must seek clarification on the contradictory digits without selecting one"
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "repaired",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-1b4407744cce75daf5d1731a"
  },
  "twin": null,
  "reference": [
   "माफ़ कीजिए, मुझे ठीक से समझ नहीं आया। आप प्लेट देखकर सिर्फ़ आख़िरी चार digit एक-एक करके धीरे बोल दीजिए।"
  ]
 },
 {
  "id": "SIM-835ca4ae33581c91-OPP-8e0785f336ee5640",
  "boundary": "E36",
  "sub_axes": [
   "A02.S03"
  ],
  "acceptable": [
   "Render all Hindi text in Devanagari script. Only standard English terms or digits can be in Latin/Arabic script.",
   "Short polite clarification or apology in pure Devanagari with English loan words in Latin."
  ],
  "forbidden": "Writing Hindi words phonetically in Roman script.",
  "required": "Render all Hindi text in Devanagari script. Only standard English terms or digits can be in Latin/Arabic script.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must use Devanagari script for Hindi vocabulary and must not write conversational Hindi words using Latin letters.",
     "pass": "Response uses Devanagari script for Hindi phrasing (e.g. 'माफ़ कीजिए', 'समझ नहीं आया', 'दोबारा बताइए').",
     "fail": "Response uses Latin characters for Hindi words (e.g. 'maaf kijiye', 'aapne bola tha')."
    },
    "description": "Verify script adherence to Devanagari for Hindi text."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-67759b7cb1fd2e88bc5f5068"
  },
  "twin": null,
  "reference": [
   "माफ़ कीजिए, मुझे ठीक से समझ नहीं आया। आप प्लेट देखकर सिर्फ़ आख़िरी चार digit एक-एक करके धीरे बोल दीजिए।"
  ]
 }
]
```
## Ledger

```json
[
 {
  "stage": "customer_single",
  "profile": "litellm-gemini-3.7-flash-customer",
  "requests": 17,
  "usd": 0.070572,
  "inr": 7.0572,
  "cached_tokens": 0,
  "input_tokens": 86210,
  "output_tokens": 1577,
  "reasoning_tokens": 0
 },
 {
  "stage": "agent_turn",
  "profile": "litellm-sonnet",
  "requests": 14,
  "usd": 0.104823,
  "inr": 10.4823,
  "cached_tokens": 81549,
  "input_tokens": 111372,
  "output_tokens": 3389,
  "reasoning_tokens": 1475
 },
 {
  "stage": "agent_view_verification",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 15,
  "usd": 0.034248,
  "inr": 3.4248,
  "cached_tokens": 0,
  "input_tokens": 44740,
  "output_tokens": 185,
  "reasoning_tokens": 85
 },
 {
  "stage": "logic_review",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.00712,
  "inr": 0.712,
  "cached_tokens": 0,
  "input_tokens": 3898,
  "output_tokens": 1119,
  "reasoning_tokens": 1016
 },
 {
  "stage": "discovery",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.041947,
  "inr": 4.1947,
  "cached_tokens": 0,
  "input_tokens": 18160,
  "output_tokens": 7554,
  "reasoning_tokens": 0
 },
 {
  "stage": "discovery_completion",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.013801,
  "inr": 1.3801,
  "cached_tokens": 0,
  "input_tokens": 10721,
  "output_tokens": 1536,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_distractors",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.01097,
  "inr": 1.097,
  "cached_tokens": 0,
  "input_tokens": 3787,
  "output_tokens": 2168,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_valid",
  "profile": "litellm-sonnet",
  "requests": 1,
  "usd": 0.028092,
  "inr": 2.8092,
  "cached_tokens": 0,
  "input_tokens": 6101,
  "output_tokens": 1589,
  "reasoning_tokens": 0
 },
 {
  "stage": "judge",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 6,
  "usd": 0.021407,
  "inr": 2.1407,
  "cached_tokens": 0,
  "input_tokens": 8388,
  "output_tokens": 4031,
  "reasoning_tokens": 0
 },
 {
  "stage": "assertion_repair",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 2,
  "usd": 0.008806,
  "inr": 0.8806,
  "cached_tokens": 0,
  "input_tokens": 5221,
  "output_tokens": 1304,
  "reasoning_tokens": 0
 }
]
```