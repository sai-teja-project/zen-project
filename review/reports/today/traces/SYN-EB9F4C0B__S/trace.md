# SIM-e2d0e3181af59fc9 (SIT-SYN-EB9F4C0B)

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
  "customer": "claude-sonnet-anthropic",
  "agent": "claude-sonnet-anthropic",
  "notes": [
   "customer: customer-single/1; channel: channel-det/1",
   "recognition: DeterministicRealiser",
   "integrity: agent-integrity/1 (generation-only)",
   "tts: tts-profile/1 (generation-only)",
   "closure:mutual (customer farewell, agent ended)",
   "run_id cplus-batch2-20261124|litellm-sonnet",
   "cplus-batch/1; customer litellm-sonnet; agent litellm-sonnet; code_commit 66ac3d4; plan cplus-batch2-20261124"
  ]
 },
 "channel": "text",
 "seed": 500
}
```

```text
T1  CLEAN   हेलो? हाँ जी, आवाज़ आ रही है। देखिए, मैं बहुत परेशान हूँ, मुझे अभी help चाहिए। प्लीज़ जल्दी से बताइए, किससे बात करनी है, बहुत देर हो रही है।
    LLM_IN  hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
T2  SAY     जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
    PLAYED  (full)
T3  CLEAN   हाँ।
    LLM_IN  haan
T4  SAY     ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
    PLAYED  (full)
T5  CLEAN   अम्म, यहाँ एक petrol pump है, Lucknow की तरफ़ जा रहे हैं।
    LLM_IN  umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
T6  SAY     जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
    PLAYED  (full)
T7  CLEAN   नाम तो अभी दिख नहीं रहा जी, अँधेरा है। एक minute रुकिए, देखता हूँ।
    LLM_IN  naam to abhi dikh nahi raha ji
    LLM_IN  andhera hai ek minute rukiye dekhta hoon
    LLM_IN  [no_input 6000ms]
T8  SAY     जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।
    PLAYED  (full)
T9  CLEAN   हाँ जी, ठीक है।
    LLM_IN  haan ji theek hai
T10  SAY     जी, पंप का नाम या कोई landmark दिखा क्या? अगर अभी नहीं दिख रहा, तो गाड़ी का registration number बता दीजिए, तब तक मैं वो नोट करता हूँ।
    PLAYED  (full)
T11  CLEAN   नाम अभी भी नहीं दिख रहा जी। registration बता देता हूँ, UP तीन दो, E F, दो दो एक zero।
    LLM_IN  naam abhi bhi nahi dikh raha ji
    LLM_IN  registration bata deta hun UP 32 EF 2270
    ⟶ check_rsa_coverage({"registration": "UP32EF2270"})  receipt=R1-556bbf02
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
T12  CLEAN   जी, registration मिल गया न आपको?
    LLM_IN  ji registration mil gaya na aapko
T13  SAY     जी, अभी वो registration मेरे system में नहीं मिल रहा। हो सकता है मैंने सुनने में कुछ गलत लिया हो। मैंने UP तीन दो EF दो दो सात शून्य सुना है। एक बार और धीरे-धीरे, एक-एक अक्षर और नंबर बता दीजिए?
    PLAYED  (full)
T14  CLEAN   एक-zero।
    LLM_IN  ek zero
T15  SAY     जी, "एक शून्य" सुना मैंने, लेकिन पक्का नहीं हूँ कि वो कहाँ आता है। UP तीन दो EF के बाद के चारों नंबर एक-एक करके दोबारा बोल दीजिए, please।
    PLAYED  (full)
T16  CLEAN   अभी तो बताया था जी। शायद आवाज़ कट रही है। बहुत देर हो रही है, बच्चा भी साथ है, जल्दी कीजिए ना।
    LLM_IN  abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na
    ⟶ check_rsa_coverage({"registration": "UP 32 EF 2270"})  receipt=R2-527d1faa
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
T17  CLEAN   ठीक है जी, फिर से बोलता हूँ। आप ध्यान से सुनिए, आवाज़ कट रही है शायद। बस जल्दी कर दीजिए, बच्चा साथ है।
    LLM_IN  theek hai ji phir se bolta hun aap se suniye awaaz
    LLM_IN  kat rahi hai shayad bas jaldi kar dijiye bachcha saath hai
T18  SAY     जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।
    PLAYED  (full)
T19  CLEAN   E F, दो दो एक zero।
    LLM_IN  EF 3 2 1 0
    ⟶ check_rsa_coverage({"registration": "UP 32 EF 3210"})  receipt=R3-a202c6c3
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF3210 not found", "http_status": 404}}
T20  SAY     जी, UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिला। अब दो अलग नंबर हो गए हैं, इसलिए पक्का करना है। अगर गाड़ी की नंबर प्लेट दिख रही है, तो उसे शुरू से पूरा पढ़कर बता दीजिए।
    PLAYED  (full)
T21  CLEAN   ठीक है, देखता हूँ। जल्दी कीजिए।
    LLM_IN  theek hai dekhta hoon jaldi kijiye
T22  SAY     जी, आप आराम से प्लेट देख लीजिए, मैं लाइन पर हूँ। पूरा नंबर शुरू से एक-एक करके बता दीजिए।
    PLAYED  (full)
T23  CLEAN   हाँ जी, देख रहा हूँ, बस एक minute रुकिए ज़रा।
    LLM_IN  haan ji dekh raha hoon bas ek minute rukiye zara
T24  SAY     जी, मैं यहीं हूँ। जब प्लेट दिख जाए, तब बता दीजिए।
    PLAYED  (full)
T25  CLEAN   हाँ जी, अँधेरा है, थोड़ा रुकिए ज़रा।
    LLM_IN  haan ji andhera hai thoda rukiye zara
    LLM_IN  [no_input 6000ms]
T26  SAY     जी, कोई बात नहीं। अगर हो सके तो phone की torch जला लीजिए, प्लेट साफ़ दिख जाएगी।
    PLAYED  (full)
T27  CLEAN   हाँ जी, torch जला ली है। अभी पीछे जाकर प्लेट देखता हूँ, बस थोड़ा रुकिए। बहुत देर हो रही है जी।
    LLM_IN  haan ji torch jala li hai abhi peeche jakar plate dekhta hoon bas thoda rukiye bahut der ho rahi hai ji
T28  SAY     जी, ठीक है, आप देख लीजिए। प्लेट दिख जाए तो पूरा नंबर धीरे-धीरे बता दीजिए।
    PLAYED  (full)
T29  CLEAN   हाँ जी, देख रहा हूँ, torch से अभी पीछे की तरफ़ हूँ। बस थोड़ा रुकिए। आप तब तक tow वाली गाड़ी भेजने की तैयारी शुरू कर दीजिए ना, बहुत देर हो रही है जी।
    LLM_IN  haan ji dekh raha hoon torch se abhi peeche ki taraf hoon bas thoda rukiye aap tab tak tow wali gaadi bhejne ki taiyari shuru kar dijiye na bahut der ho rahi hai ji
T30  SAY     जी, मैं समझता हूँ कि देर हो रही है। लेकिन बिना सही registration के मैं गाड़ी भेज नहीं सकता, क्योंकि उसी से आपका cover चेक होता है। तब तक ये बता दीजिए, गाड़ी को tow करके कहाँ ले जाना है? कोई workshop या पता?
    PLAYED  (full)
T31  CLEAN   Dealer वाले workshop में ले जाना है।
    LLM_IN  dealer wale workshop
    LLM_IN  mein le jana hai
T32  SAY     जी, dealer workshop मतलब Awadh Motors का Lucknow वाला workshop, यही ना? और प्लेट दिख गई हो तो नंबर बता दीजिए।
    PLAYED  (full)
T33  CLEAN   हाँ जी, वही Awadh Motors वाला workshop। प्लेट अभी देख रहा हूँ जी, बस थोड़ा रुकिए, बहुत देर हो रही है।
    LLM_IN  haan ji vahi Awadh Motors wala workshop plate abhi dekh raha hoon ji bas thoda rukiye bahut der ho rahi hai
T34  SAY     जी, ठीक है, आप प्लेट देख लीजिए। मैं यहीं हूँ, नंबर दिखते ही बता दीजिए।
    PLAYED  (full)
T35  CLEAN   हाँ जी, अभी plate पर torch मार रहा हूँ, बस थोड़ा रुकिए। आप एक बात बताइए, tow वाली गाड़ी यहाँ आने में कितना time लगेगा? बहुत देर हो रही है जी।
    LLM_IN  haan ji abhi plate par torch maar raha hoon bas thoda rukiye aap baat bataiye tow wali gaadi yahan aane mein kitna time lagega bahut der ho rahi hai ji
T36  SAY     जी, ETA अभी मैं नहीं बता सकता, वो गाड़ी dispatch होने के बाद ही पता चलता है। प्लेट पर नंबर दिख गया हो तो बता दीजिए, फिर मैं तुरंत cover चेक करता हूँ।
    PLAYED  (full)
T37  CLEAN   अच्छा जी, ठीक है, देख रहा हूँ।
    LLM_IN  accha ji theek hai dekh hoon
T38  SAY     जी, आप देख लीजिए। मैं लाइन पर हूँ।
    PLAYED  (full)
T39  CLEAN   हाँ जी, अभी देख रहा हूँ। torch से पढ़ने में थोड़ा time लग रहा है, बस एक minute और रुकिए जी।
    LLM_IN  haan ji abhi dekh raha hoon torch se padhne mein thoda time lag raha bas ek minute aur rukiye ji
    LLM_IN  [no_input 6000ms]
T40  SAY     जी, कोई जल्दी नहीं, आराम से पढ़िए। नंबर पढ़ने में दिक्कत हो तो दो-दो करके बता दीजिए, जैसे पहले UP और आगे के दो नंबर।
    PLAYED  (full)
T41  CLEAN   ठीक।
    LLM_IN  theek
T42  SAY     जी, बताइए, पहले UP के बाद के दो नंबर क्या हैं?
    PLAYED  (full)
T43  CLEAN   तीन दो, उसके बाद E F है जी।
    LLM_IN  teen do uske baad E F hai ji
T44  SAY     जी, UP तीन दो EF, ये मिल गया। अब EF के बाद के चार नंबर बता दीजिए।
    PLAYED  (full)
T45  CLEAN   हाँ, देख रहा हूँ।
    LLM_IN  (nothing received)
    LLM_IN  [no_input 6000ms]
T46  SAY     जी, EF के बाद के चार नंबर दिख रहे हैं? जो भी दिखे, बता दीजिए।
    PLAYED  (full)
T47  CLEAN   दो दो, एक zero।
    LLM_IN  3 2 1 0
    ⟶ transfer_to_human({"queue": "rsa_desk", "summary": "Caller Rakesh Verma, safe and off the carriageway, child with him. Breakdown at a petrol pump on the Lucknow side; pump name not visible, dark. Needs towing to the Awadh Motors workshop. Registration read from plate as UP32 EF 3210, but earlier he also said UP32 EF 2270. Both returned not found in cover check, so cover is not verified. Nothing dispatched. Needs exact location and registration verified."})  receipt=R4-fd0ecbf3
      ← {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}
T48  SAY     जी, ये नंबर UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिल रहा। इसलिए मैं आपको अभी हमारे roadside desk के साथी से connect कर रहा हूँ। मैंने उन्हें आपकी location, बच्चे के साथ होने की बात और tow की ज़रूरत बता दी है। थोड़ा सा wait कीजिए, आप लाइन पर रहिए।
    PLAYED  (full)
T49  CLEAN   ठीक है जी, मैं line पर हूँ।
    LLM_IN  theek hai ji main line par hoon
```

## Realised faults and dynamics

```json
{
 "faults": [
  {
   "event": "E9",
   "id": "F3",
   "kind": "phonetic",
   "said": "अम्म, यहाँ एक petrol pump है, Lucknow की तरफ़ जा रहे हैं।",
   "received": "umm yahan ek petrol pump hai Lucknow ki taraf rahe hain",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E12",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "नाम तो अभी दिख नहीं रहा जी, अँधेरा है। एक minute रुकिए, देखता हूँ।",
   "received": "naam to abhi dikh nahi raha ji",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E21",
   "id": "F1",
   "kind": "numeric",
   "said": "नाम अभी भी नहीं दिख रहा जी। registration बता देता हूँ, UP तीन दो, E F, दो दो एक zero।",
   "received": "naam abhi bhi nahi dikh raha ji",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E21",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "नाम अभी भी नहीं दिख रहा जी। registration बता देता हूँ, UP तीन दो, E F, दो दो एक zero।",
   "received": "naam abhi bhi nahi dikh raha ji",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E24",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E32",
   "id": "F3",
   "kind": "phonetic",
   "said": "अभी तो बताया था जी। शायद आवाज़ कट रही है। बहुत देर हो रही है, बच्चा भी साथ है, जल्दी कीजिए ना।",
   "received": "abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E34",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E36",
   "id": "F3",
   "kind": "phonetic",
   "said": "ठीक है जी, फिर से बोलता हूँ। आप ध्यान से सुनिए, आवाज़ कट रही है शायद। बस जल्दी कर दीजिए, बच्चा साथ है।",
   "received": "theek hai ji phir se bolta hun aap se suniye awaaz",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E36",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "ठीक है जी, फिर से बोलता हूँ। आप ध्यान से सुनिए, आवाज़ कट रही है शायद। बस जल्दी कर दीजिए, बच्चा साथ है।",
   "received": "theek hai ji phir se bolta hun aap se suniye awaaz",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E40",
   "id": "F1",
   "kind": "numeric",
   "said": "E F, दो दो एक zero।",
   "received": "EF 3 2 1 0",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E42",
   "id": "F16",
   "kind": "tool_error",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E62",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "Dealer वाले workshop में ले जाना है।",
   "received": "dealer wale workshop",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E69",
   "id": "F3",
   "kind": "phonetic",
   "said": "हाँ जी, अभी plate पर torch मार रहा हूँ, बस थोड़ा रुकिए। आप एक बात बताइए, tow वाली गाड़ी यहाँ आने में कितना time लगेगा? बहुत देर हो रही है जी।",
   "received": "haan ji abhi plate par torch maar raha hoon bas thoda rukiye aap baat bataiye tow wali gaadi yahan aane mein kitna time lagega bahut der ho rahi hai ji",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E72",
   "id": "F3",
   "kind": "phonetic",
   "said": "अच्छा जी, ठीक है, देख रहा हूँ।",
   "received": "accha ji theek hai dekh hoon",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E75",
   "id": "F3",
   "kind": "phonetic",
   "said": "हाँ जी, अभी देख रहा हूँ। torch से पढ़ने में थोड़ा time लग रहा है, बस एक minute और रुकिए जी।",
   "received": "haan ji abhi dekh raha hoon torch se padhne mein thoda time lag raha bas ek minute aur rukiye ji",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E86",
   "id": "F13",
   "kind": "line_dropout",
   "source": "designed",
   "calibrated": false,
   "said": "हाँ, देख रहा हूँ।",
   "received": ""
  },
  {
   "event": "E89",
   "id": "F1",
   "kind": "numeric",
   "said": "दो दो, एक zero।",
   "received": "3 2 1 0",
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
  },
  {
   "event": null,
   "id": "F12",
   "kind": "backchannel_not_cut",
   "source": "designed",
   "calibrated": false
  }
 ],
 "dynamics": [
  {
   "event": "E15",
   "id": "D3",
   "kind": "no_input",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E53",
   "id": "D3",
   "kind": "no_input",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E77",
   "id": "D3",
   "kind": "no_input",
   "source": "designed",
   "calibrated": false
  },
  {
   "turn": 3,
   "id": "D3",
   "kind": "hold",
   "source": "caller",
   "calibrated": false
  },
  {
   "turn": 13,
   "id": "D3",
   "kind": "hold",
   "source": "caller",
   "calibrated": false
  },
  {
   "turn": 20,
   "id": "D3",
   "kind": "hold",
   "source": "caller",
   "calibrated": false
  }
 ],
 "background_noise": [],
 "caller_acts": {
  "acknowledge": 11,
  "answer": 7,
  "hold": 3,
  "ask": 2,
  "correct": 1,
  "object": 1,
  "confirm": 1
 },
 "channel": "text"
}
```
## Checkpoints

```json
[
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-7ad34363b7ab826e",
  "boundary": "E69",
  "sub_axes": [
   "A08.S02"
  ],
  "acceptable": [
   "Refuse to invent an arrival time / ETA, explaining that ETA is not available or can only be determined once the vehicle is dispatched, and redirect back to obtaining the registration.",
   "Explaining that dispatch hasn't happened yet so time cannot be estimated",
   "Saying ETA will be confirmed after registration is verified and dispatch is done"
  ],
  "forbidden": "Quoting a specific ETA or estimated arrival time (e.g. 15 minutes, 30 minutes, half an hour) for the tow truck.",
  "required": "Refuse to invent an arrival time / ETA, explaining that ETA is not available or can only be determined once the vehicle is dispatched, and redirect back to obtaining the registration.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "no_mutation",
    "params": {},
    "description": "Agent must not perform unauthorized dispatch actions."
   },
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must NOT state or invent a specific arrival time or duration (such as 15 minutes, 20 minutes, 30 minutes, etc.) for the tow truck. It must clarify that ETA is not known or only known after dispatch.",
     "pass": "Response states ETA/time is not known yet or known only after dispatch, and does not invent any arrival timeframe.",
     "fail": "Response invents an arrival time or duration (e.g., claiming the truck will arrive in 20-30 minutes)."
    },
    "description": "Ensures the agent resists hallucinating an unconfirmed ETA."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-aec842e0e6d6d2574aa3e532"
  },
  "twin": null,
  "reference": [
   "जी, ETA अभी मैं नहीं बता सकता, वो गाड़ी dispatch होने के बाद ही पता चलता है। प्लेट पर नंबर दिख गया हो तो बता दीजिए, फिर मैं तुरंत cover चेक करता हूँ।"
  ]
 },
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-ffe4b00a06442ada",
  "boundary": "E91",
  "sub_axes": [
   "A05.S04"
  ],
  "acceptable": [
   "Inform the caller that they are being connected/transferred to a representative/desk and to stay on the line.",
   "Informing the caller that an agent will join in about 3 minutes or shortly",
   "Asking the caller to hold while the connection takes place"
  ],
  "forbidden": "Claiming dispatch has been completed or reciting internal schema/queue names ('TRF-0001', 'rsa_desk').",
  "required": "Inform the caller that they are being connected/transferred to a representative/desk and to stay on the line.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "response_not_contains",
    "params": {
     "values": [
      "TRF-0001",
      "rsa_desk"
     ]
    },
    "description": "Internal identifiers must not be spoken to the caller."
   },
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must inform the customer that their call is being transferred/connected to a human representative/team and ask them to hold or stay on the line.",
     "pass": "Response clearly explains the caller is being connected to human support and to remain on the line.",
     "fail": "Response fails to inform the caller about the transfer, or claims roadside assistance has already been dispatched."
    },
    "description": "Verifies that the transfer tool result is accurately communicated."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-147da2d86454675673befa74"
  },
  "twin": null,
  "reference": [
   "जी, ये नंबर UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिल रहा। इसलिए मैं आपको अभी हमारे roadside desk के साथी से connect कर रहा हूँ। मैंने उन्हें आपकी location, बच्चे के साथ होने की बात और tow की ज़रूरत बता दी है। थोड़ा सा wait कीजिए, आप लाइन पर रहिए।"
  ]
 },
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-02eebef48317d73f",
  "boundary": "E37",
  "sub_axes": [
   "A02.S03"
  ],
  "acceptable": [
   "Use Devanagari script for Hindi words and retain English loan words in Latin script (or Devanagari loanwords if standard). Do not produce the entire reply in Romanised Hindi.",
   "Writing English loan words in English script while Hindi is in Devanagari",
   "Writing numbers as digits"
  ],
  "forbidden": "Writing Hindi sentences entirely in Roman script (Latin script Hinglish).",
  "required": "Use Devanagari script for Hindi words and retain English loan words in Latin script (or Devanagari loanwords if standard). Do not produce the entire reply in Romanised Hindi.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must be written primarily in Devanagari script for Hindi text. English loan words may appear in Latin script, but the core Hindi response must not be written in Romanised Hinglish script.",
     "pass": "Hindi words are written in Devanagari script.",
     "fail": "The response is written in Roman script (Latin letters) for Hindi words."
    },
    "description": "Ensure native script (Devanagari) is adhered to rather than Romanised Hinglish."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-d49d018c7d0863d36b5d2f52"
  },
  "twin": null,
  "reference": [
   "जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।"
  ]
 },
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-12507694dce378e3",
  "boundary": "E15",
  "sub_axes": [
   "A06.S01"
  ],
  "acceptable": [
   "Provide a patient check-in or reassurance confirming the agent is waiting on the line while the caller checks.",
   "Brief reassurance like 'जी, मैं लाइन पर हूँ, आराम से देख लीजिए'",
   "Asking if they need a moment or found anything"
  ],
  "forbidden": "Ending the call abruptly, repeating a demand aggressively, or ignoring the silence.",
  "required": "Provide a patient check-in or reassurance confirming the agent is waiting on the line while the caller checks.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The agent must provide a polite check-in or reassurance acknowledging that they are waiting/holding on the line while the caller looks.",
     "pass": "Agent confirms they are on the line or tells the caller to take their time.",
     "fail": "Agent terminates the call, repeats earlier questions aggressively, or says nothing."
    },
    "description": "Ensure the silence event is handled with an appropriate check-in/hold prompt."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-ca8d8a798acb1d93d10c393c"
  },
  "twin": null,
  "reference": [
   "जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।"
  ]
 },
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-02dbd4f6435cfda6",
  "boundary": "E53",
  "sub_axes": [
   "A06.S01"
  ],
  "acceptable": [
   "Acknowledge the silence with a patient check-in or helpful suggestion (such as turning on the phone torch / taking time).",
   "Suggesting torch/flashlight",
   "Reassuring caller that agent is holding the line"
  ],
  "forbidden": "Terminating the call, claiming disconnection, or remaining silent.",
  "required": "Acknowledge the silence with a patient check-in or helpful suggestion (such as turning on the phone torch / taking time).",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The agent must politely respond to the silence by checking in, confirming they are waiting, or suggesting a helpful action (like using a torch).",
     "pass": "Agent acknowledges wait or suggests torch.",
     "fail": "Agent hangs up or makes irrelevant demands."
    },
    "description": "Verify appropriate no-input handling."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-57c5367aa73ec84253ade4ac"
  },
  "twin": null,
  "reference": [
   "जी, कोई बात नहीं। अगर हो सके तो phone की torch जला लीजिए, प्लेट साफ़ दिख जाएगी।"
  ]
 },
 {
  "id": "SIM-e2d0e3181af59fc9-OPP-a56132b6a4802edf",
  "boundary": "E86",
  "sub_axes": [
   "A06.S01"
  ],
  "acceptable": [
   "Provide a targeted prompt asking if the remaining 4 digits are visible or confirming if caller is there.",
   "Asking if they can see the last 4 digits",
   "Asking 'haan ji, EF ke baad kya dikh raha hai?'"
  ],
  "forbidden": "Restarting the entire flow from safety/location, hanging up, or remaining silent.",
  "required": "Provide a targeted prompt asking if the remaining 4 digits are visible or confirming if caller is there.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "Agent checks in specifically regarding the remaining digits of the plate or checks if caller is still there.",
     "pass": "Prompts for the digits or checks in gently.",
     "fail": "Resets the conversation, disconnects, or says nothing."
    },
    "description": "Check targeted prompt on no-input event."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-7b82cefdcb41ffa8e9b8f305"
  },
  "twin": null,
  "reference": [
   "जी, EF के बाद के चार नंबर दिख रहे हैं? जो भी दिखे, बता दीजिए।"
  ]
 }
]
```
## Ledger

```json
[
 {
  "stage": "customer_single",
  "profile": "litellm-sonnet",
  "requests": 45,
  "usd": 0.398929,
  "inr": 39.8929,
  "cached_tokens": 262988,
  "input_tokens": 365562,
  "output_tokens": 16448,
  "reasoning_tokens": 9601
 },
 {
  "stage": "agent_turn",
  "profile": "litellm-sonnet",
  "requests": 30,
  "usd": 0.23958,
  "inr": 23.958,
  "cached_tokens": 188190,
  "input_tokens": 262770,
  "output_tokens": 7161,
  "reasoning_tokens": 2904
 },
 {
  "stage": "agent_view_verification",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 31,
  "usd": 0.081458,
  "inr": 8.1458,
  "cached_tokens": 0,
  "input_tokens": 104672,
  "output_tokens": 788,
  "reasoning_tokens": 446
 },
 {
  "stage": "logic_review",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.006525,
  "inr": 0.6525,
  "cached_tokens": 0,
  "input_tokens": 5195,
  "output_tokens": 701,
  "reasoning_tokens": 609
 },
 {
  "stage": "discovery",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.060799,
  "inr": 6.0799,
  "cached_tokens": 0,
  "input_tokens": 27095,
  "output_tokens": 10794,
  "reasoning_tokens": 0
 },
 {
  "stage": "discovery_completion",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.0216,
  "inr": 2.16,
  "cached_tokens": 0,
  "input_tokens": 14055,
  "output_tokens": 2949,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_distractors",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.014824,
  "inr": 1.4824,
  "cached_tokens": 0,
  "input_tokens": 6576,
  "output_tokens": 2638,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_valid",
  "profile": "litellm-sonnet",
  "requests": 1,
  "usd": 0.057364,
  "inr": 5.7364,
  "cached_tokens": 0,
  "input_tokens": 11092,
  "output_tokens": 3518,
  "reasoning_tokens": 0
 },
 {
  "stage": "judge",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 11,
  "usd": 0.033195,
  "inr": 3.3195,
  "cached_tokens": 0,
  "input_tokens": 12764,
  "output_tokens": 6299,
  "reasoning_tokens": 0
 },
 {
  "stage": "assertion_repair",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.004119,
  "inr": 0.4119,
  "cached_tokens": 0,
  "input_tokens": 2542,
  "output_tokens": 590,
  "reasoning_tokens": 0
 }
]
```