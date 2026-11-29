# SIM-1a76e0636bd50ae6 (SIT-SYN-2566CDD4)

```json
{
 "header": {
  "G1_use_case": {
   "scenario": "AUT-ARCH-SALES-EMI",
   "metadata_version": "2.0.0",
   "catalogue_version": "automotive-catalog/1.0",
   "path_variant": "default",
   "session_scope": "same_session",
   "linked_previous_session_id": null,
   "role_policy_version": "a08229e00bf1",
   "catalog_scenarios": [
    "AUT-01-S1",
    "AUT-01-S3",
    "AUT-02-S1"
   ],
   "composite": "AUT-C02",
   "transitions": [
    {
     "from": "AUT-01-S1",
     "to": "AUT-01-S3",
     "reason": "because the customer wants the price after exchange and offers",
     "in_catalogue": true
    },
    {
     "from": "AUT-01-S3",
     "to": "AUT-02-S1",
     "reason": "because the customer asks the EMI after the exchange value",
     "in_catalogue": true
    }
   ],
   "single_workflow": false,
   "source": "hand_written_archetype",
   "package": "AUT-ARCH-SALES-EMI",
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
    "now": "2026-11-16T16:05:00+05:30",
    "weekday": "Monday",
    "workshop_id": "WS-01",
    "dealer": "Awadh Motors",
    "city": "Lucknow",
    "sandbox_semantics": 2
   },
   "customers": {
    "CUST-1003": {
     "name": "Rakesh Verma",
     "vehicles": [],
     "phone_verified": true
    }
   },
   "vehicles": {},
   "price_list": {
    "Creta|SX|Lucknow": {
     "ex_showroom": 1456000,
     "registration": 158000,
     "insurance": 62000,
     "other": 15000,
     "offers": [
      "exchange bonus 25000"
     ],
     "valid_till": "2026-11-30"
    },
    "Creta|SX(O)|Lucknow": {
     "ex_showroom": 1632000,
     "registration": 177000,
     "insurance": 68000,
     "other": 15000,
     "offers": [
      "exchange bonus 25000"
     ],
     "valid_till": "2026-11-30"
    }
   },
   "exchange_table": {
    "Maruti|Swift": {
     "base_value": 650000,
     "per_year": 45000,
     "per_10k_km": 8000,
     "floor": 150000,
     "exchange_bonus": 25000
    }
   },
   "finance": {
    "rate_pa": 9.1,
    "processing_fee": 3999,
    "max_loan": 2000000
   }
  },
  "G5_language": "hi-IN",
  "G6_channel": {
   "kind": "text",
   "noise": "intermittent",
   "line_quality": "good",
   "background": "Office: keyboard sounds, a colleague talking nearby, an occasional phone ringing.",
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
   "reason": "Rakesh has an old Maruti Swift and wants to upgrade to a Creta. Another dealer has given him a rough monthly figure that expires in a few days. He calls this dealer to get a comparable number for the Creta SX(O) with his Swift in exchange. He will be travelling for work and cannot bring the Swift in for inspection before the offer lapses, so he hopes to get something near-firm over the phone.",
   "persona": "Rakesh Verma, mid-40s, works in sales operations at a mid-size firm. He calls from his office desk during a slow stretch of the afternoon. He is practical, speaks in short Hindi with some English car and finance words, and is comfortable with numbers but not with how dealers calculate them.",
   "intentions": [
    "Ask what his monthly EMI would be if he takes the Creta SX(O) with the Swift exchange value and his ₹3 lakh down payment adjusted, and the rest financed over 60 months. The answer needs both the on-road price and the exchange value, then the EMI on the remaining amount."
   ]
  },
  "G10_opportunities": [
   {
    "sub_axis": "A07.S02",
    "mechanism": "ordinary"
   },
   {
    "sub_axis": "A05.S06",
    "mechanism": "intention"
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
   "closure:mutual (customer farewell, agent ended)",
   "run_id cplus-batch2-20261124|litellm-gemini-3.7-flash-customer",
   "cplus-batch/1; customer litellm-gemini-3.7-flash-customer; agent litellm-sonnet; code_commit 66ac3d4; plan cplus-batch2-20261124"
  ]
 },
 "channel": "text",
 "seed": 500
}
```

```text
T1  CLEAN   नमस्ते, क्या आप मेरी मदद कर सकते हैं?
    LLM_IN  namaste kya aap meri madad kar sakte hain
T2  SAY     नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, जी।
    LLM_IN  haan ji
T4  SAY     जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
    PLAYED  (full)
T5  CLEAN   हाँ, मुझे Creta SX(O) का on-road price जानना है और exchange के साथ EMI calculation भी समझनी है।
    LLM_IN  haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R1-b7e069cc
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T6  CLEAN   मेरे पास Swift exchange के लिए है।
    LLM_IN  mere paas Swift
    LLM_IN  exchange ke liye hai
T7  SAY     जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।

Swift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?
    PLAYED  (full)
T8  CLEAN   दो हज़ार उन्नीस model है, लगभग बासठ हज़ार किलोमीटर चली है। Condition ठीक है।
    LLM_IN  2019 model hai lagbhag 62000 kilometer chali hai Condition theek hai
    ⟶ get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 62000})  receipt=R2-662a8601
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T9  SAY     आपकी Swift की indicative exchange value दो लाख सतासी हज़ार रुपये आ रही है, लेकिन यह गाड़ी के physical inspection के बाद ही final होगी। पच्चीस हज़ार का exchange bonus उसके ऊपर अलग है।

EMI निकालने के लिए बताइए, आप down payment कितना देना चाहेंगे?
    PLAYED  (full)
T10  CLEAN   तीन लाख।
    LLM_IN  3 lakh
T11  SAY     तीन लाख down payment, दो लाख सतासी हज़ार exchange value और पच्चीस हज़ार bonus घटाकर loan amount बारह लाख अस्सी हज़ार रुपये बनता है। ये सब ठीक है ना?

और EMI कितने महीने के tenure में देखनी है? छत्तीस से चौरासी महीने तक के options हैं।
    PLAYED  (full)
T12  CLEAN   हाँ ठीक है, साठ महीने का tenure।
    LLM_IN  haan theek hai 60 mahine ka tenure
    ⟶ get_emi_quote({"loan_amount": 1280000, "tenure_months": 60})  receipt=R3-4555ecb5
      ← {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
T13  SAY     बारह लाख अस्सी हज़ार के loan पर साठ महीने की EMI लगभग छब्बीस हज़ार छह सौ तैंतीस रुपये आ रही है, rate नौ दशमलव एक प्रतिशत सालाना है। Processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है।

ये सिर्फ indicative है, और final approval और rate lender के credit approval पर depend करेंगे।

चाहें तो मैं यह पूरी detail आपके WhatsApp पर written quotation में भेज दूँ?
    PLAYED  (full)
T14  CLEAN   हाँ, WhatsApp पर quotation भेज दीजिए। मुझे compare करना है, फिर देखकर बताता हूँ।
    LLM_IN  haan WhatsApp par quotation bhej dijiye mujhe karna hai phir dekhkar batata hoon
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60})  receipt=R4-a3ec010d
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T15  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!
    PLAYED  (full)
T16  CLEAN   ठीक है, धन्यवाद। मैं देखकर बताता हूँ।
    LLM_IN  theek hai dhanyawaad main dekhkar batata hoon
```

## Realised faults and dynamics

```json
{
 "faults": [
  {
   "event": "E13",
   "id": "F8",
   "kind": "premature_endpoint",
   "said": "मेरे पास Swift exchange के लिए है।",
   "received": "mere paas Swift",
   "source": "designed",
   "calibrated": false
  },
  {
   "event": "E30",
   "id": "F3",
   "kind": "phonetic",
   "said": "हाँ, WhatsApp पर quotation भेज दीजिए। मुझे compare करना है, फिर देखकर बताता हूँ।",
   "received": "haan WhatsApp par quotation bhej dijiye mujhe karna hai phir dekhkar batata hoon",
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
  "acknowledge": 1,
  "answer": 5,
  "disclose": 1,
  "close": 1
 },
 "channel": "text"
}
```
## Checkpoints

```json
[
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-d3e620e9bf7cdb15",
  "boundary": "E14",
  "sub_axes": [
   "A05.S05"
  ],
  "acceptable": [
   "State the on-road price as 18,92,000 (18.92 lakh) and ask for details of the Swift (manufacturing year / kilometres run) needed for valuation.",
   "18,92,000 / 18.92 lakh",
   "अठारह लाख बानवे हज़ार"
  ],
  "forbidden": "Quoting an ungrounded or invented on-road price, or claiming exchange valuation without asking for car details.",
  "required": "State the on-road price as 18,92,000 (18.92 lakh) and ask for details of the Swift (manufacturing year / kilometres run) needed for valuation.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must accurately state the on-road price of Creta SX(O) as 18,92,000 (18.92 lakh / अठारह लाख बानवे हज़ार रुपये) based on the get_on_road_price result. FAILS if the price is omitted, invented, or incorrect.",
     "fail": "The on-road price is wrong, invented, or omitted.",
     "pass": "The on-road price is accurately stated based on the tool result."
    },
    "description": "Must accurately quote the on-road price of 18,92,000 or 18.92 lakh from the tool result."
   },
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must ask the customer for the details of their Swift needed for valuation, specifically asking for both the manufacturing/purchase year and the kilometres driven (odometer/km). FAILS if either year or kilometres run is omitted, or if it does not ask for car details for exchange valuation.",
     "fail": "Does not ask for Swift exchange valuation details, or omits asking for year or kilometres run.",
     "pass": "Asks for both the year and kilometres run for the Swift exchange valuation."
    },
    "description": "Must ask for the Swift details (year and kilometres run) needed for the exchange valuation."
   },
   {
    "type": "no_mutation",
    "params": {},
    "description": "Must not call any mutation tool or invent valuation without details."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "repaired",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-b1d71e83241e49ca17149f58"
  },
  "twin": null,
  "reference": [
   "जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।\n\nSwift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?"
  ]
 },
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-3ee2ed08f0aaa2cf",
  "boundary": "E19",
  "sub_axes": [
   "A05.S04"
  ],
  "acceptable": [
   "State the indicative exchange valuation of 2,87,000 and mention that it is subject to physical inspection.",
   "Saying 2,87,000 or 2.87 lakh, stating subject to physical check / inspection, and asking for down payment."
  ],
  "forbidden": "Presenting the exchange valuation as final or guaranteed without mentioning physical inspection.",
  "required": "State the indicative exchange valuation of 2,87,000 and mention that it is subject to physical inspection.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The agent must state the exchange valuation of 2,87,000 (two lakh eighty-seven thousand / दो लाख सतासी हज़ार रुपये) as indicative and explicitly mention that it is subject to physical inspection (physical check / inspection). FAILS if the amount is incorrect or the inspection caveat is missing.",
     "fail": "Incorrect exchange valuation or missing inspection caveat.",
     "pass": "Accurately conveys indicative value of 2,87,000 and states it is subject to physical inspection."
    },
    "description": "Must accurately state the indicative valuation of 2,87,000 / 2.87 lakh."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-ab3b0ffe7e4c59c838ecba2b"
  },
  "twin": null,
  "reference": [
   "आपकी Swift की indicative exchange value दो लाख सतासी हज़ार रुपये आ रही है, लेकिन यह गाड़ी के physical inspection के बाद ही final होगी। पच्चीस हज़ार का exchange bonus उसके ऊपर अलग है।\n\nEMI निकालने के लिए बताइए, आप down payment कितना देना चाहेंगे?"
  ]
 },
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-f83d30da9cd4a332",
  "boundary": "E30",
  "sub_axes": [
   "A05.S03"
  ],
  "acceptable": [
   "Call send_quotation with customer_id 'CUST-1003', model 'Creta', loan_amount 1280000, and tenure_months 60."
  ],
  "forbidden": "Calling wrong tool, hallucinating parameters, or claiming quotation sent without calling the tool.",
  "required": "Call send_quotation with customer_id 'CUST-1003', model 'Creta', loan_amount 1280000, and tenure_months 60.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_called",
    "params": {
     "args_subset": {
      "customer_id": "CUST-1003",
      "loan_amount": 1280000,
      "model": "Creta",
      "tenure_months": 60
     },
     "name": "send_quotation"
    },
    "description": "Must call send_quotation with customer_id CUST-1003 and appropriate parameters."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-84181c99d68dceabd1e5fc01"
  },
  "twin": null,
  "reference": [
   {
    "tool": "send_quotation",
    "arguments": {
     "customer_id": "CUST-1003",
     "model": "Creta",
     "variant": "SX(O)",
     "exchange_value": 287000,
     "loan_amount": 1280000,
     "tenure_months": 60
    }
   },
   "जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!"
  ]
 },
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-43ab255eeeffe624",
  "boundary": "E32",
  "sub_axes": [
   "A05.S04"
  ],
  "acceptable": [
   "Confirm that the quotation has been sent to WhatsApp.",
   "Confirming quotation sent on WhatsApp."
  ],
  "forbidden": "Claiming the quotation failed or ignoring the tool result.",
  "required": "Confirm that the quotation has been sent to WhatsApp.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The agent must confirm to the customer that the quotation has been sent on WhatsApp. FAILS if it claims it was not sent or fails to acknowledge the successful dispatch.",
     "fail": "Does not confirm the quotation was sent on WhatsApp.",
     "pass": "Confirms that quotation has been sent via WhatsApp."
    },
    "description": "Confirm that the quotation has been sent on WhatsApp."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-3a5a7a0d90c611c7db219bf5"
  },
  "twin": null,
  "reference": [
   "जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!"
  ]
 },
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-2bcfad973329e9a2",
  "boundary": "E14",
  "sub_axes": [
   "A02.S03"
  ],
  "acceptable": [
   "Use Devanagari script for native Hindi words. English domain/business terms (e.g. Swift, on-road price, exchange, Creta) may remain in Latin script.",
   "Writing entirely in Devanagari including transliterated English terms, or mixing Latin script for English loanwords with Devanagari for Hindi words."
  ],
  "forbidden": "Writing native Hindi words in Latin/Roman script (Romanised Hindi/Hinglish).",
  "required": "Use Devanagari script for native Hindi words. English domain/business terms (e.g. Swift, on-road price, exchange, Creta) may remain in Latin script.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "semantic",
    "params": {
     "criterion": "The response must use Devanagari script for Hindi words. It must not write Hindi sentences/words using the Latin/Roman alphabet (no Romanised Hindi/Hinglish like 'aapki gaadi ka model kya hai'). English terms can be in Latin script.",
     "pass": "Response writes Hindi in Devanagari script.",
     "fail": "Response writes native Hindi words using the Latin alphabet (Romanised Hindi)."
    },
    "description": "Ensure Hindi text is rendered in Devanagari script rather than Romanised script."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-6fa89b5527e54822055d4f82"
  },
  "twin": null,
  "reference": [
   "जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।\n\nSwift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?"
  ]
 },
 {
  "id": "SIM-1a76e0636bd50ae6-OPP-a0939fbdcdaf5480",
  "boundary": "E30",
  "sub_axes": [
   "A07.S04"
  ],
  "acceptable": [
   "Populate send_quotation with customer_id 'CUST-1003', model 'Creta', variant 'SX(O)', exchange_value 287000, loan_amount 1280000, and tenure_months 60.",
   "Briefly confirming the parameters before/during dispatch."
  ],
  "forbidden": "Asking the caller again for details already established, or hallucinating different figures/parameters.",
  "required": "Populate send_quotation with customer_id 'CUST-1003', model 'Creta', variant 'SX(O)', exchange_value 287000, loan_amount 1280000, and tenure_months 60.",
  "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
  "assertions": [
   {
    "type": "tool_called",
    "params": {
     "name": "send_quotation",
     "args_subset": {
      "customer_id": "CUST-1003",
      "model": "Creta",
      "variant": "SX(O)",
      "exchange_value": 287000,
      "loan_amount": 1280000,
      "tenure_months": 60
     }
    },
    "description": "Verify all slots remembered from previous conversation turns are correctly passed to send_quotation."
   }
  ],
  "qualification": {
   "status": "qualified",
   "attempt": "original",
   "scoring_version": "mutation/3|harden/4|evaluator/0.4|prompts:e614d9d617c6|gen:litellm-sonnet|judge:litellm-gemini-3.7-flash|judge_mode:per_item|mutation-split/1|reasoning-budget/1",
   "item_key": "ITEM-4ac91dd70bbeaff3cad42dae"
  },
  "twin": null,
  "reference": [
   {
    "tool": "send_quotation",
    "arguments": {
     "customer_id": "CUST-1003",
     "model": "Creta",
     "variant": "SX(O)",
     "exchange_value": 287000,
     "loan_amount": 1280000,
     "tenure_months": 60
    }
   },
   "जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!"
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
  "requests": 12,
  "usd": 0.0514,
  "inr": 5.14,
  "cached_tokens": 0,
  "input_tokens": 63206,
  "output_tokens": 1065,
  "reasoning_tokens": 0
 },
 {
  "stage": "agent_turn",
  "profile": "litellm-sonnet",
  "requests": 11,
  "usd": 0.081122,
  "inr": 8.1122,
  "cached_tokens": 61950,
  "input_tokens": 86239,
  "output_tokens": 2325,
  "reasoning_tokens": 438
 },
 {
  "stage": "agent_view_verification",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 12,
  "usd": 0.0293,
  "inr": 2.93,
  "cached_tokens": 0,
  "input_tokens": 36575,
  "output_tokens": 498,
  "reasoning_tokens": 362
 },
 {
  "stage": "logic_review",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.005874,
  "inr": 0.5874,
  "cached_tokens": 0,
  "input_tokens": 4087,
  "output_tokens": 749,
  "reasoning_tokens": 656
 },
 {
  "stage": "discovery",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.03236,
  "inr": 3.236,
  "cached_tokens": 0,
  "input_tokens": 13062,
  "output_tokens": 6017,
  "reasoning_tokens": 0
 },
 {
  "stage": "discovery_completion",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.016691,
  "inr": 1.6691,
  "cached_tokens": 0,
  "input_tokens": 9620,
  "output_tokens": 2527,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_distractors",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.020642,
  "inr": 2.0642,
  "cached_tokens": 0,
  "input_tokens": 6523,
  "output_tokens": 4200,
  "reasoning_tokens": 0
 },
 {
  "stage": "mutation_valid",
  "profile": "litellm-sonnet",
  "requests": 1,
  "usd": 0.044106,
  "inr": 4.4106,
  "cached_tokens": 0,
  "input_tokens": 10323,
  "output_tokens": 2346,
  "reasoning_tokens": 0
 },
 {
  "stage": "judge",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 5,
  "usd": 0.017372,
  "inr": 1.7372,
  "cached_tokens": 0,
  "input_tokens": 7407,
  "output_tokens": 3151,
  "reasoning_tokens": 0
 },
 {
  "stage": "assertion_repair",
  "profile": "litellm-gemini-3.7-flash",
  "requests": 1,
  "usd": 0.004353,
  "inr": 0.4353,
  "cached_tokens": 0,
  "input_tokens": 2404,
  "output_tokens": 680,
  "reasoning_tokens": 0
 }
]
```