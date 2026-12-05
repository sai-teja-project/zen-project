# Extracted spoken-language skills — full contents and evidence (agent side only)

Source: `registries/linguistic/colloquial_register.jsonl` — 15,326 native-annotator corrections of LLM **agent** turns,
9 service domains, **no automotive, no customer speech**. Pipeline: deterministic mining (`linguistics/analysis.py`,
`mined_patterns.json`) → an analysis model drafted generalisations citing row ids → `skills.verify` kept a skill only
if ≥2 cited rows exist in that language and its example occurs in them. None of this is native-reviewed.

**Evidence grades used below.** *Empirical*: ≥5 supporting rows and the spoken example occurs verbatim in a cited row
(strict re-check done for this report). *Weakly empirical*: cited rows exist but support <5 or only partial token match
(the original verifier accepted partial token overlap, which is lenient). The **wording of every principle is a model
generalisation**; the counts and examples are the empirical part. Nothing here is general linguistic knowledge asserted
without data, except where a limitation says so.

**How skills reach the author:** prompt v5 `contract.md` section `{{spoken_skills}}` ← `skills.render(lang, max_skills=10)`
(principle's first sentence + one real formal→spoken pair, high confidence first). Independent switches:
`ZEN_SPOKEN_SKILLS=0` removes skills; `ZEN_REGISTER_EXAMPLES=0` removes retrieved examples. Retrieval CLI kept:
`zen colloquial --language ..`; skill CLI: `zen colloquial-skills`.


| language | skills | empirical | weakly empirical | categories with nothing extracted |
|---|---|---|---|---|
| hi-IN | 12 | 9 | 3 | Numbers, dates, amounts |
| ta-IN | 16 | 11 | 5 | Numbers, dates, amounts |
| te-IN | 14 | 5 | 9 | Numbers, dates, amounts |
| kn-IN | 12 | 5 | 7 | Numbers, dates, amounts, Written vs spoken |
| ml-IN | 18 | 14 | 4 | Spoken sentence construction, Numbers, dates, amounts |
| mr-IN | 14 | 4 | 10 | Numbers, dates, amounts |


## hi-IN — 12 skills

Category coverage: Colloquial grammar & morphology 2, Spoken sentence construction 1, Natural code-mixing 1, Register & politeness 1, Pragmatics 1, Confirmations/clarifications/acknowledgements 1, Domain & everyday vocabulary 2, Numbers, dates, amounts 0, Written vs spoken 1, Context-dependent usage 2

**Not extracted for this language:** Numbers, dates, amounts.

### HI-S1 · Colloquial grammar & morphology · Empirical (support 9, model confidence high)
- **Principle:** Replace Sanskritic noun+light-verb phrases (पुष्टि करना, जाँच करना, सत्यापित होना, निर्भर करना, अनुरोध करना) with an English noun/verb stem plus Hindi कर/हो/दे.
- **Use when:** Use X + कर/हो/दे where X is confirm, check, verify, depend, request, collect, coordinate, follow, compare. Keep the Hindi light verb and its tense/aspect (कर रही हूँ, हो गई हैं, कर दूँ).
- **Example:** «ताकि मैं इसकी पुष्टि कर सकूँ» → «ताकि मैं इसे confirm कर दूँ»
  - evidence COL-07264e520b (banking): «इसकी पुष्टि करना चाहेंगे?» → «क्या आप इसे confirm करेंगे?»
  - evidence COL-0a5ac1ca6f (home_services): «स्थिति की पुष्टि करने के लिए» → «status confirm करने के लिए»
  - evidence COL-2cb57bf142 (real_estate): «ताकि मैं इसकी पुष्टि कर सकूँ» → «ताकि मैं इसे confirm कर दूँ»
- **Counterexample / limit:** Not every verb is mixed: COL-65beaa8cb7 keeps Hindi (जानकारी निकालने की कोशिश), COL-1d46344afc uses repair नहीं कर पाए while keeping Hindi पाना, and COL-f128aa1574 uses plain इसे चेक करेगी. The Hindi light verb and grammar stay.

### HI-S2 · Domain & everyday vocabulary · Empirical (support 10, model confidence medium)
- **Principle:** Swap rare Sanskritic nouns/adjectives for everyday Hindi/Urdu-origin words.
- **Use when:** उपचार->इलाज, त्रुटि->गलती, आय->कमाई, आयु->उम्र, पर्याप्त->काफी, ज्ञात->पता, तलाश->ढूँढ, प्राथमिकता->पसंद, तुरंत->फ़ौरन/फटाफट, मौजूदा->अभी वाला/अभी का.
- **Example:** «उपचार, प्रशासनिक सहायता» → «इलाज, बुकिंग में मदद»
  - evidence COL-2fc5c7c6ee (healthcare): «आप उलझन में हैं, उपचार, प्रशासनिक सहायता» → «आपको समझ नहीं आ रहा, इलाज, बुकिंग में मदद»
  - evidence COL-8f750196a0 (home_services): «त्रुटि» → «गलती»
  - evidence COL-db2aa2153d (loans_credit): «आय, आयु, बुनियादी आवश्यकताएं,» → «कमाई, उम्र, कुछ जरूरी चीजें»
- **Counterexample / limit:** Each swap has count 1, so the list is illustrative, not exhaustive. COL-01d593cd10 gives English Because instead of Hindi for चूंकि, so the native swap is not always chosen.

### HI-S3 · Pragmatics · Weakly empirical (support 5, model confidence medium)
- **Principle:** Use plain connectives (क्योंकि, लेकिन, इसके अलावा, और) instead of चूंकि, हालांकि, इसके अतिरिक्त.
- **Use when:** Open reasons with क्योंकि; contrast with लेकिन; add items with इसके अलावा or just और.
- **Example:** «चूंकि ... हालांकि» → «क्योंकि ... लेकिन»
  - evidence COL-a7fc5ea7a4 (loans_credit): «चूंकि, चुकाने की अवधि» → «क्योंकि, लोन चुकाने का समय»
  - evidence COL-7c67beb16c (travel_hospitality): «चूँकि» → «क्योंकि»
  - evidence COL-f2d92aa4db (real_estate): «आपकी सहायता करने में प्रसन्न हूँ, हालांकि, इस समय सीमा के भीतर» → «आपकी मदद करके खुशी होगी, लेकिन, इन timings में»
- **Counterexample / limit:** Evidence is small (5 rows). The corpus shows no spoken connective for sequencing or topic shifts beyond these.

### HI-S4 · Natural code-mixing · Empirical (support 10, model confidence high)
- **Principle:** Process and transaction nouns (request, process, step, status, booking, confirmation, proof) are normally said in English; Devanagari or Latin script both appear.
- **Use when:** Say request/रिक्वेस्ट, प्रोसेस, स्टेप, status, booking, confirmation SMS, ID proof, address proof, documents. Combine with Hindi postpositions: स्टेटमेंट के लिए request, अगला स्टेप.
- **Example:** «आवेदन प्रक्रिया» → «अप्लाई करने का प्रोसेस»
  - evidence COL-fd9b2092af (insurance): «आवेदन प्रक्रिया» → «अप्लाई करने का प्रोसेस»
  - evidence COL-35cd6bfeba (insurance): «क्या प्रक्रिया रहेगी» → «इसका प्रोसेस क्या होगा?»
  - evidence COL-5ca49fe7db (loans_credit): «एप्लीकेशन के अगले चरण» → «फॉर्म का अगला स्टेप»
- **Counterexample / limit:** English is not preferred everywhere: COL-fc07d34015 (ऑर्डर करते हैं vs मँगवाते हैं is a different loan, still Hindi grammar), COL-ad6a136bdc keeps कमरे, COL-4583087c7d keeps Hindi बड़े/बच्चे, COL-2fc5c7c6ee uses इलाज. 48.8% of colloquial lines contain Latin script, so about half stay purely Devanagari.

### HI-S5 · Colloquial grammar & morphology · Weakly empirical (support 5, model confidence medium)
- **Principle:** Loan nouns take Hindi gender/number agreement; request behaves feminine and verbs agree.
- **Use when:** Write की request, request मिली थी, रिक्वेस्ट नहीं दिख रही है; process/स्टेप take masculine: इसका प्रोसेस क्या होगा, फॉर्म का अगला स्टेप.
- **Example:** «हमें ... का अनुरोध मिला था» → «हमें ... की request मिली थी»
  - evidence COL-c90acaaf37 (real_estate): «साइट विज़िट का अनुरोध, सिस्टम में लंबित दिख रहा है,» → «site visit की request / booking, system में pending दिख रही है»
  - evidence COL-6da7b71928 (real_estate): «हमें … का अनुरोध मिला था» → «हमें … की request मिली थी»
  - evidence COL-bd88d71d42 (telecom_internet): «कोई अनुरोध नहीं दिख रहा है, ग्राहक सेवा प्रतिनिधि» → «कोई रिक्वेस्ट नहीं दिख रही है, कस्टमर केयर वाले / कस्टमर केयर एजेंट»
- **Counterexample / limit:** Gender is inferred from the aligned SAID strings only; allotted होती है, parking (COL-b47fad6cb9) shows feminine for parking. Other loan genders are not shown, so do not generalize beyond these.

### HI-S6 · Domain & everyday vocabulary · Weakly empirical (support 10, model confidence high)
- **Principle:** Banking, telecom, loan and insurance terms of art are said in English; Hindi equivalents (चालू खाता, न्यूनतम राशि, सक्रिय, पात्रता, अतिरिक्त लाभ) sound bookish.
- **Use when:** Use current account, minimum amount, balance, active, eligibility, extra benefits/एक्स्ट्रा फायदे, daily limit, annual maintenance charge, stamp duty.
- **Example:** «न्यूनतम राशि; चालू खाता; सक्रिय» → «minimum amount; current account; active»
  - evidence COL-9b0bac4aa5 (banking): «चालू खाता, व्यावसायिक उपयोग» → «Current Account, For business»
  - evidence COL-14bef86a4f (banking): «आपकी जानकारी सत्यापित हो गई है, वर्तमान शेष राशि, चालू खाता» → «आपकी details verify हो गई हैं, अभी का balance, current account»
  - evidence COL-3bb1a72cad (banking): «न्यूनतम राशि, इन आवश्यकताओं के बारे में» → «minimum amount, about these requirements»
- **Counterexample / limit:** Hindi is kept where common: चालू (COL-16a8fdeae8, COL-3259c5a9ba चालू अकाउंट), अभी का balance, पक्का, कमाई, उम्र (COL-db2aa2153d), and COL-ccc4113840 rephrases to सरकार द्वारा लिया जाने वाला शुल्क with Hindi शुल्क.

### HI-S7 · Written vs spoken · Empirical (support 10, model confidence high)
- **Principle:** Formal adverbs and discourse phrases become English or short Hindi, or are dropped.
- **Use when:** आमतौर पर->usually; सामान्य तौर पर->normally; सफलतापूर्वक->successfully or omit (बुक कर दी है); कुछ मामलों में->कभी-कभी; वाकई में->सच में; इस मामले में->in this case.
- **Example:** «सफलतापूर्वक बुक कर दी है» → «बुक कर दी है»
  - evidence COL-075e23af6d (real_estate): «आमतौर पर» → «Usually»
  - evidence COL-337a8789b7 (real_estate): «आमतौर पर,» → «Usually»
  - evidence COL-da892abfc5 (telecom_internet): «ज़रूरी उपकरण, आमतौर पर,» → «Required equipment, Usually»
- **Counterexample / limit:** COL-f45e6dae25 and COL-96670c692e keep an English Successfully, so dropping is not the only option; native Hindi alternatives (कभी-कभी, सच में) show English is not mandatory.

### HI-S8 · Confirmations/clarifications/acknowledgements · Empirical (support 8, model confidence medium)
- **Principle:** For confirming/verifying, say पक्का कर लें, confirm करेंगे, verify हो गई, चेक; avoid सुनिश्चित, पुष्टि, सत्यापित, सत्यापन.
- **Use when:** Ask: क्या आपको पक्का पता है? / क्या आप इसे confirm करेंगे? Report: आपकी details verify हो गई हैं. Name the step: चेकिंग.
- **Example:** «क्या आप सुनिश्चित हैं» → «क्या आपको पक्का पता है?»
  - evidence COL-46320efa42 (healthcare): «सुनिश्चित करें» → «पक्का कर लें»
  - evidence COL-f292f66880 (e_commerce): «क्या आप सुनिश्चित हैं» → «क्या आपको पक्का पता है?»
  - evidence COL-07264e520b (banking): «इसकी पुष्टि करना चाहेंगे?» → «क्या आप इसे confirm करेंगे?»
- **Counterexample / limit:** confirm_verify is only 35 of 768 segments, mostly banking. COL-6a48a93200 keeps पहचान verify in English while the rest is also English (need to verify your identity), so the sentence frame can swing fully into English; do not assume a fixed template.

### HI-S9 · Register & politeness · Empirical (support 8, model confidence medium)
- **Principle:** Politeness stays at the आप level but drops ornate courtesy formulae for simple direct wording.
- **Use when:** बेझिझक पूछें->आप पूछ सकते हैं / खुलकर; आभारी हैं->धन्यवाद / बहुत thanks; आपकी सुविधा पर निर्भर->जैसा आपको ठीक लगे; आपको आश्वस्त करना चाहता हूँ->I want to reassure you; सहायता करने में प्रसन्न->मदद करके खुशी होगी; उलझन में->समझ नहीं आ रहा.
- **Example:** «आपकी सुविधा पर निर्भर करता है» → «जैसा आपको ठीक लगे»
  - evidence COL-1ba7d4d8da (real_estate): «उत्सुक हैं, बेझिझक पूछें» → «इंतज़ार है / looking forward to, आप पूछ सकते हैं»
  - evidence COL-59859981f7 (e_commerce): «बेझिझक» → «खुलकर»
  - evidence COL-5b1f1d7b06 (real_estate): «आभारी हैं» → «धन्यवाद / बहुत thanks»
- **Counterexample / limit:** The evidence keeps आप and respectful verb forms throughout (क्या आप ... करेंगे); no corrections lower the honorific to तुम. COL-6c642721d4 uses Wait करने के लिए thanks, which is a very casual mixed thanks and should be used sparingly.

### HI-S10 · Spoken sentence construction · Empirical (support 8, model confidence medium)
- **Principle:** Replace abstract noun-heavy phrases (उपलब्धता, प्रगति पर है, शामिल हैं, रुचि रखते हैं, संख्या) with short concrete verb sentences.
- **Use when:** कोई उपलब्धता नहीं दिख रही->कोई कमरा खाली नहीं है; दो कमरों की उपलब्धता->दो कमरे खाली हैं या नहीं; उपलब्धता->समय मिलना; प्रगति पर है->काम चल रहा है; शामिल हैं->उसमें दिए गए हैं; रुचि रखते हैं->पसंद है; प्रति कमरे ... संख्या->हर कमरे में कितने बड़े और कितने बच्चे होंगे. Also drop की/के/का chains.
- **Example:** «कोई उपलब्धता नहीं दिखा रहा है» → «कोई कमरा खाली नहीं है»
  - evidence COL-ad6a136bdc (travel_hospitality): «दो कमरों की उपलब्धता» → «दो कमरे खाली हैं या नहीं»
  - evidence COL-9272b94508 (travel_hospitality): «कोई उपलब्धता नहीं दिखा रहा है» → «कोई कमरा खाली नहीं है»
  - evidence COL-b5dcd2a59b (healthcare): «उपलब्धता» → «समय मिलना»
- **Counterexample / limit:** Dropped-word counts (की 46, के 44, का 28) come from aligned segments including English replacements, so they partly measure code-switching, not pure Hindi shortening. Some rows keep a noun phrase in English instead (COL-3bad836d73 daily limit).

### HI-S11 · Context-dependent usage · Empirical (support 9, model confidence medium)
- **Principle:** Money, time and quantity words go informal: महीने भर की खपत, काम वाले दिन, पक्की तारीख, extra paise/money, but formal fee labels stay as English charge/fee.
- **Use when:** Use: मासिक->महीने भर की; व्यावसायिक दिन->काम वाले दिन / working days; निश्चित->पक्की; अतिरिक्त चार्जेस->extra money / एक्स्ट्रा पैसे; वर्तमान बैलेंस->अभी का balance; शुल्क->fee/charge for named fees.
- **Example:** «अतिरिक्त शुल्क» → «एक्स्ट्रा पैसे»
  - evidence COL-66e6b18747 (home_services): «मासिक खपत» → «महीने भर की खपत»
  - evidence COL-9e1462fb0c (travel_hospitality): «व्यावसायिक दिन» → «Working days। / काम वाले दिन।»
  - evidence COL-0a8a4fd037 (travel_hospitality): «निश्चित तारीख» → «पक्की तारीख / किस तारीख को»
- **Counterexample / limit:** Named fees keep a label (Annual maintenance charge COL-f70b614e0e, small fee COL-c0c76c4f03), so use पैसे only for generic extra cost; COL-b39bc33c3a also uses पैसे देने पड़ सकते हैं in telecom.

### HI-S12 · Context-dependent usage · Empirical (support 9, model confidence low)
- **Principle:** Code-mixing density varies by domain: banking, telecom, insurance, loans, real estate and home services lean on English technical terms; travel and healthcare lean on plain Hindi with English only for specific items.
- **Use when:** In banking/telecom use English product and process words. In travel/hospitality use Hindi for rooms, dates, stay (कमरे खाली, किस होटल में रुकने वाले हैं) with English for extra bed, check, payment dispute. In healthcare use इलाज, पैकेज, with test names in English.
- **Example:** «जिस होटल में ठहरने वाले हैं» → «आप किस होटल में रुकने वाले हैं»
  - evidence COL-9b0bac4aa5 (banking): «चालू खाता, व्यावसायिक उपयोग» → «Current Account, For business»
  - evidence COL-3bb1a72cad (banking): «न्यूनतम राशि, इन आवश्यकताओं के बारे में» → «minimum amount, about these requirements»
  - evidence COL-92a6d7537b (telecom_internet): «सक्रिय» → «Active»
- **Counterexample / limit:** The domain contrast is impressionistic from sampled rows; healthcare has only 21 entries, e_commerce 25, loans 28, so conclusions for those are weak. Travel (129 entries) also uses heavy English (COL-6c642721d4, COL-948c616269).

**This corpus cannot teach (hi-IN):** Customer speech or how agents should mirror it; the corpus has only agent lines. · Prosody, intonation, filler words, pauses, backchannels (haan, ji, acha), or speech-rate effects; the text corrections show none. · Complete greeting, apology/empathy, refusal and closing scripts: greeting_self_intro has 2 segments and apology_empathy 4 of 768; 476 are 'general'. · Whole-turn discourse structure, turn-taking and sentence order; mostly short phrase pairs are aligned. · Automotive vocabulary; the corpus covers 9 non-automotive domains. · Dialect/regional variation or Hinglish romanization; script choice (Devanagari vs Latin) is inconsistent and not explained. · Gender-of-speaker effects beyond a few feminine agent verbs (e.g. कर रही हूँ) in banking rows.

**Exactly what the author receives (rendered block):**
```
- Replace Sanskritic noun+light-verb phrases (पुष्टि करना, जाँच करना, सत्यापित होना, निर्भर करना, अनुरोध करना) with an English noun/verb stem plus Hindi कर/हो/दे. e.g. «इसकी पुष्टि करना चाहेंगे?» → «क्या आप इसे confirm करेंगे?»
- Process and transaction nouns (request, process, step, status, booking, confirmation, proof) are normally said in English; Devanagari or Latin script both appear. e.g. «आवेदन प्रक्रिया» → «अप्लाई करने का प्रोसेस»
- Banking, telecom, loan and insurance terms of art are said in English; Hindi equivalents (चालू खाता, न्यूनतम राशि, सक्रिय, पात्रता, अतिरिक्त लाभ) sound bookish. e.g. «चालू खाता, व्यावसायिक उपयोग» → «Current Account, For business»
- Formal adverbs and discourse phrases become English or short Hindi, or are dropped. e.g. «आमतौर पर» → «Usually»
- Swap rare Sanskritic nouns/adjectives for everyday Hindi/Urdu-origin words. e.g. «आप उलझन में हैं, उपचार, प्रशासनिक सहायता» → «आपको समझ नहीं आ रहा, इलाज, बुकिंग में मदद»
- Use plain connectives (क्योंकि, लेकिन, इसके अलावा, और) instead of चूंकि, हालांकि, इसके अतिरिक्त. e.g. «चूंकि, चुकाने की अवधि» → «क्योंकि, लोन चुकाने का समय»
- Loan nouns take Hindi gender/number agreement; request behaves feminine and verbs agree. e.g. «साइट विज़िट का अनुरोध, सिस्टम में लंबित दिख रहा है,» → «site visit की request / booking, system में pending दिख रही »
- For confirming/verifying, say पक्का कर लें, confirm करेंगे, verify हो गई, चेक; avoid सुनिश्चित, पुष्टि, सत्यापित, सत्यापन. e.g. «सुनिश्चित करें» → «पक्का कर लें»
- Politeness stays at the आप level but drops ornate courtesy formulae for simple direct wording. e.g. «उत्सुक हैं, बेझिझक पूछें» → «इंतज़ार है / looking forward to, आप पूछ सकते हैं»
- Replace abstract noun-heavy phrases (उपलब्धता, प्रगति पर है, शामिल हैं, रुचि रखते हैं, संख्या) with short concrete verb sentences. e.g. «दो कमरों की उपलब्धता» → «दो कमरे खाली हैं या नहीं»
```

## ta-IN — 16 skills

Category coverage: Colloquial grammar & morphology 4, Spoken sentence construction 1, Natural code-mixing 2, Register & politeness 1, Pragmatics 1, Confirmations/clarifications/acknowledgements 4, Domain & everyday vocabulary 1, Numbers, dates, amounts 0, Written vs spoken 1, Context-dependent usage 1

**Not extracted for this language:** Numbers, dates, amounts.

### TA-S1 · Colloquial grammar & morphology · Weakly empirical (support 10, model confidence high)
- **Principle:** First-person present/habitual verbs are contracted: -கிறேன் becomes -றேன், and புரிந்துகொள்கிறேன்/புரிகிறது/முடிகிறது become புரியுது/தெரியுது. Past புரிந்துகொண்டேன becomes புரிஞ்சுது.
- **Use when:** Write சொல்றேன், பண்றேன், ட்ரை பண்றேன், புரியுது, தெரியுது instead of full -கிறேன்/-கிறது forms. For understanding or empathy acknowledgements use புரியுது (or சரி).
- **Example:** «புரிந்துகொள்கிறேன் ... அனுப்பச் சொல்கிறேன்» → «புரியுது ... அனுப்ப சொல்றேன்»
  - evidence COL-01ab229853 (insurance): «புரிந்துகொள்கிறேன் சமர்ப்பிக்கிறேன் பதிவு செய்யப்பட்ட பழைய மின்னஞ்சல் முகவரி உறுதிப்படுத்த» → «புரியுது போடுறேன் ரெஜிஸ்டர் பண்ண பழைய மெயில் ஐடி கன்ஃபர்ம் பண்ணலாமா அனுப்ப சொல்றேன்»
  - evidence COL-6182e303c1 (insurance): «நேரடியாகச் சொல்கிறேன் இணையதளம் பட்டியல் முன் அனுமதி கோர வேண்டும் அனுமதி அளித்தவுடன் செலுத்» → «நேரா சொல்றேன் வெப்சைட் லிஸ்ட் ப்ரீ-ஆத்தரைசேஷன் கேக்கணும் அப்ரூவ் பண்ணதும் கட்ட வேண்டாம் கே»
  - evidence COL-5997be1a8b (home_services): «அளவைப் பொறுத்து மாறுபடுகிறது அதிக வீதத்தில் வசூலிக்கப்படும் விதிக்கப்பட்டுள்ளது துல்லியமாக» → «அளவ பொறுத்து மாறும் ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க போட்டிருக்காங்க கரெக்டா சொல்றேன் ஸ்லாப்ஸ»
- **Counterexample / limit:** A first-person past with a different nuance keeps its full -ட்டேன் shape: தப்பா புரிஞ்சிக்கிட்டேன் (COL-ac3471beb6). The -றேன் contraction is shown for first-person agent speech only.

### TA-S2 · Colloquial grammar & morphology · Empirical (support 7, model confidence high)
- **Principle:** Negation of ability or status is contracted: -வில்லை becomes -ல (முடியல, ஆகல, வரல, கிடைக்கல); the formal முடியவில்லை/இயலவில்லை is a bookish marker.
- **Use when:** Use முடியல, ஆகல, காட்டல, வரல for reporting that something did not happen or could not be done. State the system/process fact with an English loan plus ஆகல (ப்ராசஸ் ஆகல, ரிப்போர்ட் ஆகல).
- **Example:** «என்னால் தற்போது முடியவில்லை» → «இப்போ முடியல»
  - evidence COL-aa8c7ea0ee (banking): «என்னால் தற்போது முடியவில்லை பதிவு செய்யட்டுமா வங்கி அதிகாரி விருப்பமா» → «இப்போ முடியல போடட்டுமா பேங்க் ஆஃபீசர் வேணுமா»
  - evidence COL-c44ee19101 (insurance): «கணினி காட்டுகிறது உருவாக்க முடியவில்லை செயலில் உள்ளதா உறுதிப்படுத்த முடியுமா புதுப்பித்தல்» → «சிஸ்டம்ல காட்டுது எடுக்க முடியல ஆக்டிவா இருக்கா கன்ஃபர்ம் பண்ண முடியுமா ரெனிவல் உங்களுக்கு»
  - evidence COL-7c6d98e23c (insurance): «தொழில்நுட்பக் கோளாறு நேரடியாகச் சரிபார்க்க முடியவில்லை பதிவாகியுள்ளதா பாலிசி நிலை மாறியுள்» → «டெக்னிக்கல் ப்ராப்ளம் இப்போ செக் பண்ண முடியல ஆயிருக்கா பாலிசி ஸ்டேட்டஸ் மாறிருக்கா கன்ஃபர்»
- **Counterexample / limit:** Lexical negatives and future negatives stay in full form: முடியாது (COL-d0f2a7a656), கால் பண்ண மாட்டேன் (COL-007b94c04b), and a longer spelling க்ளியர் ஆகல்லையா appears in a question (COL-920eea61c6).

### TA-S3 · Colloquial grammar & morphology · Empirical (support 7, model confidence high)
- **Principle:** Formal modal/future endings are shortened: மாறுபடும்/மாறுபடலாம் becomes மாறும்/மாறலாம், and verbal-noun forms like -ப்படும்/-ப்பட்டுள்ளது are replaced by short verbs or ஆகும்.
- **Use when:** Use மாறும், மாறலாம், கனெக்ட் ஆகும், ஆகலாம் for variability or possibility statements about charges, process and amounts; avoid மாறுபடும்.
- **Example:** «இறுதித் தொகை மாறுபடலாம்» → «ஃபைனல் அமௌன்ட் மாறலாம்»
  - evidence COL-733f69f69a (home_services): «விளக்குகிறேன் பயன்பாட்டுத் தேவைகள் மின்சாரப் பழுதுபார்ப்பு பூச்சி கட்டுப்பாடு வருகை கட்டணம» → «சொல்றேன் யூட்டிலிட்டி சர்வீஸ் எலக்ட்ரிக்கல் ரிப்பேர் பெஸ்ட் கண்ட்ரோல் விசிட் சார்ஜ் மாறும்»
  - evidence COL-40726db190 (insurance): «பாதுகாப்பளிக்கிறது வாகனத்திற்கும் மாறுபடும் உள்ளடக்கியது விதிவிலக்குகள் காத்திருப்பு காலங்» → «கவர் பண்ணும் வண்டிக்கும் மாறும் இருக்கு எக்ஸ்க்ளூஷன்ஸ் வெயிட்டிங் பீரியட் நல்லா படிச்சு பா»
  - evidence COL-2960eaa06d (banking): «ஆவணங்களைக் கோருகிறீர்கள் செயல்முறை மாறுபடலாம் நேரடியாக வங்கிக்கு வர வேண்டியிருக்கலாம்» → «டாகுமென்ட் கேக்குறீங்க ப்ராசஸ் மாறலாம் நேரடியா பேங்க்குக்கு வரனும்»
- **Counterexample / limit:** The formal word is not always replaced by a plain Tamil one; one row has the loan-based ட்ரை/டிலே ஆகலாம் (COL-7c74431e94) rather than a Tamil verb.

### TA-S4 · Spoken sentence construction · Empirical (support 7, model confidence medium)
- **Principle:** Impersonal formal passives (வசூலிக்கப்படும், கருதப்படும், அமைக்கப்பட்டுள்ளன) are rewritten as active clauses with an unspecified third person plural (-ங்க/-ஆங்க) or a stative இருக்கு/போட்டிருக்கு.
- **Use when:** For policy and billing statements use சார்ஜ் பண்ணுவாங்க, எடுத்துக்குவாங்க, வெரிஃபை பண்ணுவாங்க, லிமிட் போட்டிருக்கு instead of passive participles.
- **Example:** «அதிக வீதத்தில் வசூலிக்கப்படும்» → «ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க»
  - evidence COL-5997be1a8b (home_services): «அளவைப் பொறுத்து மாறுபடுகிறது அதிக வீதத்தில் வசூலிக்கப்படும் விதிக்கப்பட்டுள்ளது துல்லியமாக» → «அளவ பொறுத்து மாறும் ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க போட்டிருக்காங்க கரெக்டா சொல்றேன் ஸ்லாப்ஸ»
  - evidence COL-05c4a88d84 (real_estate): «இணைக்கப்பட்டுள்ளது அடங்கும் வசூலிக்கப்படும் தேவையில்லை» → «இன்க்ளூடட் இருக்கும் சார்ஜ் பண்ணுவாங்க வேண்டாம்»
  - evidence COL-0454f4adeb (insurance): «தெளிவுபடுத்துகிறேன் முன்பே இருக்கும் நோய்கள் மதிப்பிடப்பட்ட தொகை கணக்கிடப்படுகிறது கருதப்ப» → «சொல்றேன் ப்ரீ-எக்சிஸ்டிங் டிசீஸ் எஸ்டிமேட்டட் அமௌன்ட் கால்குலேட் பண்றாங்க எடுத்துக்குவாங்க»
- **Counterexample / limit:** Not every passive is made active: கன்சிடர் பண்ணப்படும் survives alongside the natural alternative in COL-92890ff178, which the annotator marked as not normal; avoid the passive-with-loan hybrid.

### TA-S5 · Colloquial grammar & morphology · Weakly empirical (support 9, model confidence high)
- **Principle:** Existential/stative -உள்ளது/-உண்டு/-ப்பட்டுள்ளது and perfect -ியுள்ளது become இருக்கு and -ிருக்கு/ஆயிருக்கு/ஆயிடுச்சு.
- **Use when:** Say இருக்கு, ஆயிருக்கு, ஆயிடுச்சு, சான்ஸ் இருக்கு, சேல்ல இருக்கு for availability, status and results; use இருக்கா for yes/no questions instead of உள்ளதா.
- **Example:** «பதிவாகியுள்ளது / வாய்ப்பும் உள்ளது» → «ஆயிருக்கு / சான்ஸ் இருக்கு»
  - evidence COL-fb35f76eb8 (banking): «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்து வருகிறோம் திரும்பப் பெறப்படு» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு இருக்கோம் ரிஃபண்ட் ஆகும் SMS ப»
  - evidence COL-c9d4fa2935 (insurance): «பரிந்துரைக்க முடியும் தீவிர நோய்கள் வாய்ப்பும் உள்ளது பகிர முடியுமா» → «சஜஸ்ட் பண்ண முடியும் கிரிட்டிகல் இல்னஸ் சான்ஸ் இருக்கு சொல்ல முடியுமா»
  - evidence COL-4d2621f845 (real_estate): «ஒப்பிட்டுச் சொல்கிறேன் பரப்பளவு இரண்டுக்கும் ஒன்றுதான் அமைந்துள்ளது இடவசதி உண்டு தனித்தனிய» → «கம்பேர் பண்ணி சொல்றேன் ஏரியா ரெண்டுக்கும் ஒண்ணுதான் இருக்கு இடம் இருக்கு தனித்தனியா சொல்லவ»
- **Counterexample / limit:** A formal copula can also be swapped for another spoken verb: காட்டுது/தெரியுது for system status (COL-fb35f76eb8, COL-45bdae6869), not only இருக்கு.

### TA-S6 · Natural code-mixing · Empirical (support 11, model confidence high)
- **Principle:** For actions with a formal Tamil verb (செய்ய/பதிவு செய்ய/ஏற்பாடு செய்ய/திட்டமிட), the spoken form is an English verb or noun plus பண்ணு: book பண்ணலாம், arrange பண்ணலாம், plan பண்ணிருக்கீங்க, site visit பண்ண, ஷெட்யூல் பண்ணணும்.
- **Use when:** Pick the English action word and attach பண்ண/பண்றேன்/பண்ணலாம். Inflect only பண்ணு. Use ஆகும்/ஆயிடுச்சு for state changes and போடு for filing a complaint or request (கம்ப்ளைன்ட் போட, போடட்டுமா).
- **Example:** «தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம்» → «நீங்க site visit பண்ண arrange பண்ணலாம்»
  - evidence COL-1ce1ecc01b (real_estate): «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வருகைக்கு எந்தக் கட்டணமும் இல்லை» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.site visit கு எந்த ஒரு fees um கி»
  - evidence COL-cdf6b8257e (real_estate): «1.கட்டுமானத்தில் இருக்கும் திட்டத்தைப் பார்வையிட 2.தள வருகைகளை ஏற்பாடு செய்யலாம்.» → «1. சரி நீங்க under construction la லா இருக்க project visit பண்ணனும் னு நெனைக்குறிங்க 2. si»
  - evidence COL-9c0dae0aee (real_estate): «1.நீங்கள் தள வருகை செய்தால் உங்கள் வீட்டுக் கடன் அங்கீகரிக்கப்பட்டது என்று அர்த்தமல்ல வீட்» → «1. நீங்க site visit பண்ண home loan approved னு அர்த்தம் இல்ல 2.நீங்க எப்போ site visit பண்ண»
- **Counterexample / limit:** A native Tamil verb is still offered next to the loan in one row (கேட்டிருந்தீங்க / enquiry பண்ணிருந்தீங்க, COL-1398eb73cd), and கூப்பிடு/கால் பண்ணு choices vary; light-verb count is small (9), so do not over-apply it.

### TA-S7 · Natural code-mixing · Empirical (support 9, model confidence medium)
- **Principle:** English words are the default for service and process vocabulary and are usually written in Tamil script; Latin script appears for acronyms and a few set terms (SMS, OTP, NOC, EB, dispute, maplink, site visit, okay). Latin share in the SAID side is only about 9%.
- **Use when:** Write loans phonetically in Tamil script (ப்ராசஸ், ஸ்டேட்டஸ், ரிஃபண்ட்) when the line is TTS-bound; keep established acronyms in capitals (SMS, OTP, NOC, EB). Keep Tamil case suffixes on the loan: website ல, ப்ராசஸ்ல, சிஸ்டம்ல.
- **Example:** «திரும்பப் பெறப்படும் தகவல் தெரிவிக்கப்படும்» → «ரிஃபண்ட் ஆகும் SMS போகும்»
  - evidence COL-fb35f76eb8 (banking): «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்து வருகிறோம் திரும்பப் பெறப்படு» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு இருக்கோம் ரிஃபண்ட் ஆகும் SMS ப»
  - evidence COL-2714506e95 (banking): «அறிந்து வருந்துகிறேன் கவலைப்பட வேண்டாம் சரிசெய்ய முயற்சிப்போம் தொடங்குவதற்கு முன்னால் சரிப» → «கேட்டு வருத்தமா இருக்கு டோன்ட் வொர்ரி சரி பண்ணிடலாம் ஸ்டார்ட் பண்றதுக்கு முன்னாடி வெரிஃபிக»
  - evidence COL-f015adf311 (home_services): «ஆர்வத்திற்கு நன்றி கூறுகிறேன் வாக்காளர் அடையாள அட்டை சொத்து வரி ரசீது உரிமையாளர் அனுமதி இட» → «இன்ட்ரெஸ்ட் காட்டுனதுக்கு தேங்க்ஸ் சொல்றேன் வோட்டர் ஐடி ப்ராப்பர்ட்டி டாக்ஸ் ரிசிப்ட் ஓனர்»
- **Counterexample / limit:** Mixed script is inconsistent: some rows keep the loan in Latin (site visit, interest, plan) and one row keeps Tamil with an English gloss (size /அளவு, கட்டமைப்பு/Structure, COL-9845a618b6). English is not preferred where a simple Tamil word exists: அழகான பூந்தோட்டம் (COL-0bda4ee3d5), வீட்டுக்கும் (COL-434e4faaad).

### TA-S8 · Domain & everyday vocabulary · Empirical (support 12, model confidence high)
- **Principle:** High-frequency formal Tamil nouns and verbs have fixed spoken replacements: சரிபார்க்க/உறுதிப்படுத்த become செக் பண்ண/கன்ஃபர்ம் பண்ண; தொகை becomes அமௌன்ட்; கட்டணம் becomes சார்ஜ்/ஃபீ; விவரங்கள் becomes டீடெயில்ஸ்; பதிவு செய்த becomes ரெஜிஸ்டர் பண்ண/நோட் பண்ணு; பிரச்சனை becomes ப்ராப்ளம்.
- **Use when:** Use these pairs consistently in banking, insurance, telecom and home-service lines.
- **Example:** «குறைந்தபட்ச இருப்புத் தொகை நிபந்தனைகள்» → «மினிமம் பேலன்ஸ் கண்டிஷன்ஸ்»
  - evidence COL-07e2e8ebd8 (banking): «சமர்ப்பித்துள்ளீர்கள் அடுத்த கட்ட நடவடிக்கை அறிய விரும்புகிறீர்கள் உதவ முடியும் சரிபார்க்க» → «சப்மிட் பண்ணீங்க நெக்ஸ்ட் ஸ்டெப் தெரிஞ்சிக்க வேணும் ஹெல்ப் பண்ண முடியும் செக் பண்ண ரெஜிஸ்ட»
  - evidence COL-dce735d0a9 (banking): «கண்டிப்பாக கணக்கு அறிக்கையைப் பெற அணுகுவதற்கு முன் சம்மதிக்கிறீர்களா பதிவு செய்யப்பட்ட மின» → «சரி ஸ்டேட்மென்ட் வாங்க பார்க்கிறதுக்கு முன்னாடி ஓகேவா ரெஜிஸ்டர் பண்ண மெயிலுக்கு»
  - evidence COL-766abd6996 (banking): «சரிபார்க்க நான் உங்களுக்கு உதவுவேன் அடையாளத்தைச் சரிபார்க்க வேண்டும் முடித்துள்ளீர்களா சரி» → «செக் பண்ண ஹெல்ப் பண்றேன் ஐடென்டிட்டி வெரிஃபை பண்ணனும் முடிச்சிருக்கீங்களா வெரிஃபிகேஷன் செக»
- **Counterexample / limit:** Plain Tamil is kept for everyday words and some terms: மீதி இருக்கு (COL-108b10a460, COL-c3faf1f11e), பக்கத்துல (COL-13b9089ea5), சம்பந்தப்பட்டது (COL-f366cf9419), தேவையில்ல (COL-68d6b246af). Some annotators judged heavy loans as still not normal (COL-920eea61c6 flagged too technical).

### TA-S9 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 9, model confidence high)
- **Principle:** Acknowledging uses short particles, not formal assent words: நிச்சயமாக/கண்டிப்பாக becomes சரி, ஓகே or okay; புரிகிறது becomes புரியுது.
- **Use when:** Open replies with சரி / ஓகே / புரியுது before the content. Choose புரியுது for empathy and சரி for agreement to a request.
- **Example:** «நிச்சயமாக. தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம்» → «சரி / ஓகே. நீங்க site visit பண்ண arrange பண்ணலாம்»
  - evidence COL-1ce1ecc01b (real_estate): «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வருகைக்கு எந்தக் கட்டணமும் இல்லை» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.site visit கு எந்த ஒரு fees um கி»
  - evidence COL-5f9407bbcb (real_estate): «1.நிச்சயமாக 2.தளத்தைப் பார்வையிட» → «1. சரி / ஓகே 2. site visit»
  - evidence COL-890591d996 (real_estate): «1. நிச்சயமாக. 2. வழங்குகிறேன்» → «1. okay /sari 2. தர்றேன் / சொல்றேன்»
- **Counterexample / limit:** கண்டிப்பா is kept in its spoken form as a commitment adverb in கண்டிப்பா ட்ரை பண்றோம் (COL-1e41b510ec); the replacement applies to sentence-initial assent.

### TA-S10 · Confirmations/clarifications/acknowledgements · Empirical (support 12, model confidence medium)
- **Principle:** Offers and permission-asking use short forms: சொல்லவா, ஹெல்ப் பண்ணவா, கால் பண்ணவா, நோட் பண்ணிக்கவா; -ட்டுமா is also common and both are natural.
- **Use when:** End offers with -வா after a short stem (சொல்லவா, அனுப்பவா, நிறுத்திடவா) and use -ட்டுமா after a loan verb stem that sounds better with it (அனுப்பட்டுமா, போடட்டுமா, ஸ்டார்ட் பண்ணட்டுமா). Do not use அனுமதிப்பீர்களா/சம்மதமா; use ஓகேவா or பாக்கலாமா.
- **Example:** «தனித்தனியாகச் சொல்லட்டுமா» → «தனித்தனியா சொல்லவா»
  - evidence COL-098e8079f7 (real_estate): «தகுந்த தகவல் சொல்லட்டுமா» → «சரியான இன்ஃபோ சொல்லவா»
  - evidence COL-4d2621f845 (real_estate): «ஒப்பிட்டுச் சொல்கிறேன் பரப்பளவு இரண்டுக்கும் ஒன்றுதான் அமைந்துள்ளது இடவசதி உண்டு தனித்தனிய» → «கம்பேர் பண்ணி சொல்றேன் ஏரியா ரெண்டுக்கும் ஒண்ணுதான் இருக்கு இடம் இருக்கு தனித்தனியா சொல்லவ»
  - evidence COL-a6abb729f0 (insurance): «மன்னிக்கவும் எடுத்துக் கொண்டதற்கு பரிசீலனையில் உள்ளது பார்க்க முடிகிறது உறுதி செய்யப்பட்டு» → «சாரி ஆனதுக்கு ப்ராசஸ்ல இருக்கு தெரியுது கன்ஃபர்ம் ஆயிடுச்சு ஆக்டிவ் ஆகல இஷ்யூ ஆன பிறகு தான»
- **Counterexample / limit:** -ட்டுமா is kept in many spoken answers (அனுப்பட்டுமா, போடட்டுமா, ஸ்டார்ட் பண்ணட்டுமா, COL-d54d171d03, COL-ee30637377, COL-a24ec84767), so -வா is a frequent option, not a rule.

### TA-S11 · Confirmations/clarifications/acknowledgements · Empirical (support 11, model confidence high)
- **Principle:** Need/interest questions drop விரும்புகிறீர்களா/தேவைப்படுகிறதா/வேண்டுமா and use வேணுமா, -ணுமா (தெரியணுமா, சொல்லணுமா), இருக்கா, or a loan plus இருக்கா (interest இருக்கா, டவுட் இருக்கா).
- **Use when:** Ask Do you want X as X வேணுமா / தெரிஞ்சிக்கணுமா / சொல்லணுமா; ask about interest or doubts with இருக்கா; ask a request for information with சொல்ல முடியுமா.
- **Example:** «தெரிந்து கொள்ள விரும்புகிறீர்களா» → «தெரிஞ்சிக்க வேணுமா»
  - evidence COL-e5df471695 (home_services): «விண்ணப்ப எண் முழுமையாகப் பெறப்படவில்லை சிக்கல் சேர்க்க விரும்புகிறீர்கள்» → «அப்ளிகேஷன் நம்பர் முழுசா வரல ப்ராப்ளம் சேர்க்கணுமா»
  - evidence COL-041f9e15da (real_estate): «விளக்குகிறேன் குறிக்கும் பயன்படுத்தக்கூடிய இடத்தை மொத்த பரப்பளவு தரைவிரிப்பு தடிமன் சேர்த்» → «சொல்றேன் அர்த்தம் யூஸ் பண்ற இடம் டோட்டல் ஏரியா கார்பெட் திக்னெஸ் சேர்த்து கணக்கு பண்ணுவாங்»
  - evidence COL-d0f2a7a656 (real_estate): «கட்டுமானப் பணியில் ஒப்படைப்பு எதிர்பார்க்கப்படுகிறது சாத்தியமில்லை தெரிய வேண்டுமா» → «கன்ஸ்ட்ரக்ஷன்ல பொசஷன் எதிர்பார்க்கிறோம் முடியாது தெரியணுமா»
- **Counterexample / limit:** Formal-leaning வேண்டுமா is sometimes still accepted when the annotator changed only the stem (COL-ef019b2244 shows சொல்லணுமா, but the question frame is retained elsewhere); evidence is mostly from real estate, home services and telecom.

### TA-S12 · Register & politeness · Empirical (support 10, model confidence high)
- **Principle:** Politeness is kept through the plural-polite 2nd person (நீங்க, -ீங்க, -ுங்க) but in contracted spoken form; formal நீங்கள், -தீர்கள், -ுங்கள், -ஆவும் become நீங்க, -தீங்க, -ுங்க.
- **Use when:** Use நீங்க and -ீங்க verbs (கேட்டிருந்தீங்க, காட்டினீங்க, சொல்லிருக்கீங்க) and polite imperatives (இருங்க, வெயிட் பண்ணுங்க, சொல்லுங்க). Do not drop to நீ/-ு forms; the corpus gives no evidence for them.
- **Example:** «பொறுமையாக இருங்கள்» → «கொஞ்சம் பொறுமையா இருங்க»
  - evidence COL-9c0dae0aee (real_estate): «1.நீங்கள் தள வருகை செய்தால் உங்கள் வீட்டுக் கடன் அங்கீகரிக்கப்பட்டது என்று அர்த்தமல்ல வீட்» → «1. நீங்க site visit பண்ண home loan approved னு அர்த்தம் இல்ல 2.நீங்க எப்போ site visit பண்ண»
  - evidence COL-1398eb73cd (real_estate): «விசாரித்திருந்தீர்கள்» → «கேட்டிருந்தீங்க / enquiry பண்ணிருந்தீங்க»
  - evidence COL-27a18d4aeb (real_estate): «1.எந்த இணையதளத்தில் 2.ஆர்வம் தெரிவித்தீர்கள் 3. அறிய விரும்புகிறீர்களா» → «1. website ல 2. interest காட்டினீங்க 3. தெரிஞ்சிக்க வேணுமா»
- **Counterexample / limit:** Plural -ாங்க is used for third-party actors (பண்ணுவாங்க), not for the customer. This corpus does not show any informal register being preferred for agents.

### TA-S13 · Pragmatics · Empirical (support 11, model confidence medium)
- **Principle:** Thanks, apology, empathy and respect phrases are rewritten into everyday mixed phrases: நன்றி becomes தேங்க்ஸ், மன்னிக்கவும்/வருந்துகிறேன் becomes சாரி, அறிந்து வருந்துகிறேன் becomes கேட்டு வருத்தமா இருக்கு, கவலைப்பட வேண்டாம் becomes டோன்ட் வொர்ரி, மதிக்கிறேன் becomes ரெஸ்பெக்ட் பண்றேன், அறிந்து மகிழ்ச்சி becomes தெரிஞ்சு சந்தோஷம்.
- **Use when:** Thank for waiting with X-க்கு தேங்க்ஸ் (வெயிட் பண்ணதுக்கு தேங்க்ஸ்); apologise with a short சாரி; show empathy with புரியுது / டென்ஷன் புரியுது.
- **Example:** «பொறுமைக்கு மிக்க நன்றி» → «வெயிட் பண்ணதுக்கு தேங்க்ஸ்»
  - evidence COL-45bdae6869 (banking): «பொறுமைக்கு மிக்க நன்றி மேற்கொண்ட நிலுவையில் காண்கிறேன் சென்றடையவில்லை அளிக்க விரும்புகிறீர» → «வெயிட் பண்ணதுக்கு தேங்க்ஸ் பண்ண பெண்டிங்ல தெரியுது போகல போடணுமா தானா சரியாயிடுமான்னு»
  - evidence COL-f015adf311 (home_services): «ஆர்வத்திற்கு நன்றி கூறுகிறேன் வாக்காளர் அடையாள அட்டை சொத்து வரி ரசீது உரிமையாளர் அனுமதி இட» → «இன்ட்ரெஸ்ட் காட்டுனதுக்கு தேங்க்ஸ் சொல்றேன் வோட்டர் ஐடி ப்ராப்பர்ட்டி டாக்ஸ் ரிசிப்ட் ஓனர்»
  - evidence COL-ef019b2244 (home_services): «காத்திருப்பதற்கு நன்றி வசூலிக்கப்பட்டுள்ளது பயன்பாட்டுக் கட்டணம் பொறுத்தது சேவை வரி கழிவுந» → «வெயிட் பண்ணதுக்கு தேங்க்ஸ் சார்ஜ் ஆயிருக்கு யூசேஜ் சார்ஜஸ் டிபெண்ட் ஆகும் சர்வீஸ் டாக்ஸ் ட»
- **Counterexample / limit:** Not all emotive phrases became English: கேட்டு வருத்தமா இருக்கு and தெரிஞ்சு சந்தோஷம் stay Tamil in spoken form (COL-2714506e95, COL-be1f07d40b); apology_empathy has only 15 entries.

### TA-S14 · Written vs spoken · Weakly empirical (support 15, model confidence high)
- **Principle:** Adverbs and connectors are contracted: -ாக becomes -ா (பொறுமையா, டீடெயிலா, கரெக்டா, நேரா, தனியா, முழுசா); தானாகவே becomes தானா; பிறகுதான் becomes பிறகு தான்; முன் becomes முன்னாடி; இதோ becomes இது தான்.
- **Use when:** Write the -ா adverb forms, split தான் as a separate word after பிறகு, and use தானா, முன்னாடி, அதுக்குள்ள; replace துல்லியமாக with கரெக்டா and விரிவாக with டீடெயிலா.
- **Example:** «முடிந்த பிறகுதான் / தானாகவே மாறிவிடும்» → «முடிஞ்ச பிறகு தான் / தானா மாறிடும்»
  - evidence COL-5aabcc973d (insurance): «பதற்றத்தைப் புரிந்து கொள்ள முடிகிறது பொறுமையாக இருங்கள் உறுதிபடச் சொல்ல டைக்கோஸ் (Tycos) அ» → «டென்ஷன் புரியுது கொஞ்சம் பொறுமையா இருங்க கன்ஃபார்மா சொல்ல சரியான சிகிச்சை பேர் சொல்லிருக்க»
  - evidence COL-5997be1a8b (home_services): «அளவைப் பொறுத்து மாறுபடுகிறது அதிக வீதத்தில் வசூலிக்கப்படும் விதிக்கப்பட்டுள்ளது துல்லியமாக» → «அளவ பொறுத்து மாறும் ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க போட்டிருக்காங்க கரெக்டா சொல்றேன் ஸ்லாப்ஸ»
  - evidence COL-6182e303c1 (insurance): «நேரடியாகச் சொல்கிறேன் இணையதளம் பட்டியல் முன் அனுமதி கோர வேண்டும் அனுமதி அளித்தவுடன் செலுத்» → «நேரா சொல்றேன் வெப்சைட் லிஸ்ட் ப்ரீ-ஆத்தரைசேஷன் கேக்கணும் அப்ரூவ் பண்ணதும் கட்ட வேண்டாம் கே»
- **Counterexample / limit:** A few adverbs kept the formal -ாக shape in the SAID side: நேரடியா (COL-2960eaa06d) is only partly contracted, and the spoken form varies (நேரா vs நேரடியா).

### TA-S15 · Confirmations/clarifications/acknowledgements · Empirical (support 10, model confidence medium)
- **Principle:** Closing, refusing and do-not-call handling use short completive forms: முடித்துக்கொள்கிறேன் becomes வச்சிடறேன், நீக்கிவிடுகிறேன் becomes எடுத்துடறேன், பதிவு செய்துவிடுகிறேன் becomes நோட் பண்ணிடறேன், குறித்துக் கொள்கிறேன் becomes நோட் பண்ணிக்கிறேன்.
- **Use when:** When a customer declines, acknowledge with நோட் பண்ணிக்கிறேன், say what will stop (கால்ஸ் வராது, கால் பண்ண மாட்டேன்) and offer to remove the contact (லிஸ்ட்ல இருந்து எடுத்துடறேன்). Use வச்சிடறேன் to end a call.
- **Example:** «வருந்துகிறேன் பதிவிலிருந்து நீக்கிவிடுகிறேன் அழைப்புகள் வராது» → «சாரி லிஸ்ட்ல இருந்து எடுத்துடறேன் கால்ஸ் வராது»
  - evidence COL-285854be9a (real_estate): «முடித்துக்கொள்கிறேன்» → «வச்சிடறேன்»
  - evidence COL-2dbbdebc73 (real_estate): «நீக்கிவிடட்டுமா» → «எடுத்துடவா»
  - evidence COL-ce1060bf65 (real_estate): «வருந்துகிறேன் பதிவிலிருந்து நீக்கிவிடுகிறேன் அழைப்புகள் வராது» → «சாரி லிஸ்ட்ல இருந்து எடுத்துடறேன் கால்ஸ் வராது»
- **Counterexample / limit:** Only 2 entries are labelled closing in this corpus and the refusal/opt-out examples are almost all from real estate; negative future மாட்டேன் stays formal in shape (COL-007b94c04b). Confidence is medium-low outside real estate.

### TA-S16 · Context-dependent usage · Weakly empirical (support 11, model confidence low)
- **Principle:** How much English is used varies with the domain: banking, insurance, telecom and home services have the densest loan vocabulary (system, process, validity, balance, recharge/plan, EB/MCB/power cut), real estate leans on site visit/plan/project/interest, and travel has a few examples with English for availability and details.
- **Use when:** Pull domain terms as loans: telecom பிளான்/வேலிடிட்டி/எக்ஸ்பயர்/ரோமிங்; insurance கவர்/பிரீமியம்/எக்ஸ்க்ளூஷன்ஸ்/ரெனிவல்; home services EB/கரண்ட் ஆபிஸ்/எம்சிபி பாக்ஸ்/பவர் கட்; real estate site visit/ஏரியா/சேல்ல இருக்கு.
- **Example:** «செல்லுபடியாகும் / காலாவதியாகும்» → «வேலிடா இருக்கும் / எக்ஸ்பயர் ஆகும்»
  - evidence COL-1157c3cc82 (home_services): «வெளிச்சம் வரவழைக்க வேண்டுமா மின்சார விநியோக நிறுவனம்» → «லைட் வரச் சொல்லவா கரண்ட் ஆபிஸ் / EB»
  - evidence COL-b61decb1dc (home_services): «மின் தடை பதிவாகவில்லை மின்சாரப் பெட்டி பிரச்சினை» → «பவர் கட் ரிப்போர்ட் ஆகல எம்சிபி பாக்ஸ் ப்ராப்ளம்»
  - evidence COL-ac3471beb6 (travel_hospitality): «தவறாகப் புரிந்துகொண்டேன் இணையதளத்தில் காலியாக உள்ளன பொறுத்தது விலை மாறக்கூடும் கூறினால் சர» → «தப்பா புரிஞ்சிக்கிட்டேன் வெப்சைட்ல ஃப்ரீயா இருக்கு டிபெண்ட் ஆகும் ரேட் மாறலாம் சொன்னா செக்»
- **Counterexample / limit:** Domain labels are uneven (real_estate 100 of 279, travel_hospitality 12), so travel and telecom claims are thin; named places keep a Tamil spelling (வானகரம், COL-13b9089ea5).

**This corpus cannot teach (ta-IN):** Anything about customer speech, customer code-mixing or how agents should mirror it. · Automotive-domain vocabulary or phrasing; the corpus has no automotive entries. · Regional or dialectal variation (Chennai versus Kongu, Madurai, Jaffna etc.); no dialect labels exist and the few traces (வானகரம்) are not enough. · Prosody, TTS pronunciation or how the agent should pause; only written corrections are present. · Turn-level dialogue flow, multi-turn repairs and interruption handling; rows are short isolated segments. · Politeness gradations toward elders or ranks (the corpus does not show how agents address senior customers differently). · When English or Tamil is better for numerals, dates, times and money formats beyond a few examples. · Reliable closing and greeting scripts; greetings (22) and closing (2) entries are too few and mostly unlabelled in the examples shown.

**Exactly what the author receives (rendered block):**
```
- First-person present/habitual verbs are contracted: -கிறேன் becomes -றேன், and புரிந்துகொள்கிறேன்/புரிகிறது/முடிகிறது become புரியுது/தெரியுது. e.g. «புரிந்துகொள்கிறேன் சமர்ப்பிக்கிறேன் பதிவு செய்யப்பட்ட பழைய ம» → «புரியுது போடுறேன் ரெஜிஸ்டர் பண்ண பழைய மெயில் ஐடி கன்ஃபர்ம் ப»
- Negation of ability or status is contracted: -வில்லை becomes -ல (முடியல, ஆகல, வரல, கிடைக்கல); the formal முடியவில்லை/இயலவில்லை is a bookish marker. e.g. «என்னால் தற்போது முடியவில்லை பதிவு செய்யட்டுமா வங்கி அதிகாரி » → «இப்போ முடியல போடட்டுமா பேங்க் ஆஃபீசர் வேணுமா»
- Formal modal/future endings are shortened: மாறுபடும்/மாறுபடலாம் becomes மாறும்/மாறலாம், and verbal-noun forms like -ப்படும்/-ப்பட்டுள்ளது are replaced by short verbs or ஆகும். e.g. «விளக்குகிறேன் பயன்பாட்டுத் தேவைகள் மின்சாரப் பழுதுபார்ப்பு ப» → «சொல்றேன் யூட்டிலிட்டி சர்வீஸ் எலக்ட்ரிக்கல் ரிப்பேர் பெஸ்ட் »
- Existential/stative -உள்ளது/-உண்டு/-ப்பட்டுள்ளது and perfect -ியுள்ளது become இருக்கு and -ிருக்கு/ஆயிருக்கு/ஆயிடுச்சு. e.g. «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்த» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு »
- For actions with a formal Tamil verb (செய்ய/பதிவு செய்ய/ஏற்பாடு செய்ய/திட்டமிட), the spoken form is an English verb or noun plus பண்ணு: book பண்ணலாம், arrange பண்ணலாம், plan பண்ணிருக்கீங்க, site visit பண்ண, ஷெட்யூல் பண்ணணும். e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- High-frequency formal Tamil nouns and verbs have fixed spoken replacements: சரிபார்க்க/உறுதிப்படுத்த become செக் பண்ண/கன்ஃபர்ம் பண்ண; தொகை becomes அமௌன்ட்; கட்டணம் becomes சார்ஜ்/ஃபீ; விவரங்கள் becomes டீடெயில்ஸ்; பதிவு செய்த becomes ரெஜிஸ்டர் பண்ண/நோட் பண்ணு; e.g. «சமர்ப்பித்துள்ளீர்கள் அடுத்த கட்ட நடவடிக்கை அறிய விரும்புகிற» → «சப்மிட் பண்ணீங்க நெக்ஸ்ட் ஸ்டெப் தெரிஞ்சிக்க வேணும் ஹெல்ப் ப»
- Acknowledging uses short particles, not formal assent words: நிச்சயமாக/கண்டிப்பாக becomes சரி, ஓகே or okay; புரிகிறது becomes புரியுது. e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- Need/interest questions drop விரும்புகிறீர்களா/தேவைப்படுகிறதா/வேண்டுமா and use வேணுமா, -ணுமா (தெரியணுமா, சொல்லணுமா), இருக்கா, or a loan plus இருக்கா (interest இருக்கா, டவுட் இருக்கா). e.g. «விண்ணப்ப எண் முழுமையாகப் பெறப்படவில்லை சிக்கல் சேர்க்க விரும» → «அப்ளிகேஷன் நம்பர் முழுசா வரல ப்ராப்ளம் சேர்க்கணுமா»
- Politeness is kept through the plural-polite 2nd person (நீங்க, -ீங்க, -ுங்க) but in contracted spoken form; formal நீங்கள், -தீர்கள், -ுங்கள், -ஆவும் become நீங்க, -தீங்க, -ுங்க. e.g. «1.நீங்கள் தள வருகை செய்தால் உங்கள் வீட்டுக் கடன் அங்கீகரிக்க» → «1. நீங்க site visit பண்ண home loan approved னு அர்த்தம் இல்ல»
- Adverbs and connectors are contracted: -ாக becomes -ா (பொறுமையா, டீடெயிலா, கரெக்டா, நேரா, தனியா, முழுசா); தானாகவே becomes தானா; பிறகுதான் becomes பிறகு தான்; முன் becomes முன்னாடி; இதோ becomes இது தான். e.g. «பதற்றத்தைப் புரிந்து கொள்ள முடிகிறது பொறுமையாக இருங்கள் உறுத» → «டென்ஷன் புரியுது கொஞ்சம் பொறுமையா இருங்க கன்ஃபார்மா சொல்ல சர»
```

## te-IN — 14 skills

Category coverage: Colloquial grammar & morphology 3, Spoken sentence construction 1, Natural code-mixing 1, Register & politeness 1, Pragmatics 2, Confirmations/clarifications/acknowledgements 3, Domain & everyday vocabulary 1, Numbers, dates, amounts 0, Written vs spoken 1, Context-dependent usage 1

**Not extracted for this language:** Numbers, dates, amounts.

### TE-S1 · Colloquial grammar & morphology · Weakly empirical (support 99, model confidence high)
- **Principle:** Replace the formal polite-ability request -గలరా (చెప్పగలరా, తెలియజేయగలరా, వేచి ఉండగలరా) with the plain interrogative -తారా/-స్తారా (చెప్తారా, చూస్తారా, wait చేస్తారా?). This is the most frequent suffix change in the corpus (99 rows) and pairs with చెప్పగలరా->చెప్తారా (60) and తెలియజేయగలరా->చెప్తారా (32).
- **Use when:** For any request for information (order number, address, OTP, phone number) end with చెప్తారా? instead of చెప్పగలరా/తెలియజేయగలరా. Add అండి for extra politeness when needed.
- **Example:** «మీ ఆర్డర్ నంబర్ చెప్పగలరా?» → «మీ order number చెప్తారా?»
  - evidence COL-5c02584ad6 (e_commerce): «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
  - evidence COL-a72f4acbe8 (e_commerce): «మళ్ళీ చెప్పగలరా; అదనపు అంకెలు ఉన్నట్లున్నాయి» → «order number ఇంకోసారి చెప్తారా?; కొన్ని digits ఎక్కువగా ఉన్నట్టుంది»
  - evidence COL-e4c84eec87 (e_commerce): «నా సమాధానం మీకు అర్థం కాలేదని భావిస్తున్నాను; విజయవంతంగా పూర్తయిందో లేదో; చెప్పగలరా» → «నా answer clearగా లేదనుకుంటా; payment success అయిందో లేదో; order number లేదా login number »
- **Counterexample / limit:** A bare imperative -ండి (చెప్పండి) is also accepted as a native form for the same request (COL-657bb91bc2, COL-7cec9f3a7d, COL-888ffd8651); the corpus does not show that చెప్తారా is mandatory, only preferred over -గలరా.

### TE-S2 · Colloquial grammar & morphology · Empirical (support 26, model confidence medium)
- **Principle:** Use first-person intention/offer forms instead of ability forms: -యగలను -> -స్తాను (check చేయగలను -> check చేస్తాను), and offers with -మంటారా/-నుకుంటున్నారా become short -నా/-ా questions (book చేయనా, పంపనా, schedule చేయాలా?).
- **Use when:** State what you will do with the simple future (check చేస్తాను, help చేస్తాను). When offering an action, ask the short form: 'మీ కోసం book చేయనా?', 'OTP పంపనా?', 'మళ్లీ schedule చేయాలా?' rather than 'చేయమంటారా / చేయాలనుకుంటున్నారా'.
- **Example:** «నేను మీ కోసం ఈ అపాయింట్‌మెంట్‌ను బుక్ చేయమంటారా?» → «మీ కోసం book చేయనా?»
  - evidence COL-7310647c81 (e_commerce): «సరిగ్గా తనిఖీ చేయగలను» → «order status check చేస్తాను»
  - evidence COL-8244d8a9e7 (e_commerce): «సరైన సైజు రీప్లేస్‌మెంట్ గురించి; తనిఖీ చేయగలను» → «మీరు ఏ item order చేశారో చెప్పండి, అప్పుడు size replacement check చేస్తాను.»
  - evidence COL-850894b7ef (healthcare): «చర్మవ్యాధి నిపుణుడిని; వ్యక్తిగతంగా; మీ కేసుకు ఏది ఉత్తమమో; బుకింగ్ ప్రక్రియ; ఏ తేదీ మీకు » → «dermatologist; in-person; మీ caseకి ఏది betterో; booking ఎలా చేయాలో; ఏ date convenient?; c»
- **Counterexample / limit:** Some -గలను forms survive in SAID (COL-a53be2e963 'చెక్ చేయగలను', COL-892d976b16, COL-b6765d0769 'confirm చేయగలను'), so ability phrasing is not always wrong when real capability is being stated.

### TE-S3 · Colloquial grammar & morphology · Weakly empirical (support 50, model confidence medium)
- **Principle:** Use colloquial contractions: -వచ్చు -> -ొచ్చు (చేయొచ్చు, ఉండొచ్చు, పెరగొచ్చు); -ము plural-1st -> -ం (చూస్తాం, చెప్తాం, ఇస్తాం); formal passive/neutral 'ఉంది' phrasing -> అయింది/అయ్యాయి ('book అయింది', 'verify అయ్యాయి').
- **Use when:** Write possibility as -ొచ్చు, 'we' as -ం, and report completed system events with 'X అయింది' instead of 'చేయబడింది'.
- **Example:** «విజయవంతంగా బుక్ చేయబడింది; మీ వివరాలను నమోదు చేసుకోవచ్చు» → «appointment book అయింది; details enter చేయొచ్చు»
  - evidence COL-c1e0802c83 (banking): «వ్యాపార రుజువు, కనీస నిల్వ, చట్టబద్ధంగా, సందర్శించాలి, దరఖాస్తు చేయవచ్చు» → «వ్యాపారం ఉందని చూపించే పత్రం, accountలో ఉంచాల్సిన కనీస డబ్బు, చట్ట ప్రకారం, వెళ్లాలి, appl»
  - evidence COL-e841dab5db (healthcare): «రెండు విధాలుగా చేయవచ్చు; మీ వివరాలను నమోదు చేసుకోవచ్చు; గుర్తింపు రుజువు; నమోదు చేసుకోవచ్చ» → «రెండు ways లో చేయొచ్చు; details enter చేయొచ్చు; ID proof; register చేయొచ్చు; మా staff»
  - evidence COL-1c50577747 (home_services): «1. సుమారుగా 2. ఉండవచ్చు 3. కేవలం అంచనా మాత్రమే 4. అదనపు విడిభాగాలు 5. తీవ్రత 6. పెరగవచ్చు» → «1. దాదాపు 2. ఉండొచ్చు 3. ఇది ఎస్టిమేట్ మాత్రమే 4. ఎక్స్‌ట్రా స్పేర్ పార్ట్స్ 5. సీరియస్‌నె»
- **Counterexample / limit:** -వచ్చు is kept in some SAID rows (COL-b7d78d5dfc 'check చేసుకోవచ్చు', COL-c4fb566bcc 'book చేసుకోవచ్చు'), so the contraction is a preference, not a rule.

### TE-S4 · Natural code-mixing · Weakly empirical (support 600, model confidence high)
- **Principle:** Core English nouns and verb stems are used in Telugu script flow, with Telugu light verbs: check చేయ/చేస్తాను (100+33), wait చేయండి/చేస్తారా (41+24), call చేయండి/చేసినందుకు (37+35), help చేయ/చేస్తాను (24+15), confirm/verify/book/submit + చేయ/అయ. Use English stem + చేయ/అవ్వ/అయ.
- **Use when:** Say 'check చేస్తాను', 'ఒక్క minute wait చేస్తారా?', 'confirm చేయాలి', 'book చేసుకోవచ్చు', 'submit చేయాలి'; use 'అయింది/అవుతుంది' for system-driven outcomes (book అయింది, confirm అవుతుంది).
- **Example:** «ఒక క్షణం వేచి ఉండగలరా? నేను తనిఖీ చేస్తాను» → «ఒక్క minute wait చేస్తారా? check చేస్తాను»
  - evidence COL-eddfef6852 (banking): «సమర్పించిన పత్రాలు, ధృవీకరిస్తుంది, ప్రక్రియలో» → «మీరు ఇచ్చిన documents, check చేస్తుంది, processలో»
  - evidence COL-b7d78d5dfc (e_commerce): «అంగుళాల, పరిమాణం, పరిశీలించవచ్చు, ధర పరిధిలో, వేగవంతమైన పనితీరును» → «ఇంచ్‌ల, size, check చేసుకోవచ్చు, ఈ budget లో, fast గా పనిచేసే దాన్ని»
  - evidence COL-f75f65d181 (e_commerce): «చెల్లింపు, తనిఖీ, వేచి ఉండండి» → «payment, check చేయడం, wait చేయండి»
- **Counterexample / limit:** Not every concept goes English: native verbs persist, e.g. చూస్తాను/చూసుకోవడం for checking (COL-664448bdff, COL-fa498583ff, COL-ec5c302236), 'కనిపించడం లేదు' for not showing (COL-657bb91bc2, COL-77ce7c55c1), and 'ఆగండి అండి' for hold on (COL-ba340594f1, COL-1ea302b89c). Rows tagged 'other/Low' for wait చేయండి show some annotators found even this unusual, so keep variety.

### TE-S5 · Domain & everyday vocabulary · Weakly empirical (support 120, model confidence high)
- **Principle:** Replace Sanskritized/bureaucratic Telugu terms with the English or common loan term people say: తనిఖీ->check/చెక్, సమాచారం/వివరాలు->details, చెల్లింపు->payment, సందేహాలు/సందేహం->questions/doubts, స్థితి->status, అదనపు->extra, ప్రక్రియ->process, అందుబాటులో->available, నమోదు->enter/register/complaint raise.
- **Use when:** Use payment status, order status, account details, due amount, complaint, estimate, usage, team, OTP in English (script may be Latin or Telugu transliteration). Use 'కంప్లైంట్ రైజ్ చేయనా', 'రిక్వెస్ట్ పెట్టాను' for registering.
- **Example:** «ప్రస్తుత స్థితిని తనిఖీ చేసి తెలియజేయగలరా» → «ఇప్పుడు status check చేసి చెప్తారా»
  - evidence COL-8d0a6252bf (banking): «తనిఖీ చేస్తున్నాను» → «నేను చెక్ చేస్తున్నాను»
  - evidence COL-a53be2e963 (banking): «తనిఖీ చేయగలను» → «చెక్ చేయగలను»
  - evidence COL-e322cc85b4 (home_services): «1. నీటి బిల్లు చెల్లింపు 2. ఓపికగా ఉండండి 3. విజయవంతం కావడానికి 4. సరిచూసి 5. ప్రస్తుత స్థ» → «1. వాటర్ బిల్ పేమెంట్ 2. కొంచెం వెయిట్ చేయండి 3. సక్సెస్ అవ్వడానికి 4. చెక్ చేసి 5. ఇప్పుడ»
- **Counterexample / limit:** Not all formal nouns are swapped: COL-258fa4d42c keeps 'తప్పనిసరి' ('fasting తప్పనిసరి'), and COL-c1e0802c83 replaces a formal term with a plain Telugu description ('వ్యాపారం ఉందని చూపించే పత్రం') rather than English. In banking, COL-dd346d2070 'నిర్ధారించుకోవడానికి' became 'confirm చేసుకోవడానికి' but COL-c8c4266bce offered both English and Telugu ('beneficiary details / receiver's details').

### TE-S6 · Register & politeness · Weakly empirical (support 55, model confidence high)
- **Principle:** Swap formal verbs of telling/explaining for the everyday verb చెప్పు: తెలియజేస్తాను/వివరిస్తాను->చెప్తాను (6+5), తెలియజేయండి->చెప్పండి (6), తెలియజేస్తారు->చెప్తారు (6), తెలియజేస్తారా->చెప్తారా (5).
- **Use when:** Use చెప్తాను/చెప్పండి/చెప్తారు for every inform/explain/tell construction; keep the sentence short.
- **Example:** «వివరాలు తెలియజేస్తాను» → «details చెప్తాను»
  - evidence COL-b62b02dc16 (e_commerce): «అందుబాటులో, తెలియజేస్తాను, ప్రాధాన్యత, ఉదాహరణకు, నాణ్యత, పనితీరు» → «available లో, చెప్తాను, ముఖ్యన్గా, for example, quality, performance»
  - evidence COL-c52f49ba59 (home_services): «1. ధృవీకరించే ప్రక్రియ పూర్తయిన తర్వాతే 2. మరియు 3. ఖచ్చితంగా 4. మీరు పంపిన లింక్ ద్వారా 5» → «1. వెరిఫై అయ్యాకే 2. (drop it) 3. కరెక్ట్‌గా 4. నేను పంపిన లింక్‌తో 5. చెప్తాను»
  - evidence COL-1ea302b89c (home_services): «1. తెలియజేస్తాను 2. వేచి ఉండండి 3. సమయం పడుతోంది» → «1. చెప్తాను 2. ఆగండి అండి 3. టైమ్ పడుతోంది»
- **Counterexample / limit:** For a long explanation of options, COL-8924c3c073 has 'steps చెప్తాను' while COL-87e96d8de1 also uses 'difference చెప్తాను'; no rows show a different verb preferred, so no limit visible beyond tone (add 'అండి' when needed).

### TE-S7 · Spoken sentence construction · Weakly empirical (support 150, model confidence high)
- **Principle:** Drop the literary connector మరియు (58 rows) and use bare juxtaposition, 'ఇంకా', or a short 'and' pause; replace సంబంధించి->గురించి (12), దీనివల్ల->అప్పుడు/అందుకే (10), వంటివి->లాంటివి (9), ప్రస్తుతం->ఇప్పుడు (17), ఖచ్చితంగా->తప్పకుండా/కరెక్ట్‌గా (5), తెలుస్తోంది->అనిపిస్తోంది (5), ఉదాహరణకు->ఉదాహరణకి/అంటే.
- **Use when:** Chain actions in short sentences ('order details, coupon apply అవుతుందో check చేస్తాను'), use 'దీని గురించి', 'లాంటివి', 'ఇప్పుడు', 'తప్పకుండా' as sentence openers.
- **Example:** «ప్రస్తుతం ఖాతా వివరాలను తనిఖీ చేయాలి మరియు తెలియజేయగలరా» → «ఇప్పుడు account details చెక్ చేయాలి, చెప్తారా?»
  - evidence COL-f821a0480c (home_services): «1. తనిఖీ చేయాలి 2. మరియు 3. చెప్పగలరా» → «1. చెక్ చేయాలి 2. (drop it) / ఇంకా 3. చెప్తారా»
  - evidence COL-bbcd4f96c1 (home_services): «1. మరియు 2. ఖాతాను ధృవీకరించుకోవాలి 3. తెలియజేయగలరా» → «1. (drop it) 2. అకౌంట్ వెరిఫై చేయాలి 3. చెప్తారా»
  - evidence COL-8285e78211 (home_services): «1. అర్థం చేసుకున్నాను 2. విద్యుత్ బిల్లు 3. మరియు 4. తెలుస్తోంది 5. సంబంధించి 6. వినియోగాన» → «1. అర్థమైంది అండి 2. కరెంట్ బిల్ 3. (drop it) / ఇంకా 4. అనిపిస్తోంది 5. గురించి 6. యూసేజ్ »
- **Counterexample / limit:** COL-410d7797c6 and COL-7928e0f31e show 'అందుకే' was fine as-is, and COL-410d7797c6 keeps 'పెరిగేకొద్దీ'; many Telugu connectors are accepted, only the bookish ones are replaced.

### TE-S8 · Confirmations/clarifications/acknowledgements · Empirical (support 20, model confidence medium)
- **Principle:** Acknowledging / empathy: collapse 'నేను అర్థం చేసుకున్నాను' (-ం -> -మైంది, 13 rows) to the impersonal 'అర్థమైంది (అండి)', optionally followed by the concern in code-mixed form; apologies use 'సారీ అండి'.
- **Use when:** Open with 'అర్థమైంది అండి' then move straight to the next step or the question; for apology use 'సారీ అండి' or 'Sorry'.
- **Example:** «ఆందోళన చెందుతున్నారని నేను అర్థం చేసుకోగలను» → «delivery గురించి concern ఉందని అర్థమైంది»
  - evidence COL-f8365fa478 (e_commerce): «నేను అర్థం చేసుకున్నాను; దీనిపై; తప్పకుండా సహాయం చేస్తాను» → «అర్థమైంది; దీనిలో help చేస్తాను; ముందు payment ఏ methodలో ---»
  - evidence COL-e295a4f209 (e_commerce): «ఆందోళన చెందుతున్నారని నేను అర్థం చేసుకోగలను; చెప్పగలరా» → «delivery గురించి concern ఉందని అర్థమైంది; order number చెప్తారా?»
  - evidence COL-8cb299398f (e_commerce): «అర్థం చేసుకున్నాను; తదుపరి చర్యల గురించి; చెప్పగలరా» → «అర్థమైంది; next step ఏంటో చెప్తాను; order number చెప్తారా?»
- **Counterexample / limit:** COL-a30b64d9a8 shows empathy in a longer native form ('చిరాకుగా ఉంటుంది కదా', 'మళ్ళీ మళ్ళీ'), so a fully English empathy phrase is not the only option; COL-d4b1e02833 uses English 'sorry for the inconvenience'.

### TE-S9 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 60, model confidence medium)
- **Principle:** Confirming, asking and clarifying use short tag/question forms: 'కదా?', 'అంటే ...', 'మళ్లీ check చేసి చెప్పండి', 'digit by digit చెప్తారా?', 'ఏమైనా questions ఉన్నాయా?', and 'ఇంకేమైనా help కావాలా?' instead of 'ఇంకేమైనా తెలుసుకోవాలనుకుంటున్నారా'. Request for repetition or spelling uses digits/letters in English.
- **Use when:** Confirm intent with 'X కదా?'; ask 'ఇంకేమైనా help కావాలా?' after finishing; clarify with 'అంటే ...?'; for numbers use 'digit/number' English words.
- **Example:** «మీకు ఏమైనా సందేహాలు ఉన్నాయా? / డెలివరీ చిరునామాను చెప్పగలరా» → «ఏమైనా doubt ఉందా? / delivery address చెప్తారా?»
  - evidence COL-5c02584ad6 (e_commerce): «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
  - evidence COL-a72f4acbe8 (e_commerce): «మళ్ళీ చెప్పగలరా; అదనపు అంకెలు ఉన్నట్లున్నాయి» → «order number ఇంకోసారి చెప్తారా?; కొన్ని digits ఎక్కువగా ఉన్నట్టుంది»
  - evidence COL-b9e2bffcf0 (healthcare): «ఒక్కొక్క అంకెగా చెప్పగలరా» → «Numberని ఒక్కొక్క digitగా చెప్తారా?»
- **Counterexample / limit:** The corpus shows 'ఏమైనా doubt ఉందా' (COL-c79636e0b5) and 'questions ఉన్నాయా' (COL-258fa4d42c, COL-03f2c1c747) as both accepted; no single form is required.

### TE-S10 · Pragmatics · Empirical (support 120, model confidence high)
- **Principle:** Holding the line: replace 'ఒక క్షణం వేచి ఉండగలరా/ఉండండి' with 'కాసేపు/ఒక్క minute/ఒక్కసారి wait చేయండి/చేస్తారా?' right after saying what you are checking ('systemలో check చేస్తాను, కాసేపు wait చేస్తారా?').
- **Use when:** Announce the action first (check చేస్తున్నాను) then ask for a short wait; 'ఆగండి అండి' is a native alternative.
- **Example:** «ఒక క్షణం వేచి ఉండగలరా?» → «కాసేపు wait చేస్తారా?»
  - evidence COL-f3cefb6c10 (e_commerce): «ఆర్డర్ నంబర్ ... యొక్క స్థితిని; ఒక క్షణం వేచి ఉండండి» → «ఈ order status check చేస్తాను; కాసేపు wait చేయండి»
  - evidence COL-f2666a6306 (e_commerce): «సిస్టమ్‌లో తనిఖీ చేస్తాను; ఒక క్షణం వేచి ఉండగలరా» → «systemలో check చేస్తాను; కాసేపు wait చేస్తారా?»
  - evidence COL-d4b3e62e58 (e_commerce): «ఉపయోగించి నేను ఆర్డర్‌ను కనుగొంటున్నాను; ఒక క్షణం వేచి ఉండండి» → «phone numberతో order check చేస్తున్నాను; కాసేపు wait చేయండి»
- **Counterexample / limit:** Three e_commerce rows tagged 'other/Low' (COL-f75f65d181, COL-fa498583ff, COL-83775cfae1) mark both formal and the 'wait చేయండి' sides as unnatural by annotators, so confidence on exact phrasing is less than on the general direction.

### TE-S11 · Confirmations/clarifications/acknowledgements · Empirical (support 120, model confidence high)
- **Principle:** Closing: replace శుభదినం / సంప్రదించినందుకు ధన్యవాదాలు / దయచేసి సంప్రదించండి / వెనుకాడకండి / సెలవు with a short code-mixed close: 'call చేసినందుకు thanks', 'ఇంకేమైనా help కావాలంటే call చేయండి', 'help చేయగలిగినందుకు happy', then 'bye' / 'Have a nice day అండి' / 'ఉంటాను అండి'.
- **Use when:** Structure: thanks for calling + invitation to call again + English bye/take care. Add 'అండి' after the English wish for politeness.
- **Example:** «సంప్రదించినందుకు ధన్యవాదాలు; శుభదినం» → «call చేసినందుకు thanks; bye»
  - evidence COL-ba45f70b6e (e_commerce): «మీ ఆర్డర్‌ను పూర్తి చేయగలరు; అదనపు ప్రశ్నలు ఉంటే మమ్మల్ని సంప్రదించవచ్చు; శుభదినం» → «order complete చేసుకోవచ్చు; ఇంకేమైనా questions ఉంటే మాకు call చేయండి; bye»
  - evidence COL-58df06ec10 (e_commerce): «దయచేసి సంప్రదించండి; శుభదినం» → «ఇంకేమైనా help కావాలంటే call చేయండి; bye»
  - evidence COL-be271602cd (e_commerce): «మమ్మల్ని సంప్రదించడానికి వెనుకాడరు; శుభదినం» → «ఇంకేమైనా help కావాలంటే మాకు call చేయండి; bye»
- **Counterexample / limit:** Not purely English: COL-0e894d3c6a prefers native 'జాగ్రత్తగా వెళ్ళిరండి / సేఫ్ జర్నీ అండి' for travel, and COL-910045e0d7 'ఉంటాను అండి' is native; 'ఇంకేమైనా ఉంటే చెప్పండి' (COL-5e4eab2989, COL-8a65d28993) is a Telugu-only close.

### TE-S12 · Pragmatics · Weakly empirical (support 80, model confidence medium)
- **Principle:** Remove self-referential/formal scaffolding: drop 'నేను' (82 dropped), 'మీకు' (55), 'దయచేసి' (62), 'మరియు' (83), and hedged openers ('ముఖ్య గమనిక') and move straight to the content; keep 'అండి' as the politeness marker rather than 'దయచేసి'.
- **Use when:** Omit explicit subject/dative pronouns when context is clear ('check చేస్తాను', not 'నేను మీ కోసం తనిఖీ చేస్తాను'); say 'ఒక విషయం' instead of 'ముఖ్య గమనిక'; use 'కాసేపట్లో/త్వరలో' for soon.
- **Example:** «దయచేసి మీ ఆర్డర్ నంబర్ నేను చెక్ చేసే వరకు వేచి ఉండండి» → «order number చెప్పండి, నేను wait చేస్తాను»
  - evidence COL-eb4423255b (e_commerce): «“వివరాలను నేను మీకు అందిస్తాను”; “కనీసం ₹1500 ఖర్చు చేయాలి”; “వర్తించకపోవచ్చు”; “ఒకసారి మా» → «I’ll give you the details; minimum spend ₹1500; may not apply; one-time use; more specific»
  - evidence COL-372c386912 (e_commerce): «“కూపన్‌ను వర్తింపజేయడానికి ప్రయత్నిస్తున్నారు”; “నిర్దిష్ట నిబంధనలు మరియు షరతులు”; “కలిగి » → «trying to apply the coupon; specific terms and conditions; whether it has them; I’ll check»
  - evidence COL-f8365fa478 (e_commerce): «నేను అర్థం చేసుకున్నాను; దీనిపై; తప్పకుండా సహాయం చేస్తాను» → «అర్థమైంది; దీనిలో help చేస్తాను; ముందు payment ఏ methodలో ---»
- **Counterexample / limit:** COL-6d855ea622 keeps 'నేను' in the spoken form ('నేను wait చేస్తాను') and COL-d074931478 keeps 'నేను check చేసే వరకు', so subject pronoun is dropped only when it is redundant.

### TE-S13 · Context-dependent usage · Empirical (support 80, model confidence medium)
- **Principle:** Domain vocabulary patterns: e_commerce (order, coupon, payment, delivery attempt fail అయింది, in transit); healthcare (appointment, slot, sample collection, fasting, test, doctor, SMS confirmation); home_services (కరెంట్ బిల్, usage, MCB trip అయ్యాయి, complaint raise, estimate, visit fee, స్టేటస్); loans_credit (application form fill, documents submit, eligibility check, tenure, draft/save అయి). English keywords stay in Latin script in e_commerce/healthcare; home_services rows write them in Telugu transliteration (చెక్, స్టేటస్, అకౌంట్).
- **Use when:** Match domain keywords: use English nouns for system objects (order, slot, appointment, coupon, status, OTP) and Telugu only for connectives and verbs.
- **Example:** «డెలివరీ ప్రయత్నం విఫలమైంది» → «delivery attempt fail అయింది»
  - evidence COL-0a4af60220 (e_commerce): «“ఇతర కూపన్ కోడ్‌లు లేకపోతే”; “మీ ఎలక్ట్రానిక్ వస్తువు ఆర్డర్‌కు”; “వర్తించాలంటే”; “వర్తిస్» → «ఇంకో coupon code లేకపోతే, మీ electronic item ₹1500కి పైగా ఉంటే BIG0131 apply అవుతుంది. Che»
  - evidence COL-537229229f (e_commerce): «రవాణా చేయబడుతోంది; వెళ్లే మార్గంలో ఉంటుంది; డెలివరీ చేయడానికి బయలుదేరింది» → «transport అవుతోంది; local hubకి వెళ్తోంది; deliveryకి బయలుదేరింది»
  - evidence COL-d4b1e02833 (e_commerce): «డెలివరీ ప్రయత్నం విఫలమైందని; రికార్డులు చూపుతున్నాయి; రీ-అటెంప్ట్ షెడ్యూల్ చేయడానికి అవకాశ» → «delivery attempt fail అయింది; మా systemలో అలా ఉంది; re-attempt ఉండదు; మళ్లీ కొత్త order చే»
- **Counterexample / limit:** Banking, telecom, real estate and travel have few rows (71, 49, 96, 138 entries), so patterns there are thin; COL-d8a5ee30ee (real_estate) only shows 'ధరకు సంబంధించి -> గురించి', and COL-0e894d3c6a travel keeps native phrasing.

### TE-S14 · Written vs spoken · Weakly empirical (support 45, model confidence medium)
- **Principle:** Write for the ear, not the page: replace passive/impersonal constructions (బుక్ చేయబడింది, పంపబడుతుంది, నిర్ధారణ సందేశం) with active 'X అయింది / X వస్తుంది' and plain nouns (confirmation SMS వస్తుంది), shorten nominalized chains, and swap 'విజయవంతంగా' for 'success అయింది' or drop it.
- **Use when:** Prefer a subject-dropped short clause per fact; write 'order కొద్దిసేపట్లో confirm అవుతుంది', not 'ఆర్డర్ కన్ఫర్మేషన్ కొద్ది సమయంలోనే జరుగుతుంది'.
- **Example:** «విజయవంతంగా బుక్ చేయబడింది; నిర్ధారణ సందేశం పంపబడుతుంది» → «appointment book అయింది; confirmation SMS వస్తుంది»
  - evidence COL-40052e9073 (healthcare): «విజయవంతంగా బుక్ చేయబడింది; రిజిస్టర్డ్ మొబైల్ నంబర్‌కు; నిర్ధారణ సందేశం పంపబడుతుంది» → «appointment book అయింది; మీ mobile number కి confirmation SMS వస్తుంది; ఇంకేమైనా help కావా»
  - evidence COL-90d0688bca (healthcare): «మీ సహనానికి ధన్యవాదాలు; విజయవంతంగా బుక్ చేయబడింది; అపాయింట్‌మెంట్ వివరాలతో కూడిన» → «wait చేసినందుకు thanks; appointment book అయింది; appointment details ఉన్న SMS వస్తుంది»
  - evidence COL-defe6e31e2 (healthcare): «విజయవంతంగా బుక్ చేయబడింది; అడగగలరు» → «appointment successfully book అయింది; ఇంకేమైనా కావాలంటే చెప్పండి»
- **Counterexample / limit:** COL-defe6e31e2 keeps 'successfully book అయింది' with English 'successfully', so 'విజయవంతంగా' is replaced rather than the idea of success being dropped.

**This corpus cannot teach (te-IN):** Anything about CUSTOMER speech, turns, or how agents respond to customer register. · Phonetics, prosody, intonation, or TTS pronunciation of code-mixed words; this corpus has text only. · Automotive-domain terminology (service, warranty, test drive, vehicle parts); the corpus excludes automotive. · Dialectal differences between Telangana and Andhra Telugu; no regional labels exist. · Frequency of use in real calls (rows are corrections of LLM output, not natural frequency). · Honorific choice by customer age/gender; only 'అండి' appears as a recurring marker and no audience labels exist. · Which of several equally accepted forms is best in a given context (SAID often lists alternatives separated by '/').

**Exactly what the author receives (rendered block):**
```
- Replace the formal polite-ability request -గలరా (చెప్పగలరా, తెలియజేయగలరా, వేచి ఉండగలరా) with the plain interrogative -తారా/-స్తారా (చెప్తారా, చూస్తారా, wait చేస్తారా?). e.g. «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
- Core English nouns and verb stems are used in Telugu script flow, with Telugu light verbs: check చేయ/చేస్తాను, wait చేయండి/చేస్తారా, call చేయండి/చేసినందుకు, help చేయ/చేస్తాను, confirm/verify/book/submit + చేయ/అయ. e.g. «సమర్పించిన పత్రాలు, ధృవీకరిస్తుంది, ప్రక్రియలో» → «మీరు ఇచ్చిన documents, check చేస్తుంది, processలో»
- Replace Sanskritized/bureaucratic Telugu terms with the English or common loan term people say: తనిఖీ->check/చెక్, సమాచారం/వివరాలు->details, చెల్లింపు->payment, సందేహాలు/సందేహం->questions/doubts, స్థితి->status, అదనపు->extra, ప్రక్రియ->process, అందుబాటులో->ava e.g. «తనిఖీ చేస్తున్నాను» → «నేను చెక్ చేస్తున్నాను»
- Swap formal verbs of telling/explaining for the everyday verb చెప్పు: తెలియజేస్తాను/వివరిస్తాను->చెప్తాను, తెలియజేయండి->చెప్పండి, తెలియజేస్తారు->చెప్తారు, తెలియజేస్తారా->చెప్తారా. e.g. «అందుబాటులో, తెలియజేస్తాను, ప్రాధాన్యత, ఉదాహరణకు, నాణ్యత, పని» → «available లో, చెప్తాను, ముఖ్యన్గా, for example, quality, per»
- Drop the literary connector మరియు and use bare juxtaposition, 'ఇంకా', or a short 'and' pause; replace సంబంధించి->గురించి, దీనివల్ల->అప్పుడు/అందుకే, వంటివి->లాంటివి, ప్రస్తుతం->ఇప్పుడు, ఖచ్చితంగా->తప్పకుండా/కరెక్ట్‌గా, తెలుస్తోంది->అనిపిస్తోంది, ఉదాహరణకు->ఉదాహర e.g. «1. తనిఖీ చేయాలి 2. మరియు 3. చెప్పగలరా» → «1. చెక్ చేయాలి 2. (drop it) / ఇంకా 3. చెప్తారా»
- Holding the line: replace 'ఒక క్షణం వేచి ఉండగలరా/ఉండండి' with 'కాసేపు/ఒక్క minute/ఒక్కసారి wait చేయండి/చేస్తారా?' right after saying what you are checking ('systemలో check చేస్తాను, కాసేపు wait చేస్తారా?'). e.g. «ఆర్డర్ నంబర్ ... యొక్క స్థితిని; ఒక క్షణం వేచి ఉండండి» → «ఈ order status check చేస్తాను; కాసేపు wait చేయండి»
- Closing: replace శుభదినం / సంప్రదించినందుకు ధన్యవాదాలు / దయచేసి సంప్రదించండి / వెనుకాడకండి / సెలవు with a short code-mixed close: 'call చేసినందుకు thanks', 'ఇంకేమైనా help కావాలంటే call చేయండి', 'help చేయగలిగినందుకు happy', then 'bye' / 'Have a nice day అండి' / e.g. «మీ ఆర్డర్‌ను పూర్తి చేయగలరు; అదనపు ప్రశ్నలు ఉంటే మమ్మల్ని సం» → «order complete చేసుకోవచ్చు; ఇంకేమైనా questions ఉంటే మాకు cal»
- Use first-person intention/offer forms instead of ability forms: -యగలను -> -స్తాను (check చేయగలను -> check చేస్తాను), and offers with -మంటారా/-నుకుంటున్నారా become short -నా/-ా questions (book చేయనా, పంపనా, schedule చేయాలా?). e.g. «సరిగ్గా తనిఖీ చేయగలను» → «order status check చేస్తాను»
- Use colloquial contractions: -వచ్చు -> -ొచ్చు (చేయొచ్చు, ఉండొచ్చు, పెరగొచ్చు); -ము plural-1st -> -ం (చూస్తాం, చెప్తాం, ఇస్తాం); formal passive/neutral 'ఉంది' phrasing -> అయింది/అయ్యాయి ('book అయింది', 'verify అయ్యాయి'). e.g. «వ్యాపార రుజువు, కనీస నిల్వ, చట్టబద్ధంగా, సందర్శించాలి, దరఖాస» → «వ్యాపారం ఉందని చూపించే పత్రం, accountలో ఉంచాల్సిన కనీస డబ్బు»
- Acknowledging / empathy: collapse 'నేను అర్థం చేసుకున్నాను' to the impersonal 'అర్థమైంది (అండి)', optionally followed by the concern in code-mixed form; apologies use 'సారీ అండి'. e.g. «నేను అర్థం చేసుకున్నాను; దీనిపై; తప్పకుండా సహాయం చేస్తాను» → «అర్థమైంది; దీనిలో help చేస్తాను; ముందు payment ఏ methodలో --»
```

## kn-IN — 12 skills

Category coverage: Colloquial grammar & morphology 1, Spoken sentence construction 1, Natural code-mixing 1, Register & politeness 1, Pragmatics 2, Confirmations/clarifications/acknowledgements 4, Domain & everyday vocabulary 1, Numbers, dates, amounts 0, Written vs spoken 0, Context-dependent usage 1

**Not extracted for this language:** Numbers, dates, amounts, Written vs spoken.

### KN-S1 · Natural code-mixing · Weakly empirical (support 1643, model confidence high)
- **Principle:** Service actions are expressed as an English noun/verb stem plus the Kannada light verb ಮಾಡ (check ಮಾಡ್ತೀನಿ, confirm ಮಾಡ್ತೀರಾ, wait ಮಾಡಿ, verify ಮಾಡಬೇಕು, book ಮಾಡ್ಲಾ, raise ಮಾಡಬೇಕು, call ಮಾಡಿ, start ಮಾಡ್ಲಾ) instead of a pure-Kannada formal verb (ಪರಿಶೀಲಿಸು, ದೃಢೀಕರಿಸು, ಕಾಯ್ದಿರಿಸು, ಪ್ರಾರಂಭಿಸು, ಕಾಯಿರಿ). Light-verb patterns total 1643 in the corpus; check+ಮಾಡ alone 345, wait+ಮಾಡ 130, call+ಮಾಡ 90, confirm+ಮಾಡ 74.
- **Use when:** For checking, waiting, confirming, verifying, booking, noting, raising, submitting, starting, trying and using, write English stem + ಮಾಡ inflected in spoken form (ಮಾಡ್ತೀನಿ, ಮಾಡ್ತಿದ್ದೀನಿ, ಮಾಡಿ, ಮಾಡ್ಲಾ, ಮಾಡೋಕೆ). Intransitive status verbs take ಆಗ (verify ಆಗಿದೆ, complete ಆಯ್ತಾ, clear ಆಗಿ, depend ಆಗುತ್ತೆ, update ಆಗಿಲ್ಲ).
- **Example:** «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «details check ಮಾಡ್ತಿದ್ದೀನಿ, ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ»
  - evidence COL-4e66fe1281 (banking): «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP ಬಂದಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸುವಿರಾ» → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check ಮಾಡಿ»
  - evidence COL-ffc0eaed95 (banking): «ನೀವು ಲಿಂಕ್ ಓಪನ್ ಮಾಡಿದ್ದೀರಿ ಎಂದು ತಿಳಿಸಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು; ವೆರಿಫಿಕೇಶನ್ ಪ್ರಕ್ರಿಯೆ ಯಶಸ್ವಿಯಾ» → «link open ಮಾಡಿದ್ದಕ್ಕೆ thanks; verification complete ಆಯ್ತಾ?; ಅದು complete ಆದ್ಮೇಲೆ transacti»
  - evidence COL-64d17b36ca (banking): «ನಿಮ್ಮ ಮಾತಿನ ಅರ್ಥ ನನಗೆ ಸರಿಯಾಗಿ ತಿಳಿಯಲಿಲ್ಲ; ಪ್ರಕ್ರಿಯೆಯನ್ನು ಪೂರ್ಣಗೊಳಿಸಿದ್ದೀರಿ ಎಂದು ಹೇಳುತ್ತಿದ್» → «ನೀವು ಹೇಳಿದ್ದು ಅರ್ಥ ಆಯ್ತು; link open ಮಾಡಿ complete ಮಾಡಿದ್ದೀರಾ; ಈಗ transaction check ಮಾಡ್ತೀನ»
- **Counterexample / limit:** Not every verb is mixed: ಹೇಳಿ, ಕೊಡಿ, ಕೇಳಿ, ಹುಡುಕ್ತೀನಿ, ನೋಡ್ತೀನಿ, ಕಳಿಸಿದ್ದೀನಿ stay Kannada in the SAID column (COL-4cb27f4dfb, COL-59a8e55520). Do not turn every verb into English+ಮಾಡ.

### KN-S2 · Colloquial grammar & morphology · Empirical (support 280, model confidence high)
- **Principle:** Spoken Kannada contracts the formal written verb endings: -ುತ್ತಿದ್ದೇನೆ/-ುತ್ತೇನೆ becomes -್ತಿದ್ದೀನಿ/-್ತೀನಿ, -ುತ್ತಿದ್ದೀರಿ becomes -್ತಿದ್ದೀರಾ, -ಲು becomes -ೋಕೆ, -ದರೆ becomes -ರೆ (ಬೇಕಿದ್ರೆ), -ಾಗಿ-based 'for' becomes -ಕ್ಕೆ (ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ), -ಬಹುದೇ/-ವಿರಾ becomes -್ತೀರಾ. Question particle -ಏ becomes -ಾ (ಬಂದಿದೆಯಾ, ಬೇಕಾ).
- **Use when:** Write first-person present/future as ಮಾತಾಡ್ತಿದ್ದೀನಿ, ಹೇಳ್ತೀನಿ, ಮಾಡ್ತೀನಿ; infinitive/purpose as ಮಾಡೋಕೆ, ನೋಡೋಕೆ, ಹುಡುಕೋಕೆ; conditionals as ಇದ್ರೆ, ಬೇಕಿದ್ರೆ, ಇನ್ನೇನಾದ್ರೂ; 'for X' as -ಕ್ಕೆ; yes/no questions end in -ಾ or -ಆ (ಆಯ್ತಾ, ಬೇಕಾ, ಇದೆಯಾ); past -ಆಯಿತು becomes ಆಯ್ತು (ಅರ್ಥ ಆಯ್ತು). Cause/reason 'ಕ್ಕಾಗಿ' becomes -ಕ್ಕೆ.
- **Example:** «ನೀವು ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಅರ್ಥವಾಗುತ್ತಿಲ್ಲ» → «ನೀವು ಏನು ಹೇಳ್ತಿದ್ದೀರಾ ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ»
  - evidence COL-91d75edaf7 (banking): «ಅಧಿಕೃತವಾಗಿ ತನಿಖೆ ಮಾಡಲು; ಡಿಸ್‌ಪ್ಯೂಟ್ ಸರ್ವಿಸ್ ರಿಕ್ವೆಸ್ಟ್; ದಾಖಲಿಸಬೇಕಾಗುತ್ತದೆ; ಮರುಪಾವತಿಸಲು ಕ್ರ» → «investigate ಮಾಡೋಕೆ; dispute request; raise ಮಾಡಬೇಕು; ತಪ್ಪಿದ್ರೆ ಹಣ ವಾಪಸ್ ಮಾಡ್ತಾರೆ; ಕೆಲವು wor»
  - evidence COL-3f7c33d824 (banking): «ಇನ್ನೇನಾದರೂ ಸಹಾಯ ಬೇಕಿದ್ದರೆ ದಯವಿಟ್ಟು ತಿಳಿಸಿ; ಶುಭ ದಿನ» → «ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ; thanks»
  - evidence COL-45820937d1 (banking): «ಕರೆ ಮಾಡಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು; ನಾನು ಚೈತ್ರ ಮಾತನಾಡುತ್ತಿದ್ದೇನೆ» → «ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ ಥ್ಯಾಂಕ್ಸ್, ನಾನು ಚೈತ್ರ ಮಾತಾಡ್ತಿದ್ದೀನಿ»
- **Counterexample / limit:** Not all contraction is required: COL-6ccd4b73bc keeps ಕರೆ ಮಾಡಿದ್ದಕ್ಕಾಗಿ-style ಧನ್ಯವಾದಗಳು in the SAID text (ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು), and COL-f56c6efa25 is labelled only 'slightly scripted', not strongly unnatural. Contraction marks register, it is not a correctness requirement.

### KN-S3 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 40, model confidence high)
- **Principle:** Requests for information are phrased as a plain verb + -ತೀರಾ (ಹೇಳ್ತೀರಾ?, ಕೊಡ್ತೀರಾ?, confirm ಮಾಡ್ತೀರಾ?) or a bare imperative (ಹೇಳಿ, ಕೊಡಿ), not -ಬಹುದೇ / -ವಿರಾ / -ಬಲ್ಲಿರಾ and not ದಯವಿಟ್ಟು.
- **Use when:** Ask for ID/number/name with the English noun + ಹೇಳ್ತೀರಾ / ಕೊಡ್ತೀರಾ (registered mobile number ಕೊಡ್ತೀರಾ?, order ID ಹೇಳ್ತೀರಾ?). Use native verbs ಹೇಳು/ಕೊಡು, not ತಿಳಿಸು/ನೀಡು/ನಮೂದಿಸು. Drop ದಯವಿಟ್ಟು and let the -ತೀರಾ question carry the politeness. For quick lists, one question per turn with a short reason (ಅದರಿಂದ check ಮಾಡೋಕೆ ಸುಲಭ ಆಗುತ್ತೆ).
- **Example:** «ನಿಮ್ಮ ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ತಿಳಿಸುವಿರಾ» → «ನಿಮ್ಮ registered mobile number ಹೇಳ್ತೀರಾ?»
  - evidence COL-b1451a835d (insurance): «ತಿಳಿಸುವಿರಾ» → «ಹೇಳ್ತೀರಾ»
  - evidence COL-e21f0a380d (telecom_internet): «ಸಂಪರ್ಕದ, ಲಭ್ಯವಿದೆಯೇ, ಪರಿಶೀಲಿಸಲು, ನಿಖರವಾದ, ತಿಳಿಸುವಿರಾ» → «connection, available ಇದೆ , check ಮದ್ತಿನಿ , correct address, ಹೇಳ್ತೀರಾ»
  - evidence COL-aaa57865bf (healthcare): «ನಿಮ್ಮ ಹೆಸರನ್ನು ಹೇಳಬಹುದೇ» → «ನಿಮ್ಮ name ಹೇಳ್ತೀರಾ?»
- **Counterexample / limit:** ಹೇಳಿ/ಕೊಡಿ imperatives and ಹೇಳ್ತೀರಾ are the chosen form; ದಯವಿಟ್ಟು was dropped 158 times but COL-8df623c16a keeps a soft ಸ್ವಲ್ಪ ಹೇಳಿ for softening. Counts: ಹೇಳಬಹುದೇ->ಹೇಳ್ತೀರಾ x6, ನೀಡಬಹುದೇ->ಕೊಡ್ತೀರಾ x6, ತಿಳಿಸುವಿರಾ->ಹೇಳ್ತೀರಾ x3.

### KN-S4 · Confirmations/clarifications/acknowledgements · Empirical (support 170, model confidence high)
- **Principle:** Holding/stalling ('please wait while I check') is done in two short clauses: '<thing> check ಮಾಡ್ತಿದ್ದೀನಿ, ಸ್ವಲ್ಪ/ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ'. The formal ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ and ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ are judged call-centre-script.
- **Use when:** Use ಸ್ವಲ್ಪ wait ಮಾಡಿ or ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ after naming what you are checking (account details, booking details, order, transaction ID). ಒಂದು ನಿಮಿಷ ಇರಿ and ಒಂದು ನಿಮಿಷ ಕಾಯಿರಿ also appear and are acceptable. Vary the wording so it is not repeated verbatim across turns.
- **Example:** «ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಕಾಯಿರಿ» → «details check ಮಾಡ್ತಿದ್ದೀನಿ. ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ.»
  - evidence COL-83f4fccf5e (e_commerce): «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ mobile number check ಮಾಡ್ತಿದ್ದೀನಿ, ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ.»
  - evidence COL-ad918cf077 (e_commerce): «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ Order ID ORD785421 check ಮಾಡ್ತಿದ್ದೀನಿ, ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ.»
  - evidence COL-393f5dea11 (home_services): «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «ನಿಮ್ಮ mobile number check ಮಾಡ್ತಿದ್ದೀನಿ, ಸ್ವಲ್ಪ wait ಮಾಡಿ»
- **Counterexample / limit:** ಕಾಯಿರಿ itself is not always replaced: COL-92d2c8951d and COL-f739ecb196 keep ಒಂದು ನಿಮಿಷ ಕಾಯಿರಿ in the SAID text, and COL-6f5de4ad97 uses ಒಂದು ನಿಮಿಷ ಇರಿ. What is rejected is ದಯವಿಟ್ಟು + ಕ್ಷಣ + ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ stacked together (ಕ್ಷಣ appears in 80 dropped-word rows, ದಯವಿಟ್ಟು ಸಮಯ ಕಾಯಿರಿ -> wait x8).

### KN-S5 · Confirmations/clarifications/acknowledgements · Empirical (support 316, model confidence high)
- **Principle:** Closings and sign-offs are short and code-mixed: 'ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ', 'call ಮಾಡಿದ್ದಕ್ಕೆ thanks', and wishes like ಒಳ್ಳೆ ದಿನವಾಗಲಿ or 'have a good day'. The stock ಶುಭ ದಿನ, ದಯವಿಟ್ಟು ತಿಳಿಸಿ, ಸಹಾಯ ಮಾಡಲು ಸಂತೋಷವಾಯಿತು, ಸಂಪರ್ಕಿಸಲು ಹಿಂಜರಿಯಬೇಡಿ are flagged as scripted.
- **Use when:** End with one offer line (ಬೇರೆ ಏನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ / ಬೇಕಾ?) plus one thanks (thanks / ಧನ್ಯವಾದಗಳು) and optionally ಒಳ್ಳೆ ದಿನವಾಗಲಿ. Do not stack thank-you, offer, apology and wish. Say help ಮಾಡಿದ್ದು ಖುಷಿ / help ಮಾಡ್ತೀನಿ for 'happy to help'. To close the call: ಈಗ call ಮುಗಿಸೋಣ / call ಮುಗಿಸ್ಲಾ?
- **Example:** «ಕರೆ ಮಾಡಿದ್ದಕ್ಕಾಗಿ ಧನ್ಯವಾದಗಳು; ಶುಭ ದಿನ» → «ಝೆನ್ ಬ್ಯಾಂಕ್‌ಗೆ call ಮಾಡಿದ್ದಕ್ಕೆ thanks, ಒಳ್ಳೆ ದಿನವಾಗಲಿ»
  - evidence COL-3f7c33d824 (banking): «ಇನ್ನೇನಾದರೂ ಸಹಾಯ ಬೇಕಿದ್ದರೆ ದಯವಿಟ್ಟು ತಿಳಿಸಿ; ಶುಭ ದಿನ» → «ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ; thanks»
  - evidence COL-900a93260c (banking): «ಈ ಪೇಮೆಂಟ್ ಬಗ್ಗೆ ಹುಡುಕುವುದನ್ನು ನಿಲ್ಲಿಸುತ್ತೇನೆ; ಬೇರೆ ಯಾವುದಾದರೂ ವಿಷಯದಲ್ಲಿ ಸಹಾಯ ಬೇಕಿದ್ದರೆ; ನಂತ» → «ಸರಿ, payment check ಮಾಡೋದನ್ನ ಇಲ್ಲಿಗೆ ನಿಲ್ಲಿಸ್ತೀನಿ; ಬೇರೆ help ಬೇಕಿದ್ರೆ ಅಥವಾ ಮತ್ತೆ status ತಿಳ»
  - evidence COL-049a553316 (banking): «ಸ್ವತಃ ಮಾಡಿಕೊಳ್ಳಬಹುದು; ಬೇರೆ ಯಾವುದಾದರೂ ಸಹಾಯ ಬೇಕಿದ್ದರೆ; ಸಂಪರ್ಕ ಹೊಂದಿದ್ದಕ್ಕಾಗಿ; ಶುಭ ದಿನ» → «ನೀವೇ ಮಾಡಬಹುದು; ಬೇರೆ ಏನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಕೇಳಿ; ಝೆನ್ ಬ್ಯಾಂಕ್‌ಗೆ call ಮಾಡಿದ್ದಕ್ಕೆ thanks, ಒ»
- **Counterexample / limit:** Formal ಧನ್ಯವಾದಗಳು is kept in the SAID column in COL-6ccd4b73bc and COL-224b5c5f49 (with ಒಳ್ಳೆಯ ದಿನವಾಗಲಿ), and COL-224b5c5f49 is labelled 'other'. Only 21 rows are tagged closing_formula, so the bank-closing rule is strongest for banking and e_commerce.

### KN-S6 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 45, model confidence high)
- **Principle:** Clarification/repair ('I did not understand') is short: 'ಅರ್ಥ ಆಗಲಿಲ್ಲ' / 'ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ' preceded by a bare sorry, followed by a concrete re-ask. Long formal repair frames (ನನಗೆ ಸರಿಯಾಗಿ ಅರ್ಥವಾಗಲಿಲ್ಲ, ಪುನರಾವರ್ತಿಸುವಿರಾ, ಸ್ಪಷ್ಟಪಡಿಸಬಹುದೇ) are rejected, and restating the customer's request in a long sentence is flagged.
- **Use when:** Use 'sorry, ಅರ್ಥ ಆಗಲಿಲ್ಲ' then a pointed question ('ಯಾವ transaction ಬಗ್ಗೆ ಕೇಳ್ತಿದ್ದೀರಾ? debitನಾ creditನಾ?') or 'ಇನ್ನೊಮ್ಮೆ ಹೇಳ್ತೀರಾ?'. For acknowledging, use ... ಅಂತ ಅರ್ಥ ಆಯ್ತು instead of ... ಎಂದು ತಿಳಿಯಿತು/ಅರ್ಥವಾಯಿತು, and clear ಆಗಿ ಹೇಳ್ತೀರಾ for 'say it clearly'.
- **Example:** «ನೀವು ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಸರಿಯಾಗಿ ಅರ್ಥವಾಗಲಿಲ್ಲ» → «sorry, ನೀವು ಹೇಳಿದ್ದು ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ. ಇನ್ನೊಮ್ಮೆ ಹೇಳ್ತೀರಾ?»
  - evidence COL-3a837612ff (banking): «ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಅರ್ಥವಾಗುತ್ತಿಲ್ಲ» → «ನೀವು ಏನು ಹೇಳ್ತಿದ್ದೀರಾ ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ»
  - evidence COL-b952818f6a (e_commerce): «ನೀವು ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಸರಿಯಾಗಿ» → «ನೀವು ಏನು ಹೇಳ್ತಿದ್ದೀರಾ ಅಂತ ಸರಿಯಾಗಿ ಅರ್ಥ ಆಗಲಿಲ್ಲ»
  - evidence COL-2a6668bf1b (e_commerce): «ನೀವು ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಸರಿಯಾಗಿ ಅರ್ಥವಾಗಲಿಲ್ಲ» → «ನೀವು ಹೇಳಿದ್ದು ಸರಿಯಾಗಿ ಅರ್ಥ ಆಗಲಿಲ್ಲ»
- **Counterexample / limit:** COL-f56c6efa25 judges the formal repeat-request 'polite but only slightly scripted, not strongly unnatural', and COL-8e2eafaebe and COL-5ea22eebdf are tagged 'other' rather than too_formal, so the grammar is acceptable, only the register is off. ಅರ್ಥವಾಗಲಿಲ್ಲ->ಅರ್ಥ ಆಗಲಿಲ್ಲ x14, -ವಾಯಿತು->ಆಯ್ತು x16.

### KN-S7 · Register & politeness · Weakly empirical (support 200, model confidence high)
- **Principle:** Politeness is carried by verb forms (-ತೀರಾ, -ಿ imperatives, -ಲಾ 'shall I?') and tone, not by stacked formal markers. The corpus labels ದಯವಿಟ್ಟು (158 dropped), ನಾನು/ನನಗೆ/ನಿಮ್ಮ/ನೀವು (193/164/213/86 dropped), ಎಂದು (249 dropped, becomes ಅಂತ) as over-explicit. Drop redundant pronouns and ಎಂದು clauses.
- **Use when:** Prefer subject-less sentences (ಹೇಳ್ತೀನಿ, ನೋಡ್ತೀನಿ), use ಅಂತ for quotative, and ask permission with -ಲಾ (book ಮಾಡ್ಲಾ?, submit ಮಾಡ್ಲಾ?, details ಹೇಳ್ಲಾ?) rather than ಸಹಾಯ ಮಾಡಬಹುದೇ. Say sorry / ಕ್ಷಮಿಸಿ instead of ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ಕ್ಷಮೆಯಿರಲಿ is also rejected, ತಡ ಆಗಿದ್ದಕ್ಕೆ sorry is used.
- **Example:** «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನಿಮಗೆ ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು» → «sorry; ಹೇಗೆ help ಮಾಡಲಿ?»
  - evidence COL-4e66fe1281 (banking): «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP ಬಂದಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸುವಿರಾ» → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check ಮಾಡಿ»
  - evidence COL-74b5868b98 (healthcare): «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನಿಮ್ಮ ಕೊನೆಯ ಮಾತನ್ನು ನನಗೆ ಅರ್ಥಮಾಡಿಕೊಳ್ಳಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ; ದಯವಿಟ್ಟು ಪ» → «sorry, ನೀವು ಹೇಳಿದ್ದು ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ; ನಿಮ್ಮ mobile number ಮತ್ತೊಮ್ಮೆ ಹೇಳ್ತೀರಾ?»
  - evidence COL-0925d62955 (telecom_internet): «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; OTP ಬಂದಿದೆಯೇ ಎಂದು ಪರಿಶೀಲಿಸುವಿರಾ» → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಬಂದಿದೆಯಾ check ಮಾಡ್ತೀರಾ?»
- **Counterexample / limit:** Politeness is not removed: -ತೀರಾ and ಹೇಳಿ/ಕೇಳಿ imperatives remain, and COL-7609d69a76 keeps ಕರೆ ಮಾಡಿ as polite imperative. Honorific plural -ಇರಿ/-ೀರಾ forms with ನೀವು are kept in all SAID examples; no casual ನೀನು/-ಉ forms appear in evidence.

### KN-S8 · Domain & everyday vocabulary · Weakly empirical (support 150, model confidence high)
- **Principle:** Service-domain nouns are kept as English or transliterated English even when a Kannada equivalent exists: registered mobile number (not ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ), ID proof (not ಗುರುತಿನ ಚೀಟಿ), documents/details/status/amount/transaction/payment/booking/appointment/reschedule/cancel/refund/dispute/application/order/delivery. Latin script share of the colloquial side is 0.921.
- **Use when:** Write these terms in Latin script and attach Kannada case endings directly (transferಗೆ limit, appನಲ್ಲಿ, systemನಲ್ಲಿ, orderನಲ್ಲಿ, budgetಗೆ). Replace bookish ಮರು ನಿಗದಿ, ಕಾಯ್ದಿರಿಸು, ದಾಖಲಿಸು, ಸಲ್ಲಿಕೆ, ವಹಿವಾಟು, ಸೌಲಭ್ಯ, ಪ್ರಕ್ರಿಯೆ, ನೋಂದಣಿ with reschedule, book, raise/register, submit, transaction, option, process, registration. Short everyday Kannada words (ಹಣ, ಬೇರೆ, ಮೊದಲು, ಈಗ, ಒಂದೆರಡು ದಿನ) stay Kannada.
- **Example:** «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ಕಾಯ್ದಿರಿಸಲು ಸಹಾಯ ಮಾಡಬಹುದೇ?» → «appointment book ಮಾಡ್ಲಾ?»
  - evidence COL-73cdf09ef0 (healthcare): «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ರದ್ದುಗೊಳಿಸುವ ಶುಲ್ಕಗಳು; ಮಾಹಿತಿ ನೀಡುತ್ತೇನೆ; ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ತಿಳಿಸ» → «appointment cancellation charges; information ಕೊಡ್ತೀನಿ; registered mobile number ಹೇಳ್ತೀರಾ?»
  - evidence COL-0a359cc57d (healthcare): «ರದ್ದುಗೊಳಿಸಿ; ಮರು ನಿಗದಿಪಡಿಸಲು; ಕೆಲವು ವಿವರಗಳು ಬೇಕಾಗುತ್ತವೆ; ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆಯನ್ನು ನನಗೆ » → «cancel ಮಾಡಿ; reschedule ಮಾಡೋಕೆ; ಸ್ವಲ್ಪ details ಬೇಕು; registered mobile number ಕೊಡ್ತೀರಾ?»
  - evidence COL-746fc39e83 (home_services): «ನೀವು ಕೇಳುತ್ತಿರುವ ಬಗ್ಗೆ; ಪ್ರಕ್ರಿಯೆಯಲ್ಲಿ ಇದೆ ಎಂದು ಪತ್ತೆಹಚ್ಚಲು; ಅಪ್ಲಿಕೇಶನ್ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲ» → «ನಿಮ್ಮ ಗ್ಯಾಸ್ application ಬಗ್ಗೆ ಅರ್ಥ ಆಯ್ತು; ಯಾಕೆ ಇನ್ನೂ process ಆಗಿಲ್ಲ ಅಂತ check ಮಾಡ್ತೀನಿ; a»
- **Counterexample / limit:** English is not always preferred: ಹಣ is used for 'money' (COL-6522dd5820), ದಾಖಲೆಗಳು is retained next to documents (COL-6a445db89f), ತನಿಖೆ is kept alongside investigation (COL-60ddc9bddd, COL-db8c11c8f8), ಈಗ replaces ಪ್ರಸ್ತುತ rather than 'currently' (COL-0243a31b0d), and ಖಂಡಿತ/ಹೌದು/ಸರಿ replace sure/definitely in several rows. Some domains (insurance COL-ad06e5572e, loans COL-61548a59b3) were also tagged bookish, meaning heavy translated banking terms are worse than the English term.

### KN-S9 · Pragmatics · Weakly empirical (support 40, model confidence medium)
- **Principle:** Confirmations and affirmatives use short native forms: ಖಂಡಿತವಾಗಿಯೂ becomes ಖಂಡಿತ (x10) or ಹೌದು (x3); ಸರಿ opens turns; ಮೊದಲು replaces ಮೊದಲನೆಯದಾಗಿ and ಒಂದು/ಇನ್ನೊಂದು replace numbered ordinals in explanations. Where English ordinals are used they are 'first / second / third'.
- **Use when:** Open with ಸರಿ / ಖಂಡಿತ / ಹೌದು, then the action. For confirming a name use a tag question (ನಿಮ್ಮ ಹೆಸರು ಸುಜಾತಾ ಅಲ್ವಾ?) or ... ಅಂತ ಅರ್ಥ ಆಯ್ತು instead of ಖಚಿತಪಡಿಸಬಹುದೇ / ದೃಢೀಕರಿಸಬಹುದಾ / ಗುರುತಿಸಿದ್ದೇನೆ. For read-back of numbers use ... ಅಂತ note ಮಾಡಿಕೊಂಡಿದ್ದೀನಿ.
- **Example:** «ಖಂಡಿತವಾಗಿಯೂ; ನಾನು ಗುರುತಿಸಿದ್ದೇನೆ» → «ಖಂಡಿತ; customer ID HP455821 ಅಂತ note ಮಾಡಿಕೊಂಡಿದ್ದೀನಿ»
  - evidence COL-6a445db89f (banking): «ಖಂಡಿತವಾಗಿಯೂ; ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ ವೆರಿಫಿಕೇಶನ್‌ಗಾಗಿ; ಯಾವ ದಾಖಲೆಗಳನ್ನು ಒಪ್ಪಿಕೊಳ್ಳಲಾಗುತ್ತದೆ» → «ಖಂಡಿತ, ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ KYCಗೆ ಯಾವ documents ಬೇಕು; ಯಾವ ದಾಖಲೆಗಳನ್ನು ಕೊಡಬಹುದು»
  - evidence COL-1591dd18ca (banking): «ಖಂಡಿತವಾಗಿಯೂ; ಒಂದು ಹಿಂದಿನ ವಹಿವಾಟು; ರದ್ದುಗೊಂಡಿದೆ; ನಿಖರವಾಗಿ ತಿಳಿಯಲು» → «ಖಂಡಿತ; ಹಿಂದಿನ transaction; cancel ಆಗಿದೆ; ಸರಿಯಾಗಿ ತಿಳ್ಕೊಳ್ಳೋಕೆ»
  - evidence COL-a1d4fcbc1b (banking): «ಖಂಡಿತವಾಗಿಯೂ; ವಿವರಿಸಬಲ್ಲೆ; ಖಚಿತ ಮಾಹಿತಿ; ಸೂಚಿಸುತ್ತದೆ; ದೃಢೀಕರಣ; ಭವಿಷ್ಯದ ಬಳಕೆಗಾಗಿ» → «ಖಂಡಿತ; ವಿವರಿಸ್ತೀನಿ; confirmation; ತಲುಪಿದೆ ಅಂತ ಖಚಿತಪಡಿಸುವ ಮಾಹಿತಿ; receipt; ಮುಂದೆ ಬೇಕಾದಾಗ ನೋ»
- **Counterexample / limit:** COL-1d6eeb9d0f, COL-4b739314f6 and COL-76b799d0a3 replace ordinals with English first/second/third, while COL-6522dd5820 and COL-0995b3e6eb use native ಮೊದಲು, so both are acceptable; do not enumerate at all when one point is enough. COL-ab71ed89be (tagged other) shows a stiff but polite time statement kept near-formal.

### KN-S10 · Spoken sentence construction · Empirical (support 60, model confidence medium)
- **Principle:** Spoken agent turns are shorter and flatter than the formal draft: one idea per clause, no restating the customer's request, no document-style ('ಈ ಕೆಳಗಿನ ... ', 'ಪ್ರಮುಖ ಅನುಕೂಲಗಳು ಇಲ್ಲಿವೆ') framing, and no passive system messages (ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ, ಕಂಡುಬರುತ್ತಿಲ್ಲ). Annotators repeatedly call long constructions 'brochure-like', 'document-like', 'translated'.
- **Use when:** Use active, present-state phrases: booking ಆಗಿದೆ, ಈ numberನಲ್ಲಿ active booking ಕಾಣಿಸ್ತಿಲ್ಲ, records ನಲ್ಲಿ ಸಿಗ್ತಿಲ್ಲ, ಕಾಣ್ತಿದೆ. Do not echo the customer first; go directly to the check, the answer or the question. Explain dependencies as '... ಮೇಲೆ depend ಆಗುತ್ತೆ'. Offer details with ಹೇಳ್ಲಾ?
- **Example:** «ನಿಮ್ಮ ಬುಕಿಂಗ್ ಅನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ» → «ನಿಮ್ಮ booking ಆಗಿದೆ.»
  - evidence COL-8f91821d3b (real_estate): «ನಿಮ್ಮ ಬುಕಿಂಗ್ ಅನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ» → «ನಿಮ್ಮ booking ಆಗಿದೆ.»
  - evidence COL-edfda66abc (travel_hospitality): «ಯಾವುದೇ ಸಕ್ರಿಯ ಬುಕಿಂಗ್ ವಿವರಗಳು ಕಂಡುಬರುತ್ತಿಲ್ಲ» → «ಈ numberನಲ್ಲಿ active booking ಕಾಣಿಸ್ತಿಲ್ಲ»
  - evidence COL-66a0680722 (telecom_internet): «ಈ ದೂರವಾಣಿ ಸಂಖ್ಯೆ; ನಮ್ಮ ದಾಖಲೆಗಳಲ್ಲಿ ಕಂಡುಬರುತ್ತಿಲ್ಲ» → «ಈ number ನಮ್ಮ recordsನಲ್ಲಿ ಸಿಗ್ತಿಲ್ಲ.»
- **Counterexample / limit:** The long explanations in COL-3537062efc and COL-c6fdd91904 are shortened, not removed: policy-heavy answers (RTGS limits COL-a64ec3fcc3, insurance COL-e7e73a71bc) still list several facts in the SAID text. 'Shorter' means simpler wording, not omitting content.

### KN-S11 · Pragmatics · Empirical (support 328, model confidence medium)
- **Principle:** Empathy/apology is brief and uses the customer's felt state, not formal sympathy phrases: ತೊಂದರೆ ಆಗಿದ್ರೆ ಕ್ಷಮಿಸಿ, ತಡ ಆಗಿದ್ದಕ್ಕೆ sorry, ಕಾಯೋದು ಕಷ್ಟ ಆಗ್ತಿದೆ ಅಂತ ಅರ್ಥ ಆಗುತ್ತೆ, ಬೇಜಾರಾಗಿದ್ರೆ sorry. Formal ನಿಮ್ಮ ಅಸಮಾಧಾನ, ಆತಂಕ, ನಿರಾಶಾದಾಯಕ and ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ are flagged.
- **Use when:** Pair a short sorry with the cause or action: 'sorry, delay ಆಗ್ತಿರೋದಕ್ಕೆ; check ಮಾಡಿ ಹೇಳ್ತೀನಿ'. Then move immediately to the next step instead of repeating empathy. Name the customer's feeling in everyday words (ಕೋಪ ಬಂದಿದೆ, ಬೇಜಾರು, ಕಷ್ಟ).
- **Example:** «ವಿಳಂಬವಾಗುತ್ತಿರುವುದಕ್ಕೆ ಕ್ಷಮೆಯಿರಲಿ» → «delay ಆಗ್ತಿರೋದಕ್ಕೆ sorry»
  - evidence COL-1b37aebdee (banking): «ನಿಮ್ಮ ಅಸಮಾಧಾನ; ಪ್ರಾಮಾಣಿಕವಾಗಿ ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ಅಧಿಕೃತ ದೂರು; ದಾಖಲಿಸಬೇಕೆಂದು ನೀವು ಬಯಸುತ್ತೀರಾ» → «ನಿಮಗೆ ಕೋಪ ಬಂದಿದೆ ಅಂತ ಅರ್ಥ ಆಗುತ್ತೆ; ತಡ ಆಗಿದ್ದಕ್ಕೆ sorry; complaint; ದಾಖಲಿಸಬೇಕಾ?»
  - evidence COL-6d518f109d (e_commerce): «ನಿಮ್ಮ ಆತಂಕ ನನಗೆ ಅರ್ಥವಾಗುತ್ತಿದೆ; ಬಾಕಿ ಇರುವ ಐಟಂ; ತಲುಪುವ ನಿರೀಕ್ಷೆಯಿದೆ; ಅಷ್ಟರವರೆಗೆ» → «ನಿಮಗೆ ಕಾಯೋದು ಕಷ್ಟ ಆಗ್ತಿದೆ ಅಂತ ಅರ್ಥ ಆಗುತ್ತೆ; ಇನ್ನೊಂದು ಐಟಂ; ಆ ದಿನದೊಳಗೆ ಬರುತ್ತೆ ಅಂತ ತೋರಿಸ್ತಿದ»
  - evidence COL-b1a35d0fbf (healthcare): «ವಿಳಂಬವಾಗುತ್ತಿರುವುದಕ್ಕೆ ಕ್ಷಮೆಯಿರಲಿ; ಮಾಹಿತಿ ನೀಡಲು ನಾನು ಖಂಡಿತವಾಗಿಯೂ ಪ್ರಯತ್ನಿಸುತ್ತೇನೆ; ನೋಂದಾಯಿ» → «delay ಆಗ್ತಿರೋದಕ್ಕೆ sorry; ಈ ಬಗ್ಗೆ check ಮಾಡಿ ಹೇಳ್ತೀನಿ; registered mobile number; ಕೊಡ್ತೀರಾ?»
- **Counterexample / limit:** politeness_overuse is only 7 rows and apology_empathy is a function label (328 rows) rather than a failure reason, so the evidence supports shortening the apology, not dropping it. Apology wording for severe incidents cannot be inferred.

### KN-S12 · Context-dependent usage · Weakly empirical (support 3027, model confidence medium)
- **Principle:** The same colloquial rules apply across all nine domains, but the English core vocabulary shifts: banking (OTP, KYC, transfer limit, dispute raise, reference ID, debit/credit), telecom (network issue, APN settings, plan, data, roaming pack), healthcare (appointment, test, registration, patient ID, fasting, scan), travel (booking reference, check-in, baggage, dates, options), e_commerce (order ID, delivery, budget, suit ಆಗೋ), home_services/real_estate (application status, connection type, kW load, unit).
- **Use when:** Keep each domain's industry nouns in English and wrap them in Kannada grammar (ಕಾಣಿಸ್ತಿಲ್ಲ, ಸಿಗ್ತಿಲ್ಲ, ಆಗುತ್ತೆ). Domains with most rows: telecom_internet 668, travel_hospitality 627, real_estate 396, healthcare 317. Banking and healthcare carry the strongest too_formal signals (e.g. ದೃಢೀಕರಿಸು/ಪರಿಶೀಲಿಸು), travel shows brochure-style ವಸತಿ/ಆಸಕ್ತಿ ಹೊಂದಿದ್ದೀರಾ.
- **Example:** «ಸ್ವೀಕರಿಸುವವರ ಖಾತೆಗೆ ಸೇರಲು ಸಮಯ ತೆಗೆದುಕೊಳ್ಳಬಹುದು» → «receiver account ಗೆ credit ಆಗೋಕೆ ಸ್ವಲ್ಪ time ಆಗಬಹುದು»
  - evidence COL-4cb27f4dfb (banking): «ನಿಮ್ಮ ಗುರುತನ್ನು ದೃಢೀಕರಿಸಬೇಕಾಗುತ್ತದೆ; ನನ್ನ ವ್ಯವಸ್ಥೆಯಲ್ಲಿ ನಾನು ವಿನಂತಿಯನ್ನು ಕಳುಹಿಸಿದ್ದೇನೆ; ಒಟ» → «identity verify ಮಾಡಬೇಕು; OTP request ಕಳಿಸಿದ್ದೀನಿ; OTP ಹೇಳಿ»
  - evidence COL-e21f0a380d (telecom_internet): «ಸಂಪರ್ಕದ, ಲಭ್ಯವಿದೆಯೇ, ಪರಿಶೀಲಿಸಲು, ನಿಖರವಾದ, ತಿಳಿಸುವಿರಾ» → «connection, available ಇದೆ , check ಮದ್ತಿನಿ , correct address, ಹೇಳ್ತೀರಾ»
  - evidence COL-cb4cef9f4a (telecom_internet): «ಎಲ್ಲಾ ಕರೆಗಳಿಗೂ ಸಮಸ್ಯೆ ಆಗುತ್ತಿದೆ ಎಂದಾದರೆ; ಪರಿಶೀಲಿಸೋಣ; ಪರಿಶೀಲಿಸುತ್ತೀರಾ; ನೆಟ್‌ವರ್ಕ್ ಸಂಪರ್ಕ» → «ಎಲ್ಲಾ callsಗೂ problem ಇದ್ರೆ, phone settings ಒಮ್ಮೆ check ಮಾಡೋಣ. Airplane mode on ಇದೆಯಾ ನೋಡಿ»
- **Counterexample / limit:** In health/safety advice, wording must stay careful: COL-5422dac9de notes the fasting advice is 'stated too generally', so code-mixing does not license changing the medical content. Telecom troubleshooting (COL-cb4cef9f4a) keeps ಇದ್ದರೆ-style conditionals in simple form.

**This corpus cannot teach (kn-IN):** Customer speech: the corpus only contains agent speech corrections, so nothing here describes how customers speak or how agents should mirror customer register beyond what annotators mention in their WHY notes. · Dialectal variation (Bengaluru vs coastal vs North Karnataka vs Mysore): spoken forms shown are generic colloquial; only a few place names appear. · Automotive-domain terminology: the corpus covers 9 non-automotive service domains, so car/vehicle service vocabulary (service booking, warranty, parts, RC beyond the insurance example) cannot be verified. · Prosody, speech rate, fillers, back-channels and TTS pronunciation of mixed-script text; this is text only. · Which formal forms are actually acceptable: reasons are 84 percent too_formal (2536 of 3027), so the corpus rarely shows when a formal form should be kept. Counterexamples are sparse. · Gender/honorific agreement for the agent persona beyond a few female agent names (Chaitra, Swathi); no explicit rule is visible. · Number, date, currency and time reading conventions in Kannada speech: digits appear as written, with no read-aloud evidence.

**Exactly what the author receives (rendered block):**
```
- Service actions are expressed as an English noun/verb stem plus the Kannada light verb ಮಾಡ (check ಮಾಡ್ತೀನಿ, confirm ಮಾಡ್ತೀರಾ, wait ಮಾಡಿ, verify ಮಾಡಬೇಕು, book ಮಾಡ್ಲಾ, raise ಮಾಡಬೇಕು, call ಮಾಡಿ, start ಮಾಡ್ಲಾ) instead of a pure-Kannada formal verb (ಪರಿಶೀಲಿಸು, ದೃಢೀ e.g. «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP » → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check»
- Spoken Kannada contracts the formal written verb endings: -ುತ್ತಿದ್ದೇನೆ/-ುತ್ತೇನೆ becomes -್ತಿದ್ದೀನಿ/-್ತೀನಿ, -ುತ್ತಿದ್ದೀರಿ becomes -್ತಿದ್ದೀರಾ, -ಲು becomes -ೋಕೆ, -ದರೆ becomes -ರೆ (ಬೇಕಿದ್ರೆ), -ಾಗಿ-based 'for' becomes -ಕ್ಕೆ (ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ), -ಬಹುದೇ/-ವಿರಾ becomes -್ e.g. «ಅಧಿಕೃತವಾಗಿ ತನಿಖೆ ಮಾಡಲು; ಡಿಸ್‌ಪ್ಯೂಟ್ ಸರ್ವಿಸ್ ರಿಕ್ವೆಸ್ಟ್; ದಾಖಲ» → «investigate ಮಾಡೋಕೆ; dispute request; raise ಮಾಡಬೇಕು; ತಪ್ಪಿದ್ರ»
- Requests for information are phrased as a plain verb + -ತೀರಾ (ಹೇಳ್ತೀರಾ?, ಕೊಡ್ತೀರಾ?, confirm ಮಾಡ್ತೀರಾ?) or a bare imperative (ಹೇಳಿ, ಕೊಡಿ), not -ಬಹುದೇ / -ವಿರಾ / -ಬಲ್ಲಿರಾ and not ದಯವಿಟ್ಟು. e.g. «ತಿಳಿಸುವಿರಾ» → «ಹೇಳ್ತೀರಾ»
- Holding/stalling ('please wait while I check') is done in two short clauses: '<thing> check ಮಾಡ್ತಿದ್ದೀನಿ, ಸ್ವಲ್ಪ/ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ'. e.g. «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ mobile number check ಮಾಡ್ತಿದ್ದೀನಿ, ಒಂದು ನಿಮ»
- Closings and sign-offs are short and code-mixed: 'ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ', 'call ಮಾಡಿದ್ದಕ್ಕೆ thanks', and wishes like ಒಳ್ಳೆ ದಿನವಾಗಲಿ or 'have a good day'. e.g. «ಇನ್ನೇನಾದರೂ ಸಹಾಯ ಬೇಕಿದ್ದರೆ ದಯವಿಟ್ಟು ತಿಳಿಸಿ; ಶುಭ ದಿನ» → «ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ; thanks»
- Clarification/repair ('I did not understand') is short: 'ಅರ್ಥ ಆಗಲಿಲ್ಲ' / 'ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ' preceded by a bare sorry, followed by a concrete re-ask. e.g. «ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಅರ್ಥವಾಗುತ್ತಿಲ್ಲ» → «ನೀವು ಏನು ಹೇಳ್ತಿದ್ದೀರಾ ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ»
- Politeness is carried by verb forms (-ತೀರಾ, -ಿ imperatives, -ಲಾ 'shall I?') and tone, not by stacked formal markers. e.g. «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP » → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check»
- Service-domain nouns are kept as English or transliterated English even when a Kannada equivalent exists: registered mobile number (not ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ), ID proof (not ಗುರುತಿನ ಚೀಟಿ), documents/details/status/amount/transaction/payment/booking/appointmen e.g. «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ರದ್ದುಗೊಳಿಸುವ ಶುಲ್ಕಗಳು; ಮಾಹಿತಿ ನೀಡುತ್ತೇನೆ; ನೋಂ» → «appointment cancellation charges; information ಕೊಡ್ತೀನಿ; regi»
- Confirmations and affirmatives use short native forms: ಖಂಡಿತವಾಗಿಯೂ becomes ಖಂಡಿತ or ಹೌದು; ಸರಿ opens turns; ಮೊದಲು replaces ಮೊದಲನೆಯದಾಗಿ and ಒಂದು/ಇನ್ನೊಂದು replace numbered ordinals in explanations. e.g. «ಖಂಡಿತವಾಗಿಯೂ; ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ ವೆರಿಫಿಕೇಶನ್‌ಗಾಗಿ; ಯಾವ ದಾಖಲ» → «ಖಂಡಿತ, ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ KYCಗೆ ಯಾವ documents ಬೇಕು; ಯಾವ ದಾ»
- Spoken agent turns are shorter and flatter than the formal draft: one idea per clause, no restating the customer's request, no document-style ('ಈ ಕೆಳಗಿನ ... ', 'ಪ್ರಮುಖ ಅನುಕೂಲಗಳು ಇಲ್ಲಿವೆ') framing, and no passive system messages (ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ, ಕಂಡುಬರುತ್ e.g. «ನಿಮ್ಮ ಬುಕಿಂಗ್ ಅನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ» → «ನಿಮ್ಮ booking ಆಗಿದೆ.»
```

## ml-IN — 18 skills

Category coverage: Colloquial grammar & morphology 1, Spoken sentence construction 0, Natural code-mixing 2, Register & politeness 2, Pragmatics 2, Confirmations/clarifications/acknowledgements 8, Domain & everyday vocabulary 1, Numbers, dates, amounts 0, Written vs spoken 1, Context-dependent usage 1

**Not extracted for this language:** Spoken sentence construction, Numbers, dates, amounts.

### ML-S1 · Natural code-mixing · Empirical (support 2594, model confidence high)
- **Principle:** For routine service actions, annotators replace formal Malayalam action verbs with an English verb stem plus ചെയ്യ് (check, verify, submit, note, book, confirm, register, update, solve, contact, complete, pay). This is the single largest pattern in the corpus (light_verb_total 2594; check+ചെയ്യ് 571, wait+ചെയ്യ് 253, verify 125, submit 119, note 118, book 80, confirm 74).
- **Use when:** Write the action as 'English verb + ചെയ്യാം / ചെയ്യട്ടെ / ചെയ്തു / ചെയ്യണം' (e.g. 'ഒന്ന് check ചെയ്യാം', 'note ചെയ്തു', 'verify ചെയ്യാൻ', 'submit ചെയ്യട്ടെ?'). Replace പരിശോധിക്കുന്നു, സ്ഥിരീകരിക്കുന്നു, സമർപ്പിക്കുക, രേഖപ്പെടുത്തിയിട്ടുണ്ട്, പ്രാമാണീകരിക്കുക, പരിഹരിക്കുക when the step is a plain service action. Pair with the softener 'ഒന്ന്' for checks and confirmations.
- **Example:** «ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്; സുരക്ഷിതമായി പരിശോധിക്കുന്നതിനായി ഒരു വെരിഫിക്കേഷൻ കോഡ് അയച്ചുതരാം» → «നമ്പർ note ചെയ്തിട്ടുണ്ട്; verify ചെയ്യാൻ ഫോണിലേക്ക് OTP അയക്കാം»
  - evidence COL-6732a39965 (banking): «ആണെന്ന് മനസ്സിലാക്കുന്നു; പരിശോധിച്ച് അറിയിക്കാം» → «നിങ്ങളുടെ DOB March 24, 2001 ആണല്ലേ? ഒന്ന് check ചെയ്യാം.»
  - evidence COL-8ed6837df7 (banking): «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്തീയതി വെച്ച്; ഒരു നിമിഷം കാത്തി» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check ചെയ്യാം; ഒന്ന് wait ചെയ്യൂ.»
  - evidence COL-42e083a6f0 (banking): «തർക്കം ഉന്നയിക്കുന്നതിനുള്ള അഭ്യർത്ഥന; സമർപ്പിക്കാൻ ഞാൻ തയ്യാറാണ്; ഞാൻ മനസ്സിലാക്കുന്നു» → «₹2,000 transaction-ന്റെ dispute request submit ചെയ്യാം. Account block ചെയ്യാനല്ല, amount r»
- **Counterexample / limit:** Not universal. Annotators sometimes keep Malayalam verbs: പരിശോധിക്കാം is retained in COL-fece498833 and COL-d1... style rows such as COL-e4f51bc64f ('charge നോക്കാം'), and COL-76927e1633 (conf Medium) says the formal 'ബുക്ക് ചെയ്യട്ടെ' was already natural enough. Common Malayalam verbs like പറയാം, അയക്കാം, നോക്കാം, വിളിക്കാം stay Malayalam throughout.

### ML-S2 · Confirmations/clarifications/acknowledgements · Empirical (support 253, model confidence high)
- **Principle:** Hold or wait requests: the formal 'ദയവായി ഒരു നിമിഷം/അല്പസമയം കാത്തിരിക്കുക' and the 'കാത്തിരിക്കുമല്ലോ' ending are consistently rewritten as short, softened spoken forms: 'ഒരു minute wait ചെയ്യൂ / wait ചെയ്യണേ / കാത്തിരിക്കൂ / കാത്തിരിക്കണേ'. Evidence counts: wait+ചെയ്യ് 253, 'കാത്തിരിക്കുമല്ലോ -> wait' 21, 'ദയവായി കാത്തിരിക്കുക -> wait' 15, 'നിമിഷം കാത്തിരിക്കുക -> minute wait' 12, -ുക -> -ൂ 79, -ുമല്ലോ -> -ൂ 28.
- **Use when:** Say what you are doing first (ഞാൻ check ചെയ്യുകയാണ്, ... നോക്കട്ടെ), then the wait with 'ഒരു minute' or 'കുറച്ച് നേരം' plus 'wait ചെയ്യൂ' or the softer '-ണേ'. Drop ദയവായി and drop the 'അല്പസമയം' / 'നിമിഷം' register. Do not stack a long status sentence before the request.
- **Example:** «പരിശോധിച്ചുകൊണ്ടിരിക്കുകയാണ്; കുറച്ചു സമയം കൂടി കാത്തിരിക്കുമല്ലോ» → «ഞാൻ check ചെയ്യുകയാണ്; കുറച്ചുനേരം കൂടി കാത്തിരിക്കൂ»
  - evidence COL-8ed6837df7 (banking): «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്തീയതി വെച്ച്; ഒരു നിമിഷം കാത്തി» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check ചെയ്യാം; ഒന്ന് wait ചെയ്യൂ.»
  - evidence COL-40ba2a4593 (banking): «OTP അയയ്ക്കാൻ സിസ്റ്റം ആവശ്യപ്പെടും; ലഭിക്കുന്നതിനായി കാത്തിരിക്കുക» → «നിങ്ങളുടെ registered number-ലേക്ക് OTP വരും; OTP വരുന്നത് വരെ wait ചെയ്യൂ»
  - evidence COL-3fcc5eb4b6 (banking): «ദയവായി അൽപ്പസമയം കാത്തിരിക്കുക» → «ഒരു മിനിറ്റ് കാത്തിരിക്കൂ»
- **Counterexample / limit:** English wait is not mandatory: COL-3fcc5eb4b6, COL-5cba3a53d1 and COL-c77204c915 keep Malayalam കാത്തിരിക്കൂ / കാത്തിരിക്കണേ in the spoken version. COL-b7ef1dc1e4 shows a different acceptable move when the customer asks for time: 'ശരി, സമയം എടുത്തോളൂ'.

### ML-S3 · Colloquial grammar & morphology · Empirical (support 309, model confidence high)
- **Principle:** Replace the formal polite/impersonal future and potential endings (-ുന്നതാണ്, -ാവുന്നതാണ്, -ുന്നതായിരിക്കും, -ുമല്ലോ, സാധിക്കും) with plain spoken endings: -ും, -ാം, -ൂ, -ണേ. Counts: -വുന്നതാണ് -> -ം 72, -ന്നതാണ് -> -ം 28, അയച്ചുതരുന്നതാണ് -> അയച്ചുതരും 4, plus സാധിക്കും dropped 205.
- **Use when:** Use 'അയച്ചുതരും', 'ശ്രമിക്കും', 'contact ചെയ്യും', 'ലഭിക്കും/കിട്ടും' for agent promises; 'ചെയ്യാം', 'ചോദിക്കാം', 'വിളിക്കാം', 'പറയാം' for offers and permissions. Turn 'എനിക്ക് X ചെയ്യാൻ സാധിക്കും' into 'X ചെയ്യാം'. Do not use -ന്നതാണ് / -ാവുന്നതാണ് for ordinary statements.
- **Example:** «എത്രയും പെട്ടെന്ന് പരിഹരിക്കാൻ ഞങ്ങൾ ശ്രമിക്കുന്നതാണ്» → «പെട്ടെന്ന് solve ചെയ്യാൻ ഞങ്ങൾ ശ്രമിക്കും»
  - evidence COL-52c5b48015 (banking): «പരാതിയുടെ നിലവിലെ അവസ്ഥ; 5-7 പ്രവൃത്തി ദിവസങ്ങൾ; എത്രയും പെട്ടെന്ന് പരിഹരിക്കാൻ ഞങ്ങൾ ശ്രമ» → «complaint-ന്റെ ഇപ്പോഴത്തെ status; 5–7 working days; പെട്ടെന്ന് solve ചെയ്യാൻ ഞങ്ങൾ ശ്രമിക്»
  - evidence COL-b4b45b9318 (e_commerce): «അടുത്ത ഘട്ടമായി; നിങ്ങളെ ബന്ധപ്പെടും; നൽകാൻ ശ്രദ്ധിക്കുമല്ലോ; ലഭിക്കുന്നതാണ്» → «next; contact ചെയ്യും; കൂടെ കൊടുക്കണം; ലഭിക്കും»
  - evidence COL-7cddcb83fc (healthcare): «അയച്ചുതരുന്നതാണ്; അത് ശരിയാക്കുന്നതിനായി; ഏത് വിഭാഗത്തിലുള്ള ഡോക്ടറെയാണ്» → «അയച്ചുതരും; അത് സെറ്റ് ചെയ്യാൻ; ഏത് സ്പെഷ്യലിസ്റ്റിനെയാണ്»
- **Counterexample / limit:** A softer '-ാവുന്നതാണ്' survives in suggestions: 'നോക്കാവുന്നതാണ്' is kept in the SAID of COL-847a122fbc and COL-5a8f1c8f9f. COL-b4b45b9318 keeps 'ലഭിക്കും' (a written verb) while changing the ending, so only the -ന്നതാണ് ending is reliably changed.

### ML-S4 · Register & politeness · Empirical (support 360, model confidence high)
- **Principle:** Imperatives with -ുക are softened to -ൂ or -ണേ in spoken instructions, and 'ദയവായി' is dropped, usually replaced by 'ഒന്ന്'. Counts: ദയവായി dropped 281, -ുക -> -ൂ 79.
- **Use when:** For single-step asks use '-ൂ' (പറയൂ, കാത്തിരിക്കൂ, update ചെയ്തിട്ട് പറയൂ, നോക്കൂ) or '-ണേ' for gentle reminders (വിളിക്കണേ, ശ്രദ്ധിക്കണേ, പറയണേ). Put 'ഒന്ന്' before the verb for a polite minimiser instead of ദയവായി.
- **Example:** «അത് ലഭിച്ചാലുടൻ ദയവായി ഇവിടെ പറയുമല്ലോ» → «OTP കിട്ടിയാൽ ഇവിടെ പറയണേ»
  - evidence COL-3fcc5eb4b6 (banking): «ദയവായി അൽപ്പസമയം കാത്തിരിക്കുക» → «ഒരു മിനിറ്റ് കാത്തിരിക്കൂ»
  - evidence COL-deeee9053a (banking): «ഞാൻ ഒരു തവണ കൂടി ശ്രമിക്കാം; ദയവായി കാത്തിരിക്കുക» → «ഒന്നുകൂടി try ചെയ്യാം, ഒന്ന് കാത്തിരിക്കൂ.»
  - evidence COL-15bbe641a3 (banking): «വെരിഫിക്കേഷനായി കാത്തിരിക്കുക» → «OTP കിട്ടി, verify ചെയ്യുന്നത് വരെ ഒന്ന് കാത്തിരിക്കൂ.»
- **Counterexample / limit:** Multi-step instruction lists keep the -ുക form: COL-3325358fc5 ('ലോഗിൻ ചെയ്യുക, ... submit ചെയ്യുക'), COL-f6f69e323d ('option select ചെയ്യുക'), COL-54bc200365 ('select ചെയ്യുക', 'submit ചെയ്യുക'). Also 'സർ' is retained as an address in COL-e44a0065d2, so deference is not removed entirely.

### ML-S5 · Register & politeness · Weakly empirical (support 551, model confidence medium)
- **Principle:** Address the customer with 'നിങ്ങൾ/നിങ്ങളുടെ/നിങ്ങൾക്ക്', not 'താങ്കൾ/താങ്കളുടെ/താങ്കൾക്ക്'; and drop most possessive 'നിങ്ങളുടെ' and subject 'ഞാൻ/എനിക്ക്' when context is clear. Counts: താങ്കൾ -> നിങ്ങൾ 9, താങ്കളുടെ 7, താങ്കൾക്ക് 4; dropped ഞാൻ 551, നിങ്ങളുടെ 316, നിങ്ങൾ 263, നിങ്ങൾക്ക് 250, എനിക്ക് 233.
- **Use when:** Use നിങ്ങൾ forms as the default honorific level. Omit 'ഞാൻ' before routine actions (ഞാൻ പരിശോധിക്കാം -> check ചെയ്യാം) and omit 'നിങ്ങളുടെ' before items obviously belonging to the customer (നിങ്ങളുടെ DOB -> DOB, but see limit). Do not narrate the agent's own state ('ഞാൻ തയ്യാറാണ്', 'ഞാൻ ആഗ്രഹിക്കുന്നു').
- **Example:** «താങ്കൾ ഏത് ഘട്ടത്തിലാണെന്നും പരിശോധിച്ചു പറയാം» → «നിങ്ങൾ ... ഇപ്പോൾ എന്ത് stage-ലാണെന്ന് check ചെയ്ത് പറയാം»
  - evidence COL-e457ea1b46 (e_commerce): «താങ്കൾ; അടുത്ത നടപടി; കൃത്യമായി പരിശോധിക്കാനായി; അറിയേണ്ടതുണ്ട്» → «നിങ്ങൾ; അടുത്തത് എന്താണെന്ന്; ഒന്ന് check ചെയ്യാൻ; അറിയണം»
  - evidence COL-f1dc67919b (e_commerce): «താങ്കൾ; പറയാൻ വന്നതെന്ന്; വ്യക്തമായില്ല» → «നിങ്ങൾ; എന്താണ് പറയാൻ ഉദ്ദേശിച്ചത്; മനസ്സിലായില്ല»
  - evidence COL-53e5ae4399 (home_services): «താങ്കളുടെ» → «നിങ്ങളുടെ»
- **Counterexample / limit:** Pronouns are not deleted universally: 'നിങ്ങളുടെ' stays in several SAID versions (COL-0b987405ca 'നിങ്ങളുടെ doubts clear ചെയ്യാൻ', COL-64... style 'നിങ്ങളുടെ account details ഒന്ന് പരിശോധിക്കട്ടെ' in COL-7d79d73fd4), and 'ഞാൻ' stays in 'ഞാൻ check ചെയ്യുകയാണ്' (COL-5cba3a53d1) and 'ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?' (COL-0e89daa514). Several 'ഞാൻ'/'നിങ്ങളുടെ' counts reflect whole-sentence rewrites, not pronoun-only edits.

### ML-S6 · Written vs spoken · Empirical (support 163, model confidence medium)
- **Principle:** Shorten bureaucratic purpose, passive and nominal constructions into spoken verbs. Common rewrites: -ുന്നതിനായി -> -ാൻ (48), ഇതിനായി/അതിനായി -> അതിന് (21), -േണ്ടതുണ്ട് -> -ണം (34), നിലവിൽ -> ഇപ്പോൾ (17), ഇതുകൂടാതെ -> വേറെ (5), എന്നിരുന്നാലും -> പക്ഷേ (4), അതായത് -> അപ്പോൾ (4), പരിശോധിച്ചതിൽ നിന്നും -> 'check ചെയ്തപ്പോൾ' (14), 'ആവശ്യമുണ്ട്' -> 'വേണം'.
- **Use when:** Use a bare infinitive for purpose ('verify ചെയ്യാൻ'), '-ണം' for obligations ('verify ചെയ്യണം'), 'ഇപ്പോൾ/ഇപ്പോഴത്തെ' for current, 'check ചെയ്തപ്പോൾ' to introduce a lookup result, 'പക്ഷേ' for contrast. Avoid stacking 'സംബന്ധിച്ച', 'ബന്ധപ്പെട്ട', 'ഉൾപ്പെടുത്തിക്കൊണ്ടുള്ള', 'നൽകാവുന്നതാണ്', 'പ്രക്രിയ' in one turn.
- **Example:** «ഞാൻ പരിശോധിച്ചതിൽ നിന്നും ... കൂടുതൽ അന്വേഷിക്കാൻ ... നൽകേണ്ടതുണ്ട്» → «ഞാൻ check ചെയ്തപ്പോൾ ... ഇത് കൂടുതൽ അന്വേഷിക്കാൻ ഒരു request raise ചെയ്യണം»
  - evidence COL-84412677a0 (banking): «ഉറപ്പില്ലാത്ത വാഗ്ദാനങ്ങൾ; എനിക്ക് ചെയ്യാൻ കഴിയുന്നത്; ഈ പ്രോസസ്സ് മുന്നോട്ട് കൊണ്ടുപോകുന്» → «ഉറപ്പില്ലാത്ത കാര്യങ്ങൾ promise ചെയ്യില്ല; എനിക്ക് ചെയ്യാൻ പറ്റുന്നത്; ഇത് മുന്നോട്ട് കൊണ്»
  - evidence COL-6db4acba9b (e_commerce): «തീർച്ചയായും ആശങ്കാജനകമാണ്; കൃത്യമായി പരിശോധിക്കുന്നതിനായി; നിങ്ങളുടെ വിവരങ്ങൾ വെരിഫൈ ചെയ്യ» → «അത് ആശങ്കയുണ്ടാക്കും; ഒന്ന് പരിശോധിക്കാൻ; നിങ്ങളുടെ വിവരങ്ങൾ ഒന്ന് verify ചെയ്യണം»
  - evidence COL-a42c4fbb3a (e_commerce): «നിങ്ങളുടെ അക്കൗണ്ട് വിവരങ്ങൾ ഒന്ന് വെരിഫൈ ചെയ്യേണ്ടതുണ്ട്; ഒരു സെക്യൂർ വെരിഫിക്കേഷൻ അയച്ചു» → «account details ഒന്ന് verify ചെയ്യണം; verification link അയക്കട്ടേ; ഇപ്പോൾ ചെയ്യാൻ പറ്റുമോ?»
- **Counterexample / limit:** Some formal-leaning Malayalam is kept in SAID: 'അതിനായി' is retained in COL-440565900b, COL-b38fbe8a0d, COL-03ed59d8b5; 'ഇതിനായി' in some rows maps only to 'അതിനായി' (count 4); 'മുന്നോട്ട് കൊണ്ടുപോകാൻ' is kept in COL-84412677a0. Counts for individual lexical swaps are small (4-17), so treat each as a tendency, not a rule.

### ML-S7 · Confirmations/clarifications/acknowledgements · Empirical (support 40, model confidence medium)
- **Principle:** Acknowledging and confirming a customer's input: short spoken acknowledgements replace ceremonial ones. 'ഞാൻ മനസ്സിലാക്കുന്നു' -> 'മനസ്സിലായി'; 'തീർച്ചയായും' -> 'ശരി' (6); 'ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്' -> 'note ചെയ്തിട്ടുണ്ട്'; 'ഞാൻ സ്ഥിരീകരിക്കുന്നു' -> 'ശരി, ... ആണ്, അല്ലേ?'. Opening an acknowledgement with 'ശരി' is common in SAID.
- **Use when:** Acknowledge in one or two words ('ശരി', 'മനസ്സിലായി', 'note ചെയ്തു'). Do not announce your own comprehension, recording, or ceremonial thanks (സ്ഥിരീകരിച്ചതിൽ സന്തോഷം, ഞാൻ ഇവിടെത്തന്നെയുണ്ട്). After the customer says 'wait a bit', respond with 'ശരി, സമയം എടുത്തോളൂ' or 'കുഴപ്പമില്ല, നോക്കിയിട്ട് പറഞ്ഞാൽ മതി'.
- **Example:** «തീർച്ചയായും, ഞാൻ കാത്തിരിക്കാം» → «ശരി, സമയം എടുത്തോളൂ.»
  - evidence COL-81afe1ab05 (e_commerce): «ചെറിയൊരു തടസ്സം ഉണ്ടായെന്നു തോന്നുന്നു; ഞാൻ മനസ്സിലാക്കുന്നു; ബാങ്ക് സർവറിലെ തകരാറുകൾ; കണക» → «ചെറിയ connection issue ഉണ്ടായെന്ന് തോന്നുന്നു; മനസ്സിലായി; bank server issue; app connecti»
  - evidence COL-55231f174e (e_commerce): «ഞാൻ മനസ്സിലാക്കുന്നു; ഇപ്പോൾ തന്നെ ഒരു റിക്വസ്റ്റ് നൽകാം; അടുത്ത രണ്ട് ദിവസത്തിനുള്ളിൽ; വര» → «മനസ്സിലായി; ഇപ്പോൾ തന്നെ request ഇടാം; അടുത്ത രണ്ട് ദിവസത്തിനുള്ളിൽ; വരാൻ chance ഉണ്ട്; ഇത»
  - evidence COL-ab564ad381 (e_commerce): «ആഗ്രഹിക്കുന്നത് എന്ന് ഞാൻ മനസ്സിലാക്കുന്നു; ശരിയായി പരിശോധിക്കുന്നതിനായി; കേടുപാടുകൾ വ്യക്» → «മനസ്സിലായി; check ചെയ്യാൻ; damage photos; വേണം; return request ചെയ്യാൻ; original packaging»
- **Counterexample / limit:** 'മനസ്സിലാക്കുന്നു' is kept in the SAID of COL-1272a6e66e ('അതിൽ ആശങ്കയുണ്ടെന്ന് മനസ്സിലാക്കുന്നു') and 'തീർച്ചയായും' is kept in COL-fece498833, so neither word is banned; the fault is repeating it as a ritual opener. Evidence for 'തീർച്ചയായും -> ശരി' has only 6 rows with Medium confidence, two of them truncated (COL-b7ef1dc1e4, COL-2556fedba8).

### ML-S8 · Confirmations/clarifications/acknowledgements · Empirical (support 150, model confidence medium)
- **Principle:** Confirming/verifying details: read the value back as a tag question ('... ആണല്ലേ?' / 'ശരിയാണോ?') and add 'ഒന്ന് confirm ചെയ്യാമോ?' only once. Annotators delete 'ഞാൻ ... രേഖപ്പെടുത്തുന്നു/സ്ഥിരീകരിക്കുന്നു', 'ഒന്നുകൂടി ഉറപ്പിക്കാമോ' and 'നിങ്ങൾ ആഗ്രഹിക്കുന്നത്' wrappers. Counts: confirm+ചെയ്യ് 74; check+ചെയ്യ് 571; submit 119.
- **Use when:** Repeat the actual value or request in the question: 'നിങ്ങളുടെ registered mobile number 8431097788 ആണല്ലേ? ഒന്ന് confirm ചെയ്യാമോ?', 'ഫോൺ നമ്പർ update ചെയ്യാനല്ലേ?', 'ഇത് submit ചെയ്യട്ടെ?'. Use '-ല്ലേ' for things the customer already said, and '-ട്ടേ?' when asking permission to do the next step.
- **Example:** «ആണെന്ന് ഞാൻ സ്ഥിരീകരിക്കുന്നു» → «ശരി, നിങ്ങളുടെ നമ്പർ 9000000001 ആണ്, അല്ലേ? ഇനി date of birth കൂടി പറയാമോ?»
  - evidence COL-6732a39965 (banking): «ആണെന്ന് മനസ്സിലാക്കുന്നു; പരിശോധിച്ച് അറിയിക്കാം» → «നിങ്ങളുടെ DOB March 24, 2001 ആണല്ലേ? ഒന്ന് check ചെയ്യാം.»
  - evidence COL-cb98ae4648 (banking): «ഇത് ശരിയാണോ എന്ന് ഒന്നുകൂടി ഉറപ്പിക്കാമോ?» → «ഇത് ശരിയാണല്ലേ, ഒന്ന് confirm ചെയ്യാമോ?»
  - evidence COL-44e57f3968 (banking): «ഇത് എനിക്ക് സിസ്റ്റത്തിൽ പരിശോധിക്കുന്നതിനായി ഒന്നുകൂടി ഉറപ്പിക്കാമോ» → «നിങ്ങളുടെ registered mobile number 8431097788 ആണല്ലേ? ഒന്ന് confirm ചെയ്യാമോ?»
- **Counterexample / limit:** Do not echo a guessed or garbled transcription: COL-9f0fb1e46a (scripted) shows that repeating a misheard phrase is itself awkward; the SAID is a plain 'ക്ഷമിക്കണം, ഒന്ന് കൂടി പറയാമോ?'. COL-db7169d1d9 also warns that hedging ('ശ്രമിക്കാം' / 'try to book') after the customer has agreed weakens a confirmation. COL-76927e1633 (Medium) shows 'appointment book ചെയ്യട്ടേ?' needed almost no change.

### ML-S9 · Confirmations/clarifications/acknowledgements · Empirical (support 124, model confidence medium)
- **Principle:** Asking for information and clarifying: use short direct questions ('എന്ത് സഹായമാണ് വേണ്ടത്?', 'ഏത് document ആണ് വേണ്ടത്?', 'ഒന്ന് കൂടി പറയാമോ?') instead of 'വ്യക്തമാക്കാമോ', 'താൽപ്പര്യമുണ്ടോ', 'സംസാരിക്കാൻ സൗകര്യമുണ്ടോ', 'നിങ്ങളുടെ ചോദ്യം വ്യക്തമല്ല'. Counts: -െന്ന് -> ് 42, -ുകൂടി -> ് 50, -മെന്നുണ്ടോ -> -ോ 32.
- **Use when:** Ask with 'വേണോ / പറ്റുമോ / ആണോ / പറയാമോ'. When you did not understand, say so and ask for a repeat ('ക്ഷമിക്കണം, ... മനസ്സിലായില്ല; ഒന്ന് കൂടി പറയാമോ?') and, if useful, offer two concrete options ('പുതിയ card ആണോ ചോദിക്കുന്നത്, അതോ ഉള്ള card activate ചെയ്യണോ?'). Name the item needed (OTP, registered mobile number, DOB) instead of 'വിവരങ്ങൾ'.
- **Example:** «നിങ്ങൾക്ക് എന്ത് സഹായമാണ് വേണ്ടതെന്ന് വ്യക്തമാക്കാമോ?» → «എന്ത് സഹായമാണ് വേണ്ടത്?»
  - evidence COL-6ca04d98dc (banking): «നിങ്ങൾക്ക് എന്ത് സഹായമാണ് വേണ്ടതെന്ന് വ്യക്തമാക്കാമോ?» → «എന്ത് സഹായമാണ് വേണ്ടത്?»
  - evidence COL-d1c01038bf (banking): «ഏത് തരം രേഖയാണ് നിങ്ങൾക്ക് വേണ്ടതെന്ന് പറയാമോ?» → «ഏത് document ആണ് വേണ്ടത്?»
  - evidence COL-7f6b640972 (banking): «വേരിഫിക്കേഷൻ വിജയകരമായി പൂർത്തിയാക്കാൻ കഴിഞ്ഞില്ല; ജനനത്തീയതി; ഒന്നുകൂടി വ്യക്തമാക്കാമോ» → «verify ചെയ്യാൻ പറ്റിയില്ല; DOB; ഒന്ന് കൂടി പറയാമോ?»
- **Counterexample / limit:** The suffix_changes '-ുകൂടി -> -്' is mostly an orthographic change (ഒന്നുകൂടി -> ഒന്ന് കൂടി, seen in COL-32ddf1ccbc, COL-5526d2b211, COL-643f660ebe), not a real morphological shift; the real change is dropping ദയവായി/വ്യക്തമാക്കാമോ. COL-d3c56905fb (reason: other) shows that a generic 'എന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ?' is wrong when the issue is that the customer was not understood.

### ML-S10 · Confirmations/clarifications/acknowledgements · Empirical (support 872, model confidence high)
- **Principle:** Closing a call: replace 'ശുഭദിനം നേരുന്നു / നല്ലൊരു ദിവസം ആശംസിക്കുന്നു' and 'വിളിക്കാവുന്നതാണ് / ബന്ധപ്പെടാവുന്നതാണ്' with a short thanks plus 'നല്ല ദിവസം!' or English 'have a nice day', and 'എപ്പോൾ വേണമെങ്കിലും വിളിക്കാം'. Counts: ശുഭദിനം dropped 173, ആശംസിക്കുന്നു 172, നേരുന്നു 156; 'ശുഭദിനം നേരുന്നു -> have a nice' 9; 'നല്ലൊരു ദിവസം ആശംസിക്കുന്നു -> have a nice' 10; വിളിക്കാവുന്നതാണ് 5; ബന്ധപ്പെടാവുന്നതാണ് 5+10.
- **Use when:** Sequence: (1) 'സഹായിക്കാൻ കഴിഞ്ഞതിൽ സന്തോഷം' if appropriate, (2) 'വേറെ help വേണമെങ്കിൽ എപ്പോൾ വേണമെങ്കിലും വിളിക്കാം', (3) 'ZenXxx-ലേക്ക് വിളിച്ചതിന് നന്ദി, നല്ല ദിവസം!' or 'have a nice day!'. Use 'വിളിച്ചതിന് നന്ദി', not 'ഉപയോഗിച്ചതിന്' or 'സമീപിച്ചതിന്'. Do not tell the customer to hang up; no ENDCALL tokens in speech.
- **Example:** «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമെങ്കിൽ ദയവായി അറിയിക്കുക; നല്ലൊരു ദിവസം ആശംസിക്കുന്നു» → «വേറെ എന്തെങ്കിലും സഹായം വേണമെങ്കിൽ പറയൂ. സെൻ ബാങ്കിലേക്ക് വിളിച്ചതിന് നന്ദി, നല്ല ദിവസം!»
  - evidence COL-b99e0f058d (e_commerce): «വിവരങ്ങൾ ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്; ബന്ധപ്പെടാവുന്നതാണ്; ശുഭദിനം നേരുന്നു» → «ശരി, നിങ്ങളുടെ request details note ചെയ്തിട്ടുണ്ട്. വേറെ സഹായം വേണമെങ്കിൽ ഞങ്ങളെ വിളിക്കാം»
  - evidence COL-d52931f8cb (banking): «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമെങ്കിൽ ദയവായി അറിയിക്കുക; നല്ലൊരു ദിവസം ആശംസിക്കുന്നു» → «വേറെ എന്തെങ്കിലും സഹായം വേണമെങ്കിൽ പറയൂ. സെൻ ബാങ്കിലേക്ക് വിളിച്ചതിന് നന്ദി, നല്ല ദിവസം!»
  - evidence COL-43733a9b9c (healthcare): «നിങ്ങൾക്ക് സഹായകരമായതിൽ സന്തോഷം; മറ്റെന്തെങ്കിലും ആവശ്യമുണ്ടെങ്കിൽ; വിളിക്കാവുന്നതാണ്; ശുഭ» → «സഹായിക്കാൻ കഴിഞ്ഞതിൽ സന്തോഷം; വേറെ എന്തെങ്കിലും ആവശ്യമുണ്ടെങ്കിൽ എപ്പോൾ വേണമെങ്കിലും വിളിക»
- **Counterexample / limit:** 'ആശംസിക്കുന്നു' is retained in the SAID of COL-848952f907, COL-6bd85df01c (both Medium, annotators call it 'conventional... not a strong anomaly'), COL-779b3ac3be and COL-d6c036cc6c, so a shortened 'നല്ല ദിവസം ആശംസിക്കുന്നു' is acceptable; the formal 'ഒരു/നല്ലൊരു ... ആശംസിക്കുന്നു' with 'താങ്കൾക്ക്' is what is flagged. COL-d89df9d28d (real_estate, closing_formula) flags 'ഫോൺ വെച്ചോളൂ' and the SAID 'cut ചെയ്തോളൂ' is odd in itself; only that row supports any call-ending instruction, so avoid commanding the customer to hang up.

### ML-S11 · Confirmations/clarifications/acknowledgements · Empirical (support 45, model confidence high)
- **Principle:** The 'anything else?' offer is almost always rendered as 'വേറെ എന്തെങ്കിലും help വേണോ?' ('മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ' -> help, 17; 'സഹായം ആവശ്യമുണ്ടോ' -> help, 23; 'ഇതുകൂടാതെ -> വേറെ', 5). It follows the main answer, not a failed clarification.
- **Use when:** Use 'വേറെ എന്തെങ്കിലും help വേണോ?' (or 'വേറെ എന്തെങ്കിലും വേണോ?') as the post-task check. Replace 'മറ്റെന്തെങ്കിലും' with 'വേറെ', 'സഹായം ആവശ്യമുണ്ടോ' with 'help വേണോ', and drop 'ഇതുകൂടാതെ'.
- **Example:** «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ?» → «വേറെ എന്തെങ്കിലും help വേണോ?»
  - evidence COL-f901809068 (banking): «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ» → «വേറെ എന്തെങ്കിലും help വേണോ?»
  - evidence COL-b270eb7ce5 (banking): «അപേക്ഷിക്കേണ്ടതില്ലെന്ന് ഞാൻ മനസ്സിലാക്കുന്നു; മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ» → «പുതിയ card-ന് apply ചെയ്യേണ്ടതില്ലല്ലേ; വേറെ എന്തെങ്കിലും help വേണോ?»
  - evidence COL-7866fee4e0 (healthcare): «ആവശ്യമായി വരും; അത് ലഭിച്ചുകഴിഞ്ഞാൽ നമുക്ക് അടുത്ത സ്റ്റെപ്പുകൾ പൂർത്തിയാക്കാം; മറ്റെന്തെങ» → «ID proof കൂടി വേണം; confirmation message കിട്ടിയാൽ next steps ചെയ്യാം; വേറെ എന്തെങ്കിലും h»
- **Counterexample / limit:** Do not use the generic offer to repair a comprehension failure (COL-d3c56905fb). Malayalam 'സഹായം' remains in some SAID rows (COL-d52931f8cb, COL-b00ae304df 'വേറെ സഹായം വേണമെങ്കിൽ'), so 'help' is common but not required.

### ML-S12 · Domain & everyday vocabulary · Empirical (support 2000, model confidence high)
- **Principle:** Domain and process nouns are left in English (or in Malayalam-script transliteration) rather than translated: OTP, DOB, registered mobile number, appointment, booking, refund, status, estimate, advance deposit, invoice, receipt, working days, reference number, service request, details, eligibility, address proof, nominee details. Corpus-wide, 71.6% of colloquial SAID entries contain Latin script. Counts: 'registered mobile' 10, 'working days' 10, 'details' and 'status' widely.
- **Use when:** Keep these nouns English (or as Malayalam-script loans) and attach Malayalam grammar: 'registered mobile number', 'working days', 'service request ഇടാം', 'reference number തരാം'. Money and numbers stay in digits with 'രൂപ' or '₹'. Avoid compound translations like 'പ്രവൃത്തി ദിവസങ്ങൾ', 'തർക്ക അപേക്ഷ', 'ലഭ്യമായ സ്ലോട്ടുകൾ', 'ഉപവാസം', 'രജിസ്റ്റർ ചെയ്ത ഫോൺ നമ്പർ'.
- **Example:** «പ്രവൃത്തി ദിവസങ്ങൾ; അഭ്യർത്ഥനയുടെ ഒരു റെഫറൻസ് നമ്പർ» → «2–3 working days; request reference number തരാം»
  - evidence COL-232983174c (banking): «രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പർ» → «നിങ്ങളുടെ registered mobile number ഒന്ന് പറയാമോ?»
  - evidence COL-ec96c1d9c5 (insurance): «നോമിനിയുടെ വിവരങ്ങൾ; രജിസ്റ്റർ ചെയ്ത ഫോൺ നമ്പർ» → «nominee details; registered mobile number»
  - evidence COL-3422ffcdce (loans_credit): «നിലവിലെ അവസ്ഥ പരിശോധിക്കുന്നതിനായി; വിവരങ്ങൾ ഒന്ന് സ്ഥിരീകരിക്കേണ്ടതുണ്ട്; രജിസ്റ്റർ ചെയ്ത» → «current status check ചെയ്യാൻ; details ഒന്ന് verify ചെയ്യണം; registered mobile number»
- **Counterexample / limit:** English is NOT preferred everywhere: COL-be6c22dfca keeps Malayalam 'ഒഴിവുള്ള സമയങ്ങൾ' for 'available slots'; COL-fece498833 keeps 'ഫീസ്', 'അക്കൗണ്ട്'; COL-0e... common words like 'പ്രശ്നം', 'പണം', 'നമ്പർ', 'അമ്മയുടെ പേര്', 'സ്വന്തം കടയ്ക്ക്' (COL-590d05f785) stay Malayalam, and COL-863d74cdb5 keeps 'ഏത് ദിവസമാണ്, ഏകദേശം എത്ര മണിക്കാണ്'. COL-232983174c (Medium) notes that the fully translated term was only 'slightly formal'.

### ML-S13 · Natural code-mixing · Weakly empirical (support 1500, model confidence medium)
- **Principle:** Script and suffix handling in code-mixed text: English words appear in Latin script with a Malayalam case suffix attached (usually after a hyphen), e.g. 'system-ൽ error വന്നതാണ്', 'Zen Bank-ലേക്ക് വിളിച്ചതിന് നന്ദി', 'deposit-നെക്കുറിച്ച്', 'branch-ലേക്ക്'. Malayalam-script transliterations of English words also occur in the same corpus.
- **Use when:** Write the English stem, then the Malayalam suffix: -ൽ (locative), -ലേക്ക് (direction), -ന്റെ/-ന് (genitive/dative), -ഉം (also), -ഓ. For Malayalam-script loans (ബുക്കിംഗ് കൺഫേം ആയി, ടെക്നീഷ്യൻ, SMS, ഇമെയിൽ) keep them as is; do not force Latin script. Use 'English adjective/noun + ആണ്/ആയി/ആകും' for state changes (clear ആയി, delivery complete ആയി, booking ആയി, active ആവും).
- **Example:** «ഡെലിവറി പൂർത്തിയായതായി കാണിക്കുന്നുണ്ട്» → «delivery complete ആയിട്ടാണ് കാണിക്കുന്നത്»
  - evidence COL-8ed6837df7 (banking): «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്തീയതി വെച്ച്; ഒരു നിമിഷം കാത്തി» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check ചെയ്യാം; ഒന്ന് wait ചെയ്യൂ.»
  - evidence COL-61f185a11d (banking): «സഹായം ആവശ്യമെങ്കിൽ ... ബന്ധപ്പെടാവുന്നതാണ്; നല്ലൊരു ദിവസം ആശംസിക്കുന്നു» → «വേറെ എന്തെങ്കിലും help വേണമെങ്കിൽ Zen Bank-ലേക്ക് വിളിക്കാം. വിളിച്ചതിന് thanks, have a ni»
  - evidence COL-f9f6abfd4b (banking): «നിങ്ങളെ സഹായിക്കാൻ കഴിഞ്ഞതിൽ സന്തോഷം; നല്ലൊരു ദിവസം ആശംസിക്കുന്നു» → «സഹായിക്കാൻ കഴിഞ്ഞതിൽ സന്തോഷം. Zen Bank-ലേക്ക് വിളിച്ചതിന് നന്ദി, have a nice day!»
- **Counterexample / limit:** Hyphenation is inconsistent: COL-ed2fde8210 has 'lineൽ' and COL-6d3cc0abfc 'planന്റെ' without a hyphen, while COL-61f185a11d has 'Zen Bank-ലേക്ക്'. Malayalam-script loans are used without issue in COL-bcce4f8059, COL-fece498833 and COL-9b210980b8, so the corpus does not tell us that Latin script is better in speech text. Also COL-f93a23108c (scripted) shows that switching to a polished English sentence ('complete the process ... on ZenMart') is wrong; mix at word level, not by switching the whole turn.

### ML-S14 · Pragmatics · Empirical (support 60, model confidence medium)
- **Principle:** Hedging, softening and permission-seeking. Annotators prefer 'ആകാം / ആയിരിക്കാം / തോന്നുന്നു' over blunt certainty ('ഒരു പ്രശ്നമുണ്ട' -> 'എന്തോ issue ഉണ്ടാകാം'), prefer '-ട്ടേ?' to ask permission ('verification തുടങ്ങട്ടേ?', 'link അയക്കട്ടേ?') over 'അനുവാദം നൽകണമോ / സൗകര്യപ്രദമാണോ', and state limits plainly ('ഇപ്പോൾ ഉറപ്പ് തരാൻ കഴിയില്ല, പക്ഷേ request പരിശോധിക്കും').
- **Use when:** Offer a cause tentatively ('device issue ആയിരിക്കാം'), then offer a next step as a question ('status ഒന്ന് check ചെയ്യട്ടേ?'). When you cannot promise something, say what you can do next in the same sentence. Request consent in 4-6 words ('ഇത് okay ആണോ?', 'സമ്മതമാണോ?') rather than long conditional frames.
- **Example:** «അനുവാദം നൽകണമോ; അയക്കുന്ന രീതിയിലായിരിക്കും ഇത് ചെയ്യുക» → «verification തുടങ്ങട്ടേ; link അല്ലെങ്കിൽ code അയക്കും; സമ്മതമാണോ?»
  - evidence COL-b8d3b537b4 (banking): «വെരിഫിക്കേഷൻ കോൾ ലഭിച്ചില്ലെങ്കിൽ ഒരു പ്രശ്നമുണ്ട്» → «verification call വന്നില്ലെങ്കിൽ എന്തോ issue ഉണ്ടാകാം. status ഒന്ന് check ചെയ്യട്ടേ?»
  - evidence COL-bc552b614a (banking): «ഇത് സാധാരണയായി ഒരു ഡിവൈസ് ഇഷ്യൂ അല്ലെങ്കിൽ രജിസ്ട്രേഷൻ പ്രശ്നം മൂലമാകാം; കൃത്യമായ കാരണം കണ» → «ഇത് device issue അല്ലെങ്കിൽ registration problem ആയിരിക്കാം; എന്താണ് പ്രശ്നമെന്ന് കണ്ടുപിട»
  - evidence COL-84412677a0 (banking): «ഉറപ്പില്ലാത്ത വാഗ്ദാനങ്ങൾ; എനിക്ക് ചെയ്യാൻ കഴിയുന്നത്; ഈ പ്രോസസ്സ് മുന്നോട്ട് കൊണ്ടുപോകുന്» → «ഉറപ്പില്ലാത്ത കാര്യങ്ങൾ promise ചെയ്യില്ല; എനിക്ക് ചെയ്യാൻ പറ്റുന്നത്; ഇത് മുന്നോട്ട് കൊണ്»
- **Counterexample / limit:** Refusal wording is thinly attested (COL-84412677a0, COL-061c5a8e5c only; Medium/High). The corpus does not show how to decline outright. Hedging is not always wanted: COL-db7169d1d9 says a hedged 'ബുക്ക് ചെയ്യാൻ ശ്രമിക്കാം' weakens a confirmation after the customer agreed.

### ML-S15 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 617, model confidence medium)
- **Principle:** Apology and empathy: use short 'ക്ഷമിക്കണം / സോറി / sorry' and a brief reaction ('അത് ബുദ്ധിമുട്ടായല്ലോ', 'അത് ആശങ്കയുണ്ടാക്കും') instead of 'ഖേദമുണ്ട്', 'ക്ഷമ ചോദിക്കുന്നു', 'തീർച്ചയായും ആശങ്കാജനകമാണ്' or repeating the customer's concern in a long formal clause (apology_empathy 617 entries).
- **Use when:** Open with 'ക്ഷമിക്കണം' or 'സോറി' (English 'sorry' is acceptable), name the specific failure ('card number clear ആയി കേട്ടില്ല', 'SMS ഇപ്പോഴും പോകാത്തതിൽ sorry'), then move straight to the next action. Acknowledge concern in a short clause, not a mirrored sentence.
- **Example:** «കേൾക്കുന്നതിൽ ഖേദമുണ്ട്; നെറ്റ്വർക്ക് സംബന്ധമായ പ്രശ്നമാണോ എന്ന് ഉറപ്പുവരുത്താൻ» → «SMS ഇപ്പോഴും പോകാത്തതിൽ sorry. ... network issue ആണോ എന്ന് check ചെയ്യാൻ city/district പറയാമോ?»
  - evidence COL-db849f641f (telecom_internet): «കേൾക്കുന്നതിൽ ഖേദമുണ്ട്; നെറ്റ്വർക്ക് സംബന്ധമായ പ്രശ്നമാണോ എന്ന് ഉറപ്പുവരുത്താൻ; നിങ്ങളുടെ» → «SMS ഇപ്പോഴും പോകാത്തതിൽ sorry. restart, balance, Message Centre, SIM settings എല്ലാം നോക്ക»
  - evidence COL-06726d9137 (banking): «വ്യക്തമായി കേൾക്കാൻ സാധിച്ചില്ല; അക്കങ്ങൾ ഒന്നൊന്നായി വ്യക്തമായി പറയാമോ» → «ക്ഷമിക്കണം, card number clear ആയി കേട്ടില്ല. ഓരോ digit-ഉം പതുക്കെ പറയാമോ?»
  - evidence COL-c04d5f5e93 (banking): «നിങ്ങളുടെ പ്രതികരണം ലഭ്യമല്ലാത്തതിനാൽ; എനിക്ക് മുന്നോട്ട് പോകാൻ കഴിഞ്ഞില്ല» → «സോറി, മറുപടി കേൾക്കാൻ പറ്റിയില്ല. നിങ്ങൾ line-ൽ ഉണ്ടോ? ഈ 5000 രൂപയുടെ transaction-ന്റെ det»
- **Counterexample / limit:** Both Malayalam and English apologies are accepted (ക്ഷമിക്കണം in COL-06726d9137, സോറി/sorry in COL-c04d5f5e93, COL-f28f80efbc), so no single form is required. COL-1272a6e66e keeps the formal 'ആശങ്കയുണ്ടെന്ന് മനസ്സിലാക്കുന്നു' in its SAID, and the corpus has few rows isolating pure empathy phrasing.

### ML-S16 · Pragmatics · Empirical (support 30, model confidence low)
- **Principle:** Spoken sequencing is plain and short. Written ordinals and connectors are replaced: 'ആദ്യമായി / രണ്ടാമതായി' -> 'ആദ്യം / പിന്നെ'; 'അതായത്' -> 'അപ്പോൾ'; 'എന്നിരുന്നാലും' -> 'പക്ഷേ'; 'ഈ സാഹചര്യത്തിൽ' -> 'അങ്ങനെയാണെങ്കിൽ'; 'അടുത്ത ഘട്ടമായി' -> 'next'; long checklists are summarised ('ചുരുക്കത്തിൽ').
- **Use when:** Introduce steps with 'ആദ്യം', 'പിന്നെ', 'അതിന് ശേഷം', 'next'. Use 'അപ്പോൾ' to move from the customer's detail to the next question. Do not re-read a long checklist when the customer has not asked; when you must recap, make it brief and end with 'clear ആണോ?' or 'മനസ്സിലായോ?', not a scripted comprehension check.
- **Example:** «അതായത്; താമസിക്കാൻ പറ്റിയ റൂം ഓപ്ഷനുകൾ» → «അപ്പോൾ; താമസിക്കാൻ പറ്റിയ റൂമുകൾ»
  - evidence COL-d7f1c2d9cd (healthcare): «അവിടെ എത്തുന്നതിനെക്കുറിച്ചുള്ള ചില കാര്യങ്ങൾ താഴെ പറയുന്നവയാണ്; ആദ്യമായി; അപ്പോയിന്റ്മെന്» → «അവിടെ എത്തുമ്പോൾ ശ്രദ്ധിക്കേണ്ട കുറച്ച് കാര്യങ്ങളുണ്ട്; ആദ്യം; appointment സമയത്തിന് എത്തു»
  - evidence COL-c5d5b13f66 (travel_hospitality): «താങ്കൾക്ക്; അതായത്» → «നിങ്ങൾക്ക്; അപ്പോൾ»
  - evidence COL-f784fb76d3 (travel_hospitality): «അതായത്; മുതിർന്നവരും കുട്ടികളും ഉൾപ്പെടെ» → «അപ്പോൾ; മുതിർന്നവരും കുട്ടികളും കൂടി»
- **Counterexample / limit:** Counts are small (അതായത് 4, എന്നിരുന്നാലും 4) and mostly Medium confidence. COL-f784fb76d3 is flagged as scripted form-filling; COL-3325358fc5 shows the problem is repeating a long checklist after the customer said they can hear, not the transition word itself. COL-6557aba6fc suggests that the better fix is shortening the whole noun phrase ('plumber വരാനുള്ള appointment').

### ML-S17 · Context-dependent usage · Empirical (support 7418, model confidence medium)
- **Principle:** The same simplify-and-mix strategy holds across domains, but the English nouns vary: banking/loans (OTP, DOB, PAN number, debit, dispute request, overdraft, EMI, restructuring, minimum balance, verification link), e-commerce (order ID, return request, refund, courier, damage photos, original packaging, tracking update), healthcare (appointment, test, fasting, checkup, estimate, advance deposit, home collection, consultation), telecom (plan, validity, recharge, data balance, hotspot, mobile data, network issue, SIM settings), travel (check-in, rooms, branch), home_services (service request, technician, plumber, reference number). Domain counts: travel_hospitality 1124, telecom_internet 1048, home_services 1000, banking 987, real_estate 839, loans_credit 746, healthcare 744, e_commerce 664, insurance 266.
- **Use when:** Before writing a line, list the domain's stable English nouns and use them; keep everyday words (പണം, രൂപ, നമ്പർ, ദിവസം, ഡോക്ടർ, വീട്) in Malayalam. State amounts as digits plus 'രൂപ' ('total estimate 1,500 രൂപയാണ്'). Keep medical/legal instructions short ('fasting ആയിരിക്കണം').
- **Example:** «ഉപവാസം ഇരിക്കേണ്ടതുണ്ട്; പരിശോധനയ്ക്ക് വരുന്നതിന് മുൻപ്» → «testന് വരുന്നതിന് മുമ്പ് fasting ആയിരിക്കണം»
  - evidence COL-c91319edba (healthcare): «ആകെ ഏകദേശ ചിലവ് ആയി കണക്കാക്കിയിരിക്കുന്നത്; മുൻകൂട്ടി അടയ്ക്കേണ്ടി വരുന്ന; അടയ്ക്കാവുന്നത» → «total estimate 1,500 രൂപയാണ്; advance deposit 500 രൂപയാണ്; ബാക്കി amount appointment കഴിഞ്»
  - evidence COL-7b403c4e1e (banking): «പരിശോധിക്കാൻ ഞാൻ ഇപ്പോൾ തയ്യാറാണ്; നിലവിലെ സാഹചര്യവും പറയാമോ?» → «Verification കഴിഞ്ഞു. Payment holiday അല്ലെങ്കിൽ restructuring options നോക്കാം. ഇത് ഏത് lo»
  - evidence COL-0ffe4a3ae1 (telecom_internet): «നിലവിലെ പ്ലാൻ; പ്രതിദിനം; ഉൾപ്പെടുന്നു; ഓപ്ഷനുകൾ ലഭ്യമാണ്; വാലിഡിറ്റി കഴിയുന്നതുവരെ ഉപയോഗി» → «ഇപ്പോഴത്തെ plan; daily 2 GB; ഇതിൽ 2 GB/day ഉണ്ട്; കുറച്ച് options ഉണ്ട്; validity തീരുന്നത»
- **Counterexample / limit:** Domain-specific Malayalam terms sometimes remain (COL-e70735ec35: 'മിനിമം ബാലൻസ് ... ചാർജ് വരും' in Malayalam script; COL-bcce4f8059: 'ടെക്നീഷ്യൻ', 'റെഫറൻസ് നമ്പർ'). Real estate (839 entries) and insurance (266) are barely visible in the rows provided (COL-d89df9d28d, COL-18b39a63ac, COL-6164bf760a, COL-ec96c1d9c5), so these domains cannot be characterised. COL-e4f51bc64f also flags a domain mismatch (home collection offered for an MRI), a content error rather than a language issue.

### ML-S18 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 3, model confidence low)
- **Principle:** Greeting and opening: the generic 'ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കും' and 'ഞാൻ നിങ്ങളെ സഹായിക്കാൻ ഇവിടെയുണ്ട്; എന്താണ് നിങ്ങൾക്ക് അറിയേണ്ടത്' are shortened to 'ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?' or 'എന്ത് help വേണം?'.
- **Use when:** Open with a short question ('എന്ത് help വേണം?') and skip the self-announcement and 'ഇന്ന്'. For still-on-the-line checks use 'ഹലോ, കേൾക്കുന്നുണ്ടോ?' (not 'നിങ്ങൾ അവിടെയുണ്ടോ?').
- **Example:** «ഞാൻ നിങ്ങളെ സഹായിക്കാൻ ഇവിടെയുണ്ട്; എന്താണ് നിങ്ങൾക്ക് അറിയേണ്ടത്» → «എന്ത് help വേണം?»
  - evidence COL-0e89daa514 (banking): «ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കും» → «ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?»
  - evidence COL-82a2f3b7ad (telecom_internet): «ഞാൻ നിങ്ങളെ സഹായിക്കാൻ ഇവിടെയുണ്ട്; എന്താണ് നിങ്ങൾക്ക് അറിയേണ്ടത്» → «എന്ത് help വേണം?»
  - evidence COL-5d3f81276e (home_services): «നിങ്ങൾ അവിടെയുണ്ടോ? ---» → «ഹലോ, കേൾക്കുന്നുണ്ടോ?»
- **Counterexample / limit:** Only three rows support this, from a function (greeting_self_intro) that has 357 entries in the corpus; COL-0e89daa514 (Medium) retains 'ഞാൻ നിങ്ങളെ ... സഹായിക്കണം'. The corpus rows provided do not show how the agent should introduce itself or the company name.

**This corpus cannot teach (ml-IN):** Anything about CUSTOMER speech: the corpus contains only corrections of AGENT lines, so customer register, dialect or code-mixing level must not be inferred (several WHY notes mention the customer's style, but that is annotator commentary, not data). · Regional or community variation within Malayalam (Malabar, Central Kerala, Travancore, Muslim/Christian/Hindu usage, Gulf-returnee speech). No row labels region or dialect. · Prosody, pacing, pronunciation, TTS or ASR behaviour, and how Latin-script English words should be read aloud. · Addressee-dependent honorific choice (age, seniority, gender, 'സർ/മാഡം'). 'സർ' appears once (COL-e44a0065d2); there is no evidence on when to use ചേട്ടാ, ചേച്ചി, അമ്മ, etc. · How to refuse or decline firmly, how to handle anger, or how to escalate: refusal is attested in only two rows (COL-84412677a0, COL-061c5a8e5c). · Real estate and insurance language, and any automotive domain terminology (explicitly excluded). · Greeting and self-introduction wording (357 entries per statistics but only about three rows are visible here). · Whether a single annotator's SAID is the majority native norm; each row is one correction with a conf label, so strength is only from repetition of patterns across rows. · Frequency in real speech of Latin vs Malayalam-script spellings; only the share of colloquial entries with Latin script (0.716) is given.

**Exactly what the author receives (rendered block):**
```
- For routine service actions, annotators replace formal Malayalam action verbs with an English verb stem plus ചെയ്യ് (check, verify, submit, note, book, confirm, register, update, solve, contact, complete, pay). e.g. «ആണെന്ന് മനസ്സിലാക്കുന്നു; പരിശോധിച്ച് അറിയിക്കാം» → «നിങ്ങളുടെ DOB March 24, 2001 ആണല്ലേ? ഒന്ന് check ചെയ്യാം.»
- Hold or wait requests: the formal 'ദയവായി ഒരു നിമിഷം/അല്പസമയം കാത്തിരിക്കുക' and the 'കാത്തിരിക്കുമല്ലോ' ending are consistently rewritten as short, softened spoken forms: 'ഒരു minute wait ചെയ്യൂ / wait ചെയ്യണേ / കാത്തിരിക്കൂ / കാത്തിരിക്കണേ'. e.g. «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്ത» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check »
- Replace the formal polite/impersonal future and potential endings (-ുന്നതാണ്, -ാവുന്നതാണ്, -ുന്നതായിരിക്കും, -ുമല്ലോ, സാധിക്കും) with plain spoken endings: -ും, -ാം, -ൂ, -ണേ. e.g. «പരാതിയുടെ നിലവിലെ അവസ്ഥ; 5-7 പ്രവൃത്തി ദിവസങ്ങൾ; എത്രയും പെട» → «complaint-ന്റെ ഇപ്പോഴത്തെ status; 5–7 working days; പെട്ടെന്»
- Imperatives with -ുക are softened to -ൂ or -ണേ in spoken instructions, and 'ദയവായി' is dropped, usually replaced by 'ഒന്ന്'. e.g. «ദയവായി അൽപ്പസമയം കാത്തിരിക്കുക» → «ഒരു മിനിറ്റ് കാത്തിരിക്കൂ»
- Closing a call: replace 'ശുഭദിനം നേരുന്നു / നല്ലൊരു ദിവസം ആശംസിക്കുന്നു' and 'വിളിക്കാവുന്നതാണ് / ബന്ധപ്പെടാവുന്നതാണ്' with a short thanks plus 'നല്ല ദിവസം!' or English 'have a nice day', and 'എപ്പോൾ വേണമെങ്കിലും വിളിക്കാം'. e.g. «വിവരങ്ങൾ ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്; ബന്ധപ്പെടാവുന്നതാണ്; ശ» → «ശരി, നിങ്ങളുടെ request details note ചെയ്തിട്ടുണ്ട്. വേറെ സഹാ»
- The 'anything else?' offer is almost always rendered as 'വേറെ എന്തെങ്കിലും help വേണോ?'. e.g. «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ» → «വേറെ എന്തെങ്കിലും help വേണോ?»
- Domain and process nouns are left in English (or in Malayalam-script transliteration) rather than translated: OTP, DOB, registered mobile number, appointment, booking, refund, status, estimate, advance deposit, invoice, receipt, working days, reference number, e.g. «രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പർ» → «നിങ്ങളുടെ registered mobile number ഒന്ന് പറയാമോ?»
- Address the customer with 'നിങ്ങൾ/നിങ്ങളുടെ/നിങ്ങൾക്ക്', not 'താങ്കൾ/താങ്കളുടെ/താങ്കൾക്ക്'; and drop most possessive 'നിങ്ങളുടെ' and subject 'ഞാൻ/എനിക്ക്' when context is clear. e.g. «താങ്കൾ; അടുത്ത നടപടി; കൃത്യമായി പരിശോധിക്കാനായി; അറിയേണ്ടതുണ» → «നിങ്ങൾ; അടുത്തത് എന്താണെന്ന്; ഒന്ന് check ചെയ്യാൻ; അറിയണം»
- Shorten bureaucratic purpose, passive and nominal constructions into spoken verbs. e.g. «ഉറപ്പില്ലാത്ത വാഗ്ദാനങ്ങൾ; എനിക്ക് ചെയ്യാൻ കഴിയുന്നത്; ഈ പ്ര» → «ഉറപ്പില്ലാത്ത കാര്യങ്ങൾ promise ചെയ്യില്ല; എനിക്ക് ചെയ്യാൻ പ»
- Acknowledging and confirming a customer's input: short spoken acknowledgements replace ceremonial ones. 'ഞാൻ മനസ്സിലാക്കുന്നു' -> 'മനസ്സിലായി'; 'തീർച്ചയായും' -> 'ശരി'; 'ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്' -> 'note ചെയ്തിട്ടുണ്ട്'; 'ഞാൻ സ്ഥിരീകരിക്കുന്നു' -> 'ശരി, ... e.g. «ചെറിയൊരു തടസ്സം ഉണ്ടായെന്നു തോന്നുന്നു; ഞാൻ മനസ്സിലാക്കുന്നു» → «ചെറിയ connection issue ഉണ്ടായെന്ന് തോന്നുന്നു; മനസ്സിലായി; b»
```

## mr-IN — 14 skills

Category coverage: Colloquial grammar & morphology 3, Spoken sentence construction 1, Natural code-mixing 1, Register & politeness 1, Pragmatics 1, Confirmations/clarifications/acknowledgements 4, Domain & everyday vocabulary 1, Numbers, dates, amounts 0, Written vs spoken 1, Context-dependent usage 1

**Not extracted for this language:** Numbers, dates, amounts.

### MR-S1 · Colloquial grammar & morphology · Weakly empirical (support 270, model confidence high)
- **Principle:** Express actions as an English noun/verb plus a Marathi light verb (करा/करते/करू/होतो/झालं) instead of a Sanskritic Marathi verb phrase. Dominant patterns: check करणे (81), help करणे (16), verification/verify करणे (23), call करणे (11), raise करणे (9), complete करणे (8), compare, submit, confirm, note, request, cover होणे.
- **Use when:** Write 'status check करते', 'account verify करावं लागेल', 'payment complete करा', 'complaint raise करू शकते', 'documents submit करा', 'details confirm करायचे आहेत', 'cover होतं', 'note करून ठेवते', 'परत call करा'. Put the English item in the same slot the Marathi noun/verb stem would occupy and inflect only the light verb for tense, person and politeness.
- **Example:** «तुमच्या तक्रारीची सद्यस्थिती तपासण्यासाठी; योग्य रक्कम भरून तुमची प्रक्रिया पूर्ण करा» → «complaint चा status check करण्यासाठी; योग्य amount भरून payment complete करा»
  - evidence COL-a010a5e26e (banking): «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद्यस्थिती तपासण्यासाठी; एक सुरक» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण्यासाठी; secure verification स»
  - evidence COL-94ff989115 (banking): «तुमची verification यशस्वी झाली आहे; transaction शी संबंधित dispute चा status; कृपया एक क्ष» → «तुमचं verification झालंय; त्या transaction चा dispute status check करतेय; एक मिनिट थांबा»
  - evidence COL-1a7551c89f (banking): «तुम्ही डिस्प्युट सबमिट केल्याचा अर्थ असा नाही की रिफंड अप्रूव्ह झाला आहे; तुमच्या तक्रारीच» → «dispute submit केलं म्हणजे refund approve झाला असं नाही; complaint चा status check करण्यास»
- **Counterexample / limit:** Native Marathi verbs are still kept for the most everyday actions: 'तपासते' (COL-761455aeec), 'बघते' (COL-38abde5581), 'सांगते', 'पाठवते', 'थांबा'. The light-verb pattern is for process/transactional verbs, not for basic speech verbs.

### MR-S2 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 23, model confidence high)
- **Principle:** Verification and identity-check steps (the largest functional cluster, confirm_verify 196 entries) are stated as a plain need followed by a permission-seeking offer: 'तुमचं verification करावं लागेल' ... 'verification सुरू करू का?'. The formal 'सुरक्षित पडताळणी प्रक्रिया सुरू करू शकते का' is shortened.
- **Use when:** Say why/that verification is needed ('आधी तुमचं verification करावं लागेल' / 'मला तुमचं account verify करावं लागेल'), then ask 'verification सुरू करू का?' using first-person '-ू का' rather than 'करू शकते का'. Use English 'verification/verify/secure verification', not पडताळणी/ओळख पटवणे/खातरजमा.
- **Example:** «तुमची ओळख पटवणे आवश्यक आहे; एक सुरक्षित व्हेरिफिकेशन प्रक्रिया सुरू करू शकते का» → «आधी तुमचं verification करावं लागेल; verification सुरू करू का?»
  - evidence COL-a010a5e26e (banking): «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद्यस्थिती तपासण्यासाठी; एक सुरक» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण्यासाठी; secure verification स»
  - evidence COL-2592cab42d (banking): «मी नक्कीच मदत करण्याचा प्रयत्न करते; तुमची ओळख पटवण्यासाठी; सुरक्षित पडताळणी प्रक्रिया» → «मी नक्की मदत करते; तुमचं verification करण्यासाठी; secure verification सुरू करू का?»
  - evidence COL-bb7c53c738 (banking): «माहिती मिळवून देण्यास मदत करू शकते; खातरजमा करावी लागेल; सुरक्षित व्हेरिफिकेशन प्रोसेस सुर» → «लोनची माहिती मिळवायला help करू शकते; तुमचं verification करावं लागेल; verification process »
- **Counterexample / limit:** In short isolated fragments annotators did choose Marathi तपासणे/तपासली/माहिती तपासण्यासाठी for verification (COL-4f7eae373e, COL-f9cbbba5af, COL-d64ecec5d2, COL-88d557500e), so Marathi 'तपास-' is an acceptable alternative, but the multi-clause agent turns here overwhelmingly use English 'verification'.

### MR-S3 · Colloquial grammar & morphology · Weakly empirical (support 90, model confidence high)
- **Principle:** Spoken Marathi contracts neuter/past forms: -णे/-ते/-ये endings become -णं/-तं, and 'झाली/झाले आहे' becomes 'झालंय/झालं आहे'; 'सोपे' becomes 'सोपं', 'वाटणे' becomes 'वाटणं', 'करत आहे' becomes 'करतेय'. Counts: -े to -ं x43, -ी to -ं x22, -ी to -ंय x6, -ा to -ं x8.
- **Use when:** Use -ं for neuter and for possessive agreement with neuter nouns ('तुमचं verification', 'transaction चं status', 'तुमचं card'), contract progressive/perfect to 'check करतेय', 'झालंय', 'दिसतंय', 'येतोय'. Use 'साहजिक/सोपं/सुरू होतं' instead of 'स्वाभाविक/सोपे/सुरू होते'.
- **Example:** «तुमची verification यशस्वी झाली आहे; सद्यस्थिती तपासण्यासाठी» → «तुमचं verification झालंय; status check करतेय»
  - evidence COL-a010a5e26e (banking): «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद्यस्थिती तपासण्यासाठी; एक सुरक» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण्यासाठी; secure verification स»
  - evidence COL-05f04095b0 (banking): «मला नेमक्या कोणत्या transaction बद्दल बोलायचे आहे ते समजून घ्यायला आवडेल; यामुळे मला योग्य» → «कोणता transaction आहे ते आधी समजून घ्यायचं आहे; त्यामुळे मला details शोधायला सोपं जाईल»
  - evidence COL-94ff989115 (banking): «तुमची verification यशस्वी झाली आहे; transaction शी संबंधित dispute चा status; कृपया एक क्ष» → «तुमचं verification झालंय; त्या transaction चा dispute status check करतेय; एक मिनिट थांबा»
- **Counterexample / limit:** The long form 'झालं आहे' / 'झाली आहे' is also kept in the corrected speech (COL-e48c4bcff6 'payment successful झालं आहे', 'तुमची order ship झाली आहे'; COL-dbc161e5d9 'verification झालं आहे'), so full 'आहे' is not wrong; contraction is a preference, not a rule. Note that Marathi nouns keep their own gender agreement (order is feminine 'झाली', verification neuter 'झालं').

### MR-S4 · Colloquial grammar & morphology · Empirical (support 80, model confidence high)
- **Principle:** Requests for information use the short future/modal 'सांगाल का?' and offers use first-person '-ू का?', instead of the formal 'सांगू शकाल का / देऊ शकाल का / करू शकते का / शकेन'. Marked counts: -ू to -ाल x31, -ू to -ते x10, -ेन to -ते x6, 'शकाल' dropped x35, 'शकते' dropped x22.
- **Use when:** Ask: 'reference number सांगाल का?', 'Order ID सांगाल का?', 'registered mobile number सांगाल का?', 'pincode सांगाल का?'. Offer: 'verification सुरू करू का?', 'help करू का?'. State agent capability in simple present: 'मी ... check करते / सांगते' instead of 'करू शकेन'. Keep the same gender suffix as the agent persona (-ते feminine in most rows, -तो in COL-06c2c1a78e, so follow the persona, do not hardcode).
- **Example:** «कृपया तुमचा पूर्ण रेफरन्स नंबर सांगू शकाल का?» → «पूर्ण reference number सांगाल का?»
  - evidence COL-f9bd5f03a4 (banking): «माहिती देण्याचा पूर्ण प्रयत्न करेन; तुम्ही मला त्या transaction ची तारीख किंवा अंदाजे amou» → «मी तुम्हाला माहिती देण्याचा प्रयत्न करते; transaction ची date किंवा अंदाजे amount सांगाल क»
  - evidence COL-1ec4a6e486 (banking): «तुमच्या या डिस्प्युटची सद्यस्थिती तपासण्यासाठी; मला थोडी अधिक माहिती हवी आहे; कृपया तुमचा » → «dispute चा status check करण्यासाठी; मला अजून थोडी माहिती हवी आहे; पूर्ण reference number स»
  - evidence COL-01f9c57d5d (e_commerce): «मला समजले की; यामुळे तुम्हाला त्रास होत असेल तर मी दिलगीर आहे; सांगू शकाल का?» → «मला कळलं की; तुम्हाला याचा त्रास झाला असेल तर sorry; तुमचा Order ID सांगाल का?»
- **Counterexample / limit:** 'करू शकते/शकतो' is retained when the agent states an optional action rather than asks for information: 'complaint raise करू शकते' (COL-2d8d30b617), 'complaint raise करू शकतो' (COL-b8d65a7567), 'help करू शकते' (COL-bb7c53c738). Also the gender suffix differs by agent persona (COL-06c2c1a78e uses 'help करतो').

### MR-S5 · Natural code-mixing · Weakly empirical (support 90, model confidence high)
- **Principle:** Domain and process nouns are said in English, while grammar, case markers, verbs of everyday action and connectives stay Marathi. 81% of corrected segments contain Latin script. Typical swaps: नोंदणीकृत मोबाईल नंबर to registered mobile number (x9), सुरक्षित पडताळणी प्रक्रिया to secure verification (x4), पत्त्याचा पुरावा/ओळखीचा पुरावा/जन्माचा पुरावा to address proof/ID proof/DOB proof, कागदपत्रे to documents, पर्याय to option, पद्धत to method, तक्रार to complaint/dispute, परिसर to area.
- **Use when:** Use English for service-specific nouns (status, plan, validity, premium, claim, policy number, appointment, slot, order, payment, branch, option, method, document names) and attach Marathi case markers after a space: 'transaction चा status', 'account चं verification', 'registered mobile number वर', 'ZenMart ला contact', 'area मध्ये', 'branch मध्ये'. Keep Marathi function words (आधी, म्हणजे, काही, अजून, तिथे जाऊन, लागेल).
- **Example:** «नोंदणीकृत मोबाईल नंबर सांगू शकाल का; तुमच्या परिसरात» → «registered mobile number सांगाल का; तुमच्या area मध्ये»
  - evidence COL-544cd99a74 (healthcare): «मला समजले; त्याबद्दल मी दिलगीर आहे; नोंदणीकृत मोबाईल नंबर सांगाल का» → «समजलं; त्याबद्दल sorry; तुमचं नाव किंवा registered mobile number सांगाल का?»
  - evidence COL-adcbf84179 (healthcare): «रद्द करण्यास; प्रथम तुमची माहिती तपासावी लागेल; नोंदणीकृत मोबाईल नंबर; सांगू शकाल का» → «cancel करायला; आधी तुमचे details check करावे लागतील; registered mobile number; सांगाल का?»
  - evidence COL-0675ebde8c (healthcare): «नोंदणीकृत माहिती; नोंदणीकृत मोबाईल नंबर सांगू शकाल का» → «तुमचे registered details किंवा Patient ID पाहिजे; registered mobile number सांगाल का?»
- **Counterexample / limit:** English is NOT used for everything: plain Marathi is kept for 'लाईट गेली आहे', 'कुठून कुठे जायचं आहे?', 'पैसे पाठवायचे आहेत', 'चालतो/वापरता येतो', 'फरक' for discrepancy, 'उत्तर', 'त्रास/अडचण' (COL-3b9b134923, COL-2cd5f10739, COL-c3b4e70edb, COL-18895082c0, COL-754174cd94, COL-d82a138995, COL-b001eec5dc). Script is also not uniform: annotators write some loans in Devanagari (लाईट, एरियामध्ये, पेशंट, सॉरी, टोटल, डिलिव्हरी: COL-89217fbf8b, COL-bdf46eedb8, COL-c52a2e6fc2, COL-7fdd3fec19, COL-61b4d8d4bf), so a Latin-vs-Devanagari choice for a given loanword is not determined by this corpus.

### MR-S6 · Register & politeness · Weakly empirical (support 35, model confidence medium)
- **Principle:** Drop stiff politeness scaffolding but keep a polite, plural-'तुम्ही' tone. 'कृपया एक क्षण प्रतीक्षा करा' becomes 'एक मिनिट थांबा' / 'थोडं wait करा' / 'जरा थांबा'; 'मला ... जाणून घ्यायला आवडेल' becomes a direct question; 'मी नक्कीच मदत करण्याचा प्रयत्न करते' becomes 'मी नक्की मदत करते' or 'मी help करते'.
- **Use when:** Use bare polite imperatives ('थांबा', 'सांगा', 'call करा', 'wait करा') without कृपया, soften with 'थोडं/जरा/नक्की'. Delete 'प्रयत्न करते/करेन' hedging ('मदत करण्याचा प्रयत्न' dropped x22) and say 'मी help करते'. Keep तुम्ही/तुमचं throughout.
- **Example:** «कृपया एक क्षण प्रतीक्षा करा; मदत करण्याचा प्रयत्न करते» → «एक मिनिट थांबा; मी help करते»
  - evidence COL-94ff989115 (banking): «तुमची verification यशस्वी झाली आहे; transaction शी संबंधित dispute चा status; कृपया एक क्ष» → «तुमचं verification झालंय; त्या transaction चा dispute status check करतेय; एक मिनिट थांबा»
  - evidence COL-3f6e01f2ff (travel_hospitality): «शोधण्याचा प्रयत्न करते; कृपया एक क्षण थांबा; क्षमस्व; बुकिंगशी संबंधित इतर काही माहिती हवी» → «booking details check करते; जरा थांबा; Sorry; booking बद्दल अजून काही information हवी आहे »
  - evidence COL-eb3cd82873 (loans_credit): «अर्जाची माहिती तपासत आहे; कृपया थोडा वेळ प्रतीक्षा करा» → «तुमचा application अजून check करतोय, थोडं wait करा»
- **Counterexample / limit:** Politeness is not dropped entirely: 'तुम्ही', 'नक्की', 'सांगाल का' and apologies remain, and 'आपण/आपलं' appears for inclusive 'we/our' ('आपलं बोलणं मध्येच थांबलंय', COL-ee0cb2d954; 'check करूया', COL-6392803cfd). The corpus shows only agent politeness; nothing here licenses blunt or informal 'तू'.

### MR-S7 · Domain & everyday vocabulary · Weakly empirical (support 20, model confidence medium)
- **Principle:** Replace Sanskritic/bureaucratic Marathi lexicon with everyday Marathi where a Marathi word is still wanted: तपशील to माहिती, याव्यतिरिक्त/याशिवाय to त्याशिवाय, उदाहरणार्थ to म्हणजे, कायमस्वरूपी to कायमचं, सर्वसाधारणपणे/सहसा to साधारणपणे/बहुतेक वेळा, गोपनीयतेसाठी to सुरक्षिततेसाठी, शुल्क/हस्तांतरित to पैसे/पैसे पाठवते, गैरसोय to त्रास/अडचण, प्रतिसाद to उत्तर, आवश्यक to लागणारी, अधिक to अजून/नेमकी.
- **Use when:** When not switching to English, pick the colloquial Marathi word: 'अजून थोडी माहिती हवी आहे', 'त्याशिवाय', 'म्हणजे' for 'for example', 'पैसे पाठवायचे आहेत', 'तुमच्या reply ची वाट पाहतेय', 'आणखी/अजून काही माहिती हवी आहे का?'.
- **Example:** «याव्यतिरिक्त; तपशील; हस्तांतरित करू इच्छिता» → «त्याशिवाय; माहिती; पैसे पाठवायचे आहेत»
  - evidence COL-d48cb0585f (banking): «तपशील» → «माहिती»
  - evidence COL-5334ff7d36 (banking): «तपशील, नोंदणीकृत ईमेल» → «माहिती, दिलेल्या ईमेलवर»
  - evidence COL-2544f49c09 (banking): «याव्यतिरिक्त; यांसारखी इतर सरकारी कागदपत्रे; ऑनलाइन प्रक्रिया करायची आहे की; कागदपत्रे जमा» → «त्याशिवाय; दुसरे government documents पण; online update करायचं आहे की; documents जमा करायच»
- **Counterexample / limit:** Most individual swaps appear only once or twice (count 1-2 each), and the same 'तपशील' idea is also very often said as English 'details' (COL-05f04095b0, COL-adcbf84179), so 'माहिती' vs 'details' is a free choice. Some formal Marathi words survive in corrected speech: 'पैसे/प्रक्रिया/अडचण/नेमकी' and 'अपेक्षा'-type words are not replaced.

### MR-S8 · Spoken sentence construction · Weakly empirical (support 100, model confidence medium)
- **Principle:** Spoken sentences are shorter and more direct than formal ones. Abstract padding words are dropped: अधिक (x42), उपलब्ध (x36), विशिष्ट (x26), पूर्ण (x26), प्रयत्न (x22), 'मला हे जाणून घ्यायला आवडेल', 'तुम्हाला काही इतर प्रश्न असल्यास'. Questions become one clause: 'आहे का?', 'हवं आहे का?', 'कुठून कुठे जायचं आहे?'.
- **Use when:** Turn 'मला ... समजून घ्यायला आवडेल' into 'कोणता transaction आहे ते आधी समजून घ्यायचं आहे'; turn 'उपलब्ध आहे का' into 'आहे का' or 'available आहे का'; use 'अजून/आणखी' for अधिक; 'specific' or 'नेमकी' for विशिष्ट; end information-needs with 'हवी आहे का?' and options with 'कोणता option घ्यायला आवडेल?'.
- **Example:** «तुमच्याकडे तो उपलब्ध आहे का; कोणत्या ठिकाणावरून कोणत्या ठिकाणी प्रवास करायचा आहे» → «तुमच्याकडे आहे का?; कुठून कुठे जायचं आहे?»
  - evidence COL-05f04095b0 (banking): «मला नेमक्या कोणत्या transaction बद्दल बोलायचे आहे ते समजून घ्यायला आवडेल; यामुळे मला योग्य» → «कोणता transaction आहे ते आधी समजून घ्यायचं आहे; त्यामुळे मला details शोधायला सोपं जाईल»
  - evidence COL-dd51c3b3e9 (banking): «तुमची पडताळणी यशस्वी झाली आहे; तक्रार नोंदवण्यासाठी; मला हे जाणून घ्यायला आवडेल की तुम्हाल» → «तुमचं verification झालंय; dispute raise करण्यासाठी; नेमकी काय problem आली आहे; म्हणजे»
  - evidence COL-1ec4a6e486 (banking): «तुमच्या या डिस्प्युटची सद्यस्थिती तपासण्यासाठी; मला थोडी अधिक माहिती हवी आहे; कृपया तुमचा » → «dispute चा status check करण्यासाठी; मला अजून थोडी माहिती हवी आहे; पूर्ण reference number स»
- **Counterexample / limit:** The dropped_words counts are produced by alignment and include function words like 'आहे' (84) and 'हे' (25), so they are not all true omissions. Some formal-sounding words are retained by annotators: 'घ्यायला आवडेल' (COL-7dec514c11), 'अधिक' is sometimes kept as 'अजून थोडी' rather than deleted.

### MR-S9 · Confirmations/clarifications/acknowledgements · Empirical (support 24, model confidence medium)
- **Principle:** Apology and empathy: the Sanskritic apology words क्षमस्व / दिलगीर आहे / मला खेद आहे / कृपया मला माफ करा are replaced by 'sorry' (or 'सॉरी'), while the empathic clause itself stays in everyday Marathi. 'मला समजले' becomes 'समजलं / मला कळलं'.
- **Use when:** Open with 'sorry, ...' or end with '... त्याबद्दल sorry'; own errors with 'सॉरी, माझी चूक झाली' or 'माझ्यामुळे confusion झालं असेल तर sorry'; show empathy with 'हे खरंच त्रासदायक आहे', 'यामुळे तुम्हाला त्रास होतोय हे समजतंय', 'याची काळजी वाटणं साहजिक आहे'.
- **Example:** «क्षमस्व; माझ्या बोलण्यामुळे गोंधळ झाला असेल तर» → «Sorry, माझ्यामुळे confusion झालं असेल»
  - evidence COL-539527d737 (telecom_internet): «क्षमस्व; मला तुमचे बोलणे पूर्णपणे समजले नाही; तुम्हाला नेमकी काय मदत हवी आहे» → «sorry, मला नीट समजलं नाही; तुम्हाला काय help पाहिजे?»
  - evidence COL-3f6e01f2ff (travel_hospitality): «शोधण्याचा प्रयत्न करते; कृपया एक क्षण थांबा; क्षमस्व; बुकिंगशी संबंधित इतर काही माहिती हवी» → «booking details check करते; जरा थांबा; Sorry; booking बद्दल अजून काही information हवी आहे »
  - evidence COL-e7f62c3380 (travel_hospitality): «क्षमस्व; माझ्या बोलण्यामुळे गोंधळ झाला असेल तर; बुकिंगशी संबंधित माहिती; तुमच्या नावावर का» → «Sorry, माझ्यामुळे confusion झालं असेल; booking details हवेत; तुमच्या नावाने booking आहे का»
- **Counterexample / limit:** Empathy phrases are not translated into English (त्रास, काळजी, साहजिक, खरंच stay Marathi), and 'क्षमस्व' to 'sorry' was seen 5 times only; the apology_empathy function has 24 entries in total, so the pattern is consistent but the sample is small. The Devanagari 'सॉरी' also occurs (COL-c52a2e6fc2, COL-b655840f08, COL-484b688a41).

### MR-S10 · Confirmations/clarifications/acknowledgements · Empirical (support 12, model confidence medium)
- **Principle:** Closings and thanks: formal 'संपर्क साधल्याबद्दल धन्यवाद', 'भविष्यात काही मदत लागल्यास', 'तुमचा दिवस शुभ असो/शुभ जावो' become '[Brand] ला contact केल्याबद्दल thanks', 'पुढे काही help लागली तर नक्की सांगा/कळवा', 'तुमचा दिवस छान जावो'. Scheduled meet-ups close casually ('उद्या भेटूया. Thanks!').
- **Use when:** Close with: '<Brand> ला contact केल्याबद्दल thanks. पुढे काही help लागली तर नक्की सांगा. तुमचा दिवस छान जावो.' For return-call invitations: 'गरज पडली तर आम्हाला पुन्हा call करा'. For confirmed visits: 'ठीक आहे, उद्या सकाळी १० वाजता तुमची site visit confirm आहे. उद्या भेटूया.'
- **Example:** «संपर्क साधल्याबद्दल धन्यवाद; तुमचा दिवस शुभ असो» → «ZenMart ला contact केल्याबद्दल thanks; तुमचा दिवस छान जावो»
  - evidence COL-b2273a0a87 (e_commerce): «भविष्यात काही मदत लागल्यास; संपर्क साधल्याबद्दल; तुमचा दिवस शुभ असो» → «पुढे काही help लागली तर नक्की सांगा; ZenMart ला contact केल्याबद्दल thanks; तुमचा दिवस छान»
  - evidence COL-ad2a21587d (e_commerce): «भविष्यात काही मदत लागल्यास; संपर्क साधल्याबद्दल धन्यवाद; शुभ दिवस» → «पुढे काही help लागली तर सांगा; ZenMart ला contact केल्याबद्दल thanks; तुमचा दिवस छान जावो»
  - evidence COL-ee62a57fe1 (loans_credit): «भविष्यात काही मदत लागल्यास; संपर्क साधल्याबद्दल धन्यवाद; तुमचा दिवस शुभ असो» → «पुढे काही help लागली तर नक्की कळवा; Zen Credit ला contact केल्याबद्दल thanks; तुमचा दिवस छ»
- **Counterexample / limit:** 'दिवस छान जावो' keeps Marathi 'छान जावो' (no English 'nice day'), even where the annotation tag lists 'have a nice day' (COL-e65fc7928e). Only 4 entries are labelled closing; the visible closings come from e_commerce, loans_credit, real_estate and healthcare, so banking/insurance/telecom closings are not evidenced.

### MR-S11 · Pragmatics · Weakly empirical (support 12, model confidence medium)
- **Principle:** Explanations and clarifications are linked with spoken 'म्हणजे' ('that is / for example'), 'असं नाही', 'यावर depend आहे', 'त्यावर ठरते', 'आधी', replacing formal 'याचा अर्थ असा की', 'उदाहरणार्थ', 'अवलंबून असते', 'प्रथम', 'जेणेकरून'.
- **Use when:** Write 'dispute submit केलं म्हणजे refund approve झाला असं नाही'; 'म्हणजे parcel आज delivery साठी निघालं आहे'; 'म्हणजे त्या budget मध्ये येणारे दुसरे options सांगू शकेन'; 'price ... यावर depend करते'; start steps with 'आधी' and follow with 'मग'.
- **Example:** «याचा अर्थ असा की; ... यावर अवलंबून असू शकते» → «म्हणजे; ... यावर depend करते / त्यावर ठरते»
  - evidence COL-1a7551c89f (banking): «तुम्ही डिस्प्युट सबमिट केल्याचा अर्थ असा नाही की रिफंड अप्रूव्ह झाला आहे; तुमच्या तक्रारीच» → «dispute submit केलं म्हणजे refund approve झाला असं नाही; complaint चा status check करण्यास»
  - evidence COL-dd51c3b3e9 (banking): «तुमची पडताळणी यशस्वी झाली आहे; तक्रार नोंदवण्यासाठी; मला हे जाणून घ्यायला आवडेल की तुम्हाल» → «तुमचं verification झालंय; dispute raise करण्यासाठी; नेमकी काय problem आली आहे; म्हणजे»
  - evidence COL-4ab214ceab (e_commerce): «तुमच्या पेमेंटची नोंद आमच्याकडे झाली आहे; याचा अर्थ असा की; यांच्यात ताळमेळ बसण्यासाठी; जा» → «payment आमच्याकडे receive झालंय; म्हणजे; दोन्ही systems sync व्हायला; २४ तासांच्या आत; sta»
- **Counterexample / limit:** The 'अर्थ' construction is not always removed: 'तुमची problem पूर्ण solve झाली असा अर्थ नाही' stays (COL-3d29856d48). 'depend' as English verb is one option, 'त्यावर ठरते' is the Marathi alternative (COL-779c9f6b48).

### MR-S12 · Confirmations/clarifications/acknowledgements · Weakly empirical (support 15, model confidence medium)
- **Principle:** Scheduling and callback talk uses 'वेळ मिळेल तेव्हा', 'किती वाजता call करू?', 'note करते', and 'call करा' instead of 'सोयीनुसार', 'नोंद करून घेते', 'कॉल करणे सोयीचे होईल', 'संपर्क करेन'.
- **Use when:** Ask 'तुम्हाला कोणत्या वेळेला call करू?' and 'किती वाजता call करू?'; accept with 'उद्या संध्याकाळी call करायचा ते note करून ठेवते'; invite with 'तुम्हाला वेळ मिळेल तेव्हा परत call करा'; promise with 'तुम्ही call केल्यावर सगळे details सांगते'.
- **Example:** «तुमच्या सोयीनुसार; कॉल करणे सोयीचे होईल» → «तुम्हाला वेळ मिळेल तेव्हा call करा; किती वाजता call करू?»
  - evidence COL-e65fc7928e (e_commerce): «तुम्हाला जेव्हा सोयीचे वाटेल तेव्हा; आम्ही नेहमीच उपलब्ध आहोत; तुमचा दिवस शुभ जावो» → «तुम्हाला जेव्हा वेळ मिळेल तेव्हा परत call करा; आम्ही मदतीसाठी आहोत; तुमचा दिवस छान जावो»
  - evidence COL-a77cc30f3a (real_estate): «तुमच्या सोयीनुसार; तुमची ही माहिती नोंदवून घेते की तुम्ही स्वतःहून कळवाल; तुम्हाला काही इत» → «तुम्हाला वेळ मिळेल तेव्हा call करा; तुम्हीच नंतर कळवाल असं note करते; अजून काही प्रश्न असत»
  - evidence COL-58be7eddca (real_estate): «कॉल करण्यासाठी नोंद करून घेते; कॉल करणे सोयीचे होईल» → «उद्या संध्याकाळी call करायचा ते note करून ठेवते; किती वाजता call करू?»
- **Counterexample / limit:** Time expressions themselves (उद्या संध्याकाळी, सकाळी १० वाजता, तारीख, वेळ) stay in Marathi; English is used for call/note/confirm/slot only. time_schedule has 45 entries but only a few show callback phrasing, and appointment slot talk (healthcare) appears as 'slots सांगते' (COL-4201e0abd0) rather than a different pattern.

### MR-S13 · Written vs spoken · Weakly empirical (support 17, model confidence medium)
- **Principle:** Literary or Sanskritised words and phrasing are flattened to speech: बहुधा to कदाचित, सहसा to साधारणपणे/बहुतेक वेळा, एकूण to total, 'दुसरी गोष्ट म्हणजे' to 'दुसरा पर्याय म्हणजे', 'आपली बोलणी' to 'आपलं बोलणं', 'प्रकल्प' to 'project/काम', 'हस्तांतरित करू शकतो' to 'दुसऱ्या व्यक्तीकडे तुमचा कॉल देऊ शकतो'. Only 17 entries are tagged bookish_literary against 515 too_formal, so most corrections are about formality, not literariness.
- **Use when:** When writing explanatory or hedging lines, use 'कदाचित', 'साधारणपणे', 'तुम्हाला ... पाहिजे', plain verbs (देऊ शकतो, पाठवते) and neuter-contracted nouns (बोलणं, ठरते). For handoffs say 'दुसऱ्या व्यक्तीकडे तुमचा कॉल देऊ शकतो' rather than a formal transfer verb.
- **Example:** «अशा वेळी बहुधा; आपली बोलणी मध्येच थांबली आहे» → «कदाचित; आपलं बोलणं मध्येच थांबलंय»
  - evidence COL-d5d35ee314 (banking): «अशा वेळी बहुधा; बँक रेकॉर्डमध्ये रजिस्टर असू शकते; हे सोडवण्यासाठी; या प्रक्रियेसाठी» → «कदाचित; बँकेच्या रेकॉर्डमध्ये जुनं device register असेल; हा problem solve करण्यासाठी; यासा»
  - evidence COL-7dec514c11 (banking): «एका ठराविक कालावधीसाठी; दुसरी गोष्ट म्हणजे; जमा करावी लागते; यापैकी कोणत्या प्रकारात गुंतव» → «ठराविक काळासाठी; दुसरा पर्याय म्हणजे; जमा करायचे असतात; यापैकी कोणता option घ्यायला आवडेल?»
  - evidence COL-b8a7a8ffec (banking): «सहसा» → «साधारणपणे / बहुतेक वेळा»
- **Counterexample / limit:** 'प्रकल्प' maps to 'काम / प्रोजेक्ट' (COL-c70e3ce7fb) while other rows use English 'project' (COL-b655840f08), so no single replacement is mandated. 'ठराविक काळासाठी' is kept (COL-7dec514c11).

### MR-S14 · Context-dependent usage · Empirical (support 60, model confidence medium)
- **Principle:** Domain terminology determines which English nouns appear. Banking/loans: transaction, dispute, EMI, tenure, reference number, UPI/NEFT. Insurance: premium, coverage, claim, policy number, cover होतं, terms apply, network hospital, cashless. Home services (electricity): meter, complaint ID, electricity provider, outage, but 'लाईट गेली'. Healthcare: appointment, slot, patient/पेशंट, consultation, registered mobile number. Telecom: plan, validity, data, network issue, area. E-commerce: order, payment successful, ship, delivery. Real estate: project, 2/3 BHK, amenities, site visit, budget, price, area.
- **Use when:** Pick the English vocabulary that the call domain uses and put Marathi around it: 'या 3 BHK मध्ये family साठी भरपूर space आणि चांगल्या amenities आहेत. Area आणि price सांगू का?', 'सध्या तुमचं card courier कडे आहे', 'या तिन्ही गोष्टी cover होतात', 'तुमचा CBC report ready आहे'.
- **Example:** «ज्यामध्ये तुमच्या कुटुंबासाठी पुरेशी जागा आणि उत्तम सोयीसुविधा आहेत» → «या 3 BHK मध्ये family साठी भरपूर space आणि चांगल्या amenities आहेत»
  - evidence COL-dd63f0776d (real_estate): «ज्यामध्ये तुमच्या कुटुंबासाठी पुरेशी जागा आणि उत्तम सोयीसुविधा आहेत; क्षेत्रफळ जाणून घ्याय» → «या 3 BHK मध्ये family साठी भरपूर space आणि चांगल्या amenities आहेत. Area आणि price सांगू क»
  - evidence COL-86a58ff776 (real_estate): «आमच्या उपलब्ध पर्यायांमध्ये; कोणत्या प्रकारची प्रॉपर्टी हवी आहे; की काही वेगळे?» → «आमच्याकडे Sarjapur Road वर कोणते projects आहेत ते check करते. तुम्हाला 2 BHK पाहिजे की 3 B»
  - evidence COL-7b75e8fdfc (insurance): «सामान्य माहिती; या तिन्ही गोष्टींचा समावेश होतो; तुमच्या कारचे स्वतःचे नुकसान; दुसऱ्या व्य» → «basic information; या तिन्ही गोष्टी cover होतात; तुमच्या स्वतःच्या car चं damage; दुसऱ्याच»
- **Counterexample / limit:** Everyday-utility vocabulary stays Marathi even in a technical domain: 'लाईट गेली आहे', 'लाईट जाण्यामागे' (COL-3b9b134923, COL-89217fbf8b), 'उद्या भेटूया' (COL-49d899a92e), 'डॉक्टरांशी बोलू शकता' (COL-57c5f6e3e7). No automotive domain is in this corpus, so nothing here is evidence for car-related vocabulary.

**This corpus cannot teach (mr-IN):** Anything about CUSTOMER speech, customer register, dialect or code-mixing: the corpus only has corrected AGENT lines. · Automotive-domain terminology or phrasing: the nine domains are banking, real estate, home services, insurance, travel/hospitality, loans/credit, telecom/internet, healthcare, e-commerce. · Regional Marathi variation (Pune/Mumbai/Marathwada/Vidarbha, Konkani-influenced speech) or speaker age, caste or class register: the rows carry no dialect or speaker metadata. · Prosody, intonation, filler words, hesitations, back-channels ('हं', 'अच्छा', 'ठीक आहे') and turn-taking: the data are isolated text segments, not full dialogue turns; acknowledging and refusing behaviours are largely unobserved (closing has only 4 labelled entries, request_info only 3). · When a formal form is actually preferred: 515 of 536 entries are 'too_formal', so there are almost no examples of annotators accepting the original wording or of what is already natural. · Gender, honorific choice beyond 'तुम्ही' (e.g. 'आपण' for the customer, 'साहेब/मॅडम'), and politeness when refusing or delivering bad news. · Whether Latin or Devanagari script is preferred for a given loanword in the final deliverable: annotators use both (e.g. 'area' vs 'एरिया', 'sorry' vs 'सॉरी').

**Exactly what the author receives (rendered block):**
```
- Express actions as an English noun/verb plus a Marathi light verb (करा/करते/करू/होतो/झालं) instead of a Sanskritic Marathi verb phrase. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Verification and identity-check steps are stated as a plain need followed by a permission-seeking offer: 'तुमचं verification करावं लागेल' ... 'verification सुरू करू का?'. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Spoken Marathi contracts neuter/past forms: -णे/-ते/-ये endings become -णं/-तं, and 'झाली/झाले आहे' becomes 'झालंय/झालं आहे'; 'सोपे' becomes 'सोपं', 'वाटणे' becomes 'वाटणं', 'करत आहे' becomes 'करतेय'. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Requests for information use the short future/modal 'सांगाल का?' and offers use first-person '-ू का?', instead of the formal 'सांगू शकाल का / देऊ शकाल का / करू शकते का / शकेन'. e.g. «माहिती देण्याचा पूर्ण प्रयत्न करेन; तुम्ही मला त्या transact» → «मी तुम्हाला माहिती देण्याचा प्रयत्न करते; transaction ची dat»
- Domain and process nouns are said in English, while grammar, case markers, verbs of everyday action and connectives stay Marathi. 81% of corrected segments contain Latin script. e.g. «मला समजले; त्याबद्दल मी दिलगीर आहे; नोंदणीकृत मोबाईल नंबर सा» → «समजलं; त्याबद्दल sorry; तुमचं नाव किंवा registered mobile nu»
- Drop stiff politeness scaffolding but keep a polite, plural-'तुम्ही' tone. 'कृपया एक क्षण प्रतीक्षा करा' becomes 'एक मिनिट थांबा' / 'थोडं wait करा' / 'जरा थांबा'; 'मला ... जाणून घ्यायला आवडेल' becomes a direct question; 'मी नक्कीच मदत करण्याचा प्रयत्न करते' be e.g. «तुमची verification यशस्वी झाली आहे; transaction शी संबंधित d» → «तुमचं verification झालंय; त्या transaction चा dispute status»
- Replace Sanskritic/bureaucratic Marathi lexicon with everyday Marathi where a Marathi word is still wanted: तपशील to माहिती, याव्यतिरिक्त/याशिवाय to त्याशिवाय, उदाहरणार्थ to म्हणजे, कायमस्वरूपी to कायमचं, सर्वसाधारणपणे/सहसा to साधारणपणे/बहुतेक वेळा, गोपनीयतेसा e.g. «तपशील» → «माहिती»
- Spoken sentences are shorter and more direct than formal ones. e.g. «मला नेमक्या कोणत्या transaction बद्दल बोलायचे आहे ते समजून घ» → «कोणता transaction आहे ते आधी समजून घ्यायचं आहे; त्यामुळे मला»
- Apology and empathy: the Sanskritic apology words क्षमस्व / दिलगीर आहे / मला खेद आहे / कृपया मला माफ करा are replaced by 'sorry' (or 'सॉरी'), while the empathic clause itself stays in everyday Marathi. 'मला समजले' becomes 'समजलं / मला कळलं'. e.g. «क्षमस्व; मला तुमचे बोलणे पूर्णपणे समजले नाही; तुम्हाला नेमकी» → «sorry, मला नीट समजलं नाही; तुम्हाला काय help पाहिजे?»
- Closings and thanks: formal 'संपर्क साधल्याबद्दल धन्यवाद', 'भविष्यात काही मदत लागल्यास', 'तुमचा दिवस शुभ असो/शुभ जावो' become '[Brand] ला contact केल्याबद्दल thanks', 'पुढे काही help लागली तर नक्की सांगा/कळवा', 'तुमचा दिवस छान जावो'. e.g. «भविष्यात काही मदत लागल्यास; संपर्क साधल्याबद्दल; तुमचा दिवस » → «पुढे काही help लागली तर नक्की सांगा; ZenMart ला contact केल्»
```