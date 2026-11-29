# SYSTEM
Computational linguist. Output only JSON.

# USER
Below is evidence mined from Hindi native-annotator corrections of AGENT speech in customer-service role-play calls
(9 service domains, no automotive). Each row: what an LLM agent said (FORMAL) and what native annotators say people
actually say (SAID). Row ids like [COL-xxxx] are real; cite them.

Write reusable spoken-Hindi skills for writing natural AGENT speech, grounded ONLY in this evidence:
morphology and contractions, sentence construction, code-mixing and script, politeness/register/honorifics,
domain terminology, communicative functions (acknowledging, confirming, asking, clarifying, refusing, closing),
pragmatics, transitions, written-vs-spoken differences, and how these vary by domain.

Rules: every skill must cite >= 2 row ids that show it; give one counterexample or limit when the evidence shows one
(e.g. where English is NOT preferred, or where a formal form was kept); state confidence from the counts; do not
claim anything about CUSTOMER speech (this corpus has none); do not invent patterns not visible here; say explicitly
what this corpus cannot teach. Prefer 8-15 strong skills over many weak ones.

Corpus statistics: {"entries": 572, "aligned_segments": 768, "reasons": {"too_formal": 364, "bookish_literary": 160, "other": 47, "unspecified": 1}, "functions": {"general": 476, "confirm_verify": 35, "money_amount": 21, "time_schedule": 17, "explain_policy": 14, "process_steps": 13, "request_info": 5, "apology_empathy": 4, "greeting_self_intro": 2}, "domains": {"travel_hospitality": 129, "telecom_internet": 117, "banking": 85, "real_estate": 70, "home_services": 55, "insurance": 42, "loans_credit": 28, "e_commerce": 25, "healthcare": 21}, "colloquial_has_latin_share": 0.488, "light_verb_total": 37}

## light_verbs (pattern, count) with source rows
- confirm + कर  ×5
    [COL-07264e520b] (banking, too_formal, conf High) FORMAL: इसकी पुष्टि करना चाहेंगे? || SAID: क्या आप इसे confirm करेंगे? || WHY: Too formal
    [COL-0a5ac1ca6f] (home_services, too_formal, conf Medium) FORMAL: स्थिति की पुष्टि करने के लिए || SAID: status confirm करने के लिए || WHY: Too formal
    [COL-2cb57bf142] (real_estate, too_formal, conf High) FORMAL: ताकि मैं इसकी पुष्टि कर सकूँ || SAID: ताकि मैं इसे confirm कर दूँ || WHY: Too formal
- check + कर  ×4
    [COL-c546a688da] (home_services, too_formal, conf Medium) FORMAL: विज़िटिंग लागत, उपकरण की जाँच, समस्या का निदान, आवश्यक पुर्जे || SAID: visit charge, machine को check करना, problem पता करना / check करना, जरूरी parts || WHY: Too formal
    [COL-c546a688da] (home_services, too_formal, conf Medium) FORMAL: विज़िटिंग लागत, उपकरण की जाँच, समस्या का निदान, आवश्यक पुर्जे || SAID: visit charge, machine को check करना, problem पता करना / check करना, जरूरी parts || WHY: Too formal
    [COL-ecb7c45bb9] (real_estate, bookish_literary, conf High) FORMAL: जबकि मैं उपलब्धता की जाँच करती हूँ || SAID: मैं availability check कर रही हूँ। || WHY: Bookish/literary
- depend + कर  ×3
    [COL-63e990aa82] (banking, too_formal, conf High) FORMAL: निर्भर करता है || SAID: यह इस पर depend करता है || WHY: Too formal
    [COL-d0cecfd939] (real_estate, too_formal, conf High) FORMAL: कई कारकों पर निर्भर करती हैं, उपलब्ध विकल्प, तारीख तय करना || SAID: कई चीज़ों पर depend करती हैं, available options, date fix करना || WHY: Too formal
    [COL-ed4ca2b76d] (telecom_internet, bookish_literary, conf High) FORMAL: विज्ञापित स्पीड, वास्तविक स्पीड, कई कारकों पर निर्भर करती है, डिवाइस की क्षमताएँ || SAID: बताई गई speed / Advertised speed, असली speed / Actual speed, कई चीज़ों पर depend करती है / Depends on many things, डिवाइस कितना अच्छा है / Device capability || WHY: Bookish/literary
- request + कर  ×3
    [COL-18d3ffe37f] (banking, too_formal, conf Medium) FORMAL: भेजने का अनुरोध सबमिट कर देती हूँ || SAID: स्टेटमेंट भेजने की request कर देती हूँ || WHY: Too formal
    [COL-81f09c0197] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट का अनुरोध कर रही हूँ, भौतिक प्रतिलिपि, पंजीकृत पते || SAID: स्टेटमेंट के लिए request कर रही हूँ, physical copy, अकाउंट वाले address || WHY: Bookish/literary
    [COL-d1c9d9528d] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट भेजने का अनुरोध कर रही हूँ, आमतौर पर इसमें कुछ समय लग सकता है || SAID: statement भेजने की request कर रही हूँ, इसे आने में थोड़ा समय लग सकता है || WHY: Bookish/literary
- verify + हो  ×2
    [COL-14bef86a4f] (banking, bookish_literary, conf High) FORMAL: आपकी जानकारी सत्यापित हो गई है, वर्तमान शेष राशि, चालू खाता || SAID: आपकी details verify हो गई हैं, अभी का balance, current account || WHY: Bookish/literary
    [COL-7b564513b8] (telecom_internet, bookish_literary, conf High) FORMAL: जानकारी सत्यापित हो गई है || SAID: डिटेल्स verify हो गई हैं / Details are verified || WHY: Bookish/literary
- compare + कर  ×1
    [COL-7ab0c5fce2] (home_services, other, conf Medium) FORMAL: लागत की तुलना करना चाहते हैं, सही ढंग से और कुशलता से, बुनियादी प्लंबिंग संबंधी समस्याएँ, जटिल विद्युत या यांत्रिक समस्या || SAID: खर्च compare करना चाहते हैं, सही तरीके से, basic plumbing problems, complicated electrical या mechanical problem || WHY: Too technical
- service + दे  ×1
    [COL-27c96c3f2c] (home_services, too_formal, conf High) FORMAL: उस क्षेत्र में सेवाएँ प्रदान करते हैं || SAID: उस area में service देते हैं || WHY: Too formal
- follow + कर  ×1
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
- collect + कर  ×1
    [COL-5642d6e89b] (home_services, other, conf High) FORMAL: मकान मालिक से अनापत्ति प्रमाण पत्र, आवश्यक दस्तावेज़ों को इकट्ठा करने, समन्वय स्थापित करने || SAID: landlord से NOC, जरूरी documents collect करने, उनसे coordinate करने || WHY: Too technical
- coordinate + कर  ×1
    [COL-5642d6e89b] (home_services, other, conf High) FORMAL: मकान मालिक से अनापत्ति प्रमाण पत्र, आवश्यक दस्तावेज़ों को इकट्ठा करने, समन्वय स्थापित करने || SAID: landlord से NOC, जरूरी documents collect करने, उनसे coordinate करने || WHY: Too technical
- develop + हो  ×1
    [COL-1c2e57b80d] (real_estate, bookish_literary, conf High) FORMAL: तेज़ी से बढ़ते हुए क्षेत्र, पूरी तरह से सुसज्जित || SAID: तेज़ी से develop हो रहा area, fully equipped || WHY: Bookish/literary
- visit + कर  ×1
    [COL-c8a39178a3] (real_estate, too_formal, conf Medium) FORMAL: साइट विज़िट के लिए इच्छुक होते हैं || SAID: site visit करना चाहें || WHY: Too formal
- allotted + हो  ×1
    [COL-b47fad6cb9] (real_estate, too_formal, conf Medium) FORMAL: उनके अपने फ्लैट के साथ आवंटित होती है, अपनी खुद की आवंटित पार्किंग || SAID: उनके flat के साथ allotted होती है, अपनी allotted parking || WHY: Too formal
- booking + कर  ×1
    [COL-c55d4fa718] (real_estate, too_formal, conf Medium) FORMAL: बुकिंग के विकल्प दे सकते हैं || SAID: Booking कर सकते हैं || WHY: Too formal
- booking + हो  ×1
    [COL-96feccc9df] (real_estate, too_formal, conf Medium) FORMAL: सफलतापूर्वक बुक कर दी है || SAID: बुक कर दी है / booking हो गई है || CODE-MIXED: Contact information/number || WHY: Too formal
## suffix_changes (pattern, count) with source rows
- -∅ -> -ं  ×7
    [COL-14bef86a4f] (banking, bookish_literary, conf High) FORMAL: आपकी जानकारी सत्यापित हो गई है, वर्तमान शेष राशि, चालू खाता || SAID: आपकी details verify हो गई हैं, अभी का balance, current account || WHY: Bookish/literary
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
- -ा -> -ी  ×7
    [COL-c90acaaf37] (real_estate, too_formal, conf High) FORMAL: साइट विज़िट का अनुरोध, सिस्टम में लंबित दिख रहा है, || SAID: site visit की request / booking, system में pending दिख रही है || WHY: Too formal
    [COL-6da7b71928] (real_estate, bookish_literary, conf High) FORMAL: हमें … का अनुरोध मिला था || SAID: हमें … की request मिली थी || WHY: Bookish/literary
    [COL-bd88d71d42] (telecom_internet, bookish_literary, conf Medium) FORMAL: कोई अनुरोध नहीं दिख रहा है, ग्राहक सेवा प्रतिनिधि || SAID: कोई रिक्वेस्ट नहीं दिख रही है, कस्टमर केयर वाले / कस्टमर केयर एजेंट || WHY: Bookish/literary
- -की -> -े  ×4
    [COL-07264e520b] (banking, too_formal, conf High) FORMAL: इसकी पुष्टि करना चाहेंगे? || SAID: क्या आप इसे confirm करेंगे? || WHY: Too formal
    [COL-f128aa1574] (home_services, bookish_literary, conf High) FORMAL: इसकी समीक्षा करेगी || SAID: इसे चेक करेगी। || WHY: Bookish/literary
    [COL-199697077d] (home_services, bookish_literary, conf Medium) FORMAL: इसकी समीक्षा करेगी, इसके अतिरिक्त || SAID: इसे चेक करना, और || WHY: Bookish/literary
- -ं -> -∅  ×4
    [COL-f292f66880] (e_commerce, too_formal, conf Medium) FORMAL: क्या आप सुनिश्चित हैं || SAID: क्या आपको पक्का पता है? || WHY: Too formal
    [COL-faf826b769] (real_estate, too_formal, conf Medium) FORMAL: किस वजह से दिलचस्पी नहीं ले रहे हैं || SAID: अभी interest क्यों नहीं है || WHY: Too formal
    [COL-1ba7d4d8da] (real_estate, bookish_literary, conf High) FORMAL: उत्सुक हैं, बेझिझक पूछें || SAID: इंतज़ार है / looking forward to, आप पूछ सकते हैं || WHY: Bookish/literary
- -ा -> -े  ×4
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
    [COL-b39bc33c3a] (telecom_internet, too_formal, conf High) FORMAL: शुल्क देना पड़ सकता है || SAID: पैसे देने पड़ सकते हैं / May have to pay || WHY: Too formal
- -ने -> -∅  ×3
    [COL-678ebcb77a] (home_services, bookish_literary, conf Medium) FORMAL: विशेष ज्ञान और उपकरण, सभी प्रकार की ... समस्याओं को ठीक करने में सक्षम न हो || SAID: special knowledge और tools, हर problem ठीक नहीं कर पाए || WHY: Bookish/literary
    [COL-1d46344afc] (home_services, too_formal, conf High) FORMAL: मरम्मत करने में सक्षम न हो, प्रशिक्षित तकनीशियन || SAID: repair नहीं कर पाए, trained technician || WHY: Too formal
    [COL-65beaa8cb7] (home_services, too_formal, conf Medium) FORMAL: प्राप्त करने का प्रयास कर रहा हूँ || SAID: जानकारी निकालने की कोशिश कर रहा हूँ || WHY: Too formal
- -में -> -े  ×2
    [COL-d1c9d9528d] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट भेजने का अनुरोध कर रही हूँ, आमतौर पर इसमें कुछ समय लग सकता है || SAID: statement भेजने की request कर रही हूँ, इसे आने में थोड़ा समय लग सकता है || WHY: Bookish/literary
    [COL-7ced599387] (home_services, bookish_literary, conf High) FORMAL: गलत दर्ज हुई है, इसमें सुधार करवाना चाहते हैं || SAID: गलत लिखी गई है।, इसे ठीक कराना चाहते हैं। || WHY: Bookish/literary
- -∅ -> -को  ×2
    [COL-f292f66880] (e_commerce, too_formal, conf Medium) FORMAL: क्या आप सुनिश्चित हैं || SAID: क्या आपको पक्का पता है? || WHY: Too formal
    [COL-2fc5c7c6ee] (healthcare, bookish_literary, conf High) FORMAL: आप उलझन में हैं, उपचार, प्रशासनिक सहायता || SAID: आपको समझ नहीं आ रहा, इलाज, बुकिंग में मदद || WHY: Bookish / literary
- -ी -> -ो  ×2
    [COL-27caa56221] (healthcare, bookish_literary, conf High) FORMAL: आपकी सुविधा पर निर्भर करता है || SAID: जैसा आपको ठीक लगे || CODE-MIXED: As per your convenience || WHY: Bookish / literary
    [COL-3c492d37f4] (telecom_internet, too_formal, conf High) FORMAL: वैधता, आपकी रुचि है || SAID: कितने दिनों तक चलेगा / How long it lasts, आपको पसंद है / You're interested in || WHY: Too formal
- -ें -> -∅  ×2
    [COL-46320efa42] (healthcare, too_formal, conf High) FORMAL: सुनिश्चित करें || SAID: पक्का कर लें || CODE-MIXED: Technician || WHY: Too formal
    [COL-1ba7d4d8da] (real_estate, bookish_literary, conf High) FORMAL: उत्सुक हैं, बेझिझक पूछें || SAID: इंतज़ार है / looking forward to, आप पूछ सकते हैं || WHY: Bookish/literary
- -क्रिया -> -ोसेस  ×2
    [COL-fd9b2092af] (insurance, too_formal, conf High) FORMAL: आवेदन प्रक्रिया || SAID: अप्लाई करने का प्रोसेस || WHY: Too formal
    [COL-35cd6bfeba] (insurance, too_formal, conf Medium) FORMAL: क्या प्रक्रिया रहेगी || SAID: इसका प्रोसेस क्या होगा? || CODE-MIXED: What is the process? || WHY: Too formal
- -े -> -ा  ×2
    [COL-5ca49fe7db] (loans_credit, too_formal, conf Medium) FORMAL: एप्लीकेशन के अगले चरण || SAID: फॉर्म का अगला स्टेप || CODE-MIXED: Towards approval || WHY: Too formal
    [COL-6c642721d4] (travel_hospitality, bookish_literary, conf High) FORMAL: आपके धैर्य के लिए धन्यवाद, आपके मामले की जाँच की है, मुद्दे को हल करने के लिए || SAID: Wait करने के लिए thanks।, आपका case check किया है, Problem solve करने के लिए || WHY: Bookish/literary
- -ों -> -े  ×2
    [COL-ad6a136bdc] (travel_hospitality, too_formal, conf Medium) FORMAL: दो कमरों की उपलब्धता || SAID: दो कमरे खाली हैं या नहीं || WHY: Too formal
    [COL-4583087c7d] (travel_hospitality, bookish_literary, conf Medium) FORMAL: प्रति कमरे वयस्कों और बच्चों की संख्या || SAID: हर कमरे में कितने बड़े और कितने बच्चे होंगे || WHY: Bookish/literary
- -े -> -से  ×1
    [COL-723745681e] (banking, too_formal, conf High) FORMAL: वर्तमान बैलेंस, इसे दर्शाता है || SAID: अभी का balance, इससे पता चलता है || WHY: Too formal
- -ना -> -ेंगे  ×1
    [COL-07264e520b] (banking, too_formal, conf High) FORMAL: इसकी पुष्टि करना चाहेंगे? || SAID: क्या आप इसे confirm करेंगे? || WHY: Too formal
## native_swaps (pattern, count) with source rows
- बेझिझक -> खुलकर  ×1
    [COL-59859981f7] (e_commerce, other, conf Medium) FORMAL: बेझिझक || SAID: खुलकर || WHY: Too technical
- उपचार -> इलाज  ×1
    [COL-2fc5c7c6ee] (healthcare, bookish_literary, conf High) FORMAL: आप उलझन में हैं, उपचार, प्रशासनिक सहायता || SAID: आपको समझ नहीं आ रहा, इलाज, बुकिंग में मदद || WHY: Bookish / literary
- त्रुटि -> गलती  ×1
    [COL-8f750196a0] (home_services, other, conf High) FORMAL: त्रुटि || SAID: गलती || WHY: Too technical
- अनुरोध -> रिक्वेस्ट  ×1
    [COL-758c03378f] (home_services, bookish_literary, conf Medium) FORMAL: अनुरोध || SAID: रिक्वेस्ट || WHY: Bookish/literary
- आय -> कमाई  ×1
    [COL-db2aa2153d] (loans_credit, other, conf High) FORMAL: आय, आयु, बुनियादी आवश्यकताएं, || SAID: कमाई, उम्र, कुछ जरूरी चीजें || WHY: Too technical
- आयु -> उम्र  ×1
    [COL-db2aa2153d] (loans_credit, other, conf High) FORMAL: आय, आयु, बुनियादी आवश्यकताएं, || SAID: कमाई, उम्र, कुछ जरूरी चीजें || WHY: Too technical
- चूंकि -> क्योंकि  ×1
    [COL-a7fc5ea7a4] (loans_credit, too_formal, conf High) FORMAL: चूंकि, चुकाने की अवधि || SAID: क्योंकि, लोन चुकाने का समय || WHY: Too formal
- हालांकि -> लेकिन  ×1
    [COL-f2d92aa4db] (real_estate, bookish_literary, conf Medium) FORMAL: आपकी सहायता करने में प्रसन्न हूँ, हालांकि, इस समय सीमा के भीतर || SAID: आपकी मदद करके खुशी होगी, लेकिन, इन timings में || WHY: Bookish/literary
- सत्यापन -> चेकिंग  ×1
    [COL-fc3c5bad9c] (telecom_internet, bookish_literary, conf High) FORMAL: सत्यापन || SAID: चेकिंग || WHY: Bookish/literary
- ज्ञात -> पता  ×1
    [COL-01d593cd10] (telecom_internet, bookish_literary, conf Medium) FORMAL: ज्ञात, चूंकि || SAID: पता, Because || WHY: Bookish/literary
- पर्याप्त -> काफी  ×1
    [COL-e380897099] (telecom_internet, too_formal, conf High) FORMAL: पर्याप्त || SAID: काफी || WHY: Too formal
- प्राथमिकताएँ -> पसंद  ×1
    [COL-06ad1159f0] (travel_hospitality, bookish_literary, conf High) FORMAL: तलाश कर रहा हूँ, प्राथमिकताएँ || SAID: ढूँढ रहा हूँ, पसंद || WHY: Bookish/literary
- चूँकि -> क्योंकि  ×1
    [COL-7c67beb16c] (travel_hospitality, bookish_literary, conf High) FORMAL: चूँकि || SAID: क्योंकि || WHY: Bookish/literary
## code_mixing (pattern, count) with source rows
- आमतौर पर -> usually  ×4
    [COL-075e23af6d] (real_estate, too_formal, conf Medium) FORMAL: आमतौर पर || SAID: Usually || WHY: Too formal
    [COL-337a8789b7] (real_estate, bookish_literary, conf High) FORMAL: आमतौर पर, || SAID: Usually || WHY: Bookish/literary
    [COL-da892abfc5] (telecom_internet, too_formal, conf Medium) FORMAL: ज़रूरी उपकरण, आमतौर पर, || SAID: Required equipment, Usually || WHY: Too formal
- न्यूनतम राशि -> minimum amount  ×2
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
    [COL-3bb1a72cad] (banking, too_formal, conf Medium) FORMAL: न्यूनतम राशि, इन आवश्यकताओं के बारे में || SAID: minimum amount, about these requirements || WHY: Too formal
- चालू खाता -> current account  ×2
    [COL-9b0bac4aa5] (banking, too_formal, conf High) FORMAL: चालू खाता, व्यावसायिक उपयोग || SAID: Current Account, For business || WHY: Too formal
    [COL-14bef86a4f] (banking, bookish_literary, conf High) FORMAL: आपकी जानकारी सत्यापित हो गई है, वर्तमान शेष राशि, चालू खाता || SAID: आपकी details verify हो गई हैं, अभी का balance, current account || WHY: Bookish/literary
- सक्रिय -> active  ×2
    [COL-16a8fdeae8] (banking, too_formal, conf Medium) FORMAL: सक्रिय || SAID: अभी की / चालू / active || WHY: Too formal
    [COL-92a6d7537b] (telecom_internet, too_formal, conf Medium) FORMAL: सक्रिय || SAID: Active || WHY: Too formal
- पहचान प्रमाण -> id proof  ×2
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
    [COL-9da4727fcc] (telecom_internet, too_formal, conf High) FORMAL: उपलब्ध हैं, पहचान प्रमाण, पते का प्रमाण || SAID: मिलते हैं / Available, ID proof, Address proof || WHY: Too formal
- पते का प्रमाण -> address proof  ×2
    [COL-2e5924bf5d] (home_services, other, conf High) FORMAL: आमतौर पर कुछ दस्तावेज़ों की आवश्यकता होती है, एक प्रक्रिया का पालन करना होता है, पहचान प्रमाण, पते का प्रमाण || SAID: कुछ documents चाहिए होते हैं, कुछ steps follow करने होते हैं, ID proof, address proof || WHY: Too technical
    [COL-9da4727fcc] (telecom_internet, too_formal, conf High) FORMAL: उपलब्ध हैं, पहचान प्रमाण, पते का प्रमाण || SAID: मिलते हैं / Available, ID proof, Address proof || WHY: Too formal
- अतिरिक्त लाभ -> extra benefits  ×2
    [COL-7c338ec541] (telecom_internet, too_formal, conf High) FORMAL: भरपूर डेटा, अतिरिक्त लाभ, सुझा सकूँ || SAID: काफी डेटा / Plenty of data, एक्स्ट्रा फायदे / Extra benefits, सबसे अच्छा / Best || WHY: Too formal
    [COL-52b96b089a] (telecom_internet, too_formal, conf High) FORMAL: अतिरिक्त लाभ || SAID: एक्स्ट्रा फायदे / Extra benefits || WHY: Too formal
- सफलतापूर्वक -> successfully  ×2
    [COL-f45e6dae25] (telecom_internet, bookish_literary, conf Medium) FORMAL: सफलतापूर्वक, प्राप्त होगी, समीक्षा करेगी || SAID: Successfully, Will receive, Will review || WHY: Bookish/literary
    [COL-96670c692e] (telecom_internet, bookish_literary, conf High) FORMAL: अनुरोध, सफलतापूर्वक || SAID: Request, Successfully || WHY: Bookish/literary
- राशि -> money amount  ×1
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
- ख़ास तौर पर -> mainly usually  ×1
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
- नियमित रूप से -> regularly every month  ×1
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
- रियायतें -> lower charges free  ×1
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
- की तुलना में -> compared to  ×1
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
- शुल्क -> fee charge  ×1
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
- औसत -> average  ×1
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
## dropped_words (pattern, count) with source rows
- की  ×46
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
    [COL-ae94bea2ce] (banking, other, conf High) FORMAL: आवेदन की समीक्षा, संदर्भ नंबर || SAID: Checking your application, Reference number || WHY: Office/legal style
    [COL-3bad836d73] (banking, too_formal, conf High) FORMAL: प्रति दिन की सीमा || SAID: daily limit || WHY: Too formal
- के  ×44
    [COL-87a0fc2378] (banking, too_formal, conf High) FORMAL: दो दिनों के भीतर || SAID: Within two days / In two days || WHY: Too formal
    [COL-56c22ec745] (banking, too_formal, conf High) FORMAL: प्रतिबंध, रोज़मर्रा के व्यक्तिगत खर्च, नियमित रूप || SAID: Limits, Daily personal expenses, Regularly || WHY: Too formal
    [COL-3bb1a72cad] (banking, too_formal, conf Medium) FORMAL: न्यूनतम राशि, इन आवश्यकताओं के बारे में || SAID: minimum amount, about these requirements || WHY: Too formal
- का  ×28
    [COL-18d3ffe37f] (banking, too_formal, conf Medium) FORMAL: भेजने का अनुरोध सबमिट कर देती हूँ || SAID: स्टेटमेंट भेजने की request कर देती हूँ || WHY: Too formal
    [COL-81f09c0197] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट का अनुरोध कर रही हूँ, भौतिक प्रतिलिपि, पंजीकृत पते || SAID: स्टेटमेंट के लिए request कर रही हूँ, physical copy, अकाउंट वाले address || WHY: Bookish/literary
    [COL-d1c9d9528d] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट भेजने का अनुरोध कर रही हूँ, आमतौर पर इसमें कुछ समय लग सकता है || SAID: statement भेजने की request कर रही हूँ, इसे आने में थोड़ा समय लग सकता है || WHY: Bookish/literary
- से  ×25
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
    [COL-6a48a93200] (banking, too_formal, conf High) FORMAL: सुरक्षा कारणों से, पहचान सत्यापित करनी होगी, पंजीकृत मोबाइल नंबर || SAID: for security reasons, need to verify your identity, mobile number registered with the account || WHY: Too formal
    [COL-d627dbf1d4] (banking, too_formal, conf High) FORMAL: जांचना चाहिए, ग्राहक सहायता से संपर्क करना होगा || SAID: चेक करना चाहिए, need to contact customer support || WHY: Too formal
- अनुरोध  ×24
    [COL-18d3ffe37f] (banking, too_formal, conf Medium) FORMAL: भेजने का अनुरोध सबमिट कर देती हूँ || SAID: स्टेटमेंट भेजने की request कर देती हूँ || WHY: Too formal
    [COL-81f09c0197] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट का अनुरोध कर रही हूँ, भौतिक प्रतिलिपि, पंजीकृत पते || SAID: स्टेटमेंट के लिए request कर रही हूँ, physical copy, अकाउंट वाले address || WHY: Bookish/literary
    [COL-d1c9d9528d] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट भेजने का अनुरोध कर रही हूँ, आमतौर पर इसमें कुछ समय लग सकता है || SAID: statement भेजने की request कर रही हूँ, इसे आने में थोड़ा समय लग सकता है || WHY: Bookish/literary
- में  ×23
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
    [COL-3bb1a72cad] (banking, too_formal, conf Medium) FORMAL: न्यूनतम राशि, इन आवश्यकताओं के बारे में || SAID: minimum amount, about these requirements || WHY: Too formal
    [COL-82c45c823e] (banking, too_formal, conf Medium) FORMAL: इस मामले में || SAID: in this case || WHY: Too formal
- कर  ×20
    [COL-1ce20fdc06] (banking, too_formal, conf High) FORMAL: जाँच कर लें || SAID: check || WHY: Too formal
    [COL-b682f4be75] (banking, too_formal, conf Medium) FORMAL: विस्तार से जाँच कर सकती हूँ || SAID: investigate in detail || WHY: Too formal
    [COL-62a9b3923c] (e_commerce, bookish_literary, conf Medium) FORMAL: डिस्काउंट की तलाश कर रहे हैं || SAID: कौन सा डिस्काउंट चाहते हैं || WHY: Bookish / literary
- है  ×19
    [COL-20f29421ec] (banking, other, conf High) FORMAL: अपने ग्राहक को जानें, सत्यापन, सत्यापन शामिल है, निर्देश प्राप्त हुए || SAID: know your customer, Verification, We need to check, Got instructions || CODE-MIXED: KYC || WHY: Too technical
    [COL-2668c277d1] (banking, bookish_literary, conf High) FORMAL: सफलतापूर्वक सत्यापित हो गई है || SAID: has been verified || WHY: Bookish/literary
    [COL-763e082e9c] (banking, too_formal, conf Medium) FORMAL: जिस राशि का भुगतान करना है || SAID: amount to be paid || WHY: Too formal
- विकल्प  ×18
    [COL-736dfb0a04] (banking, too_formal, conf High) FORMAL: विकल्प, सटीक || SAID: choices, Exact / Specific || WHY: Too formal
    [COL-fcec93d52a] (banking, too_formal, conf High) FORMAL: ईमेल का विकल्प चुनना चाहेंगे? || SAID: would you like to choose email? || WHY: Too formal
    [COL-791f77730d] (banking, too_formal, conf Medium) FORMAL: विकल्प मिलेगा || SAID: option will appear || WHY: Too formal
- सक्रिय  ×18
    [COL-16a8fdeae8] (banking, too_formal, conf Medium) FORMAL: सक्रिय || SAID: अभी की / चालू / active || WHY: Too formal
    [COL-fe3157514f] (home_services, too_formal, conf Medium) FORMAL: अभी तक सक्रिय नहीं हुआ है, अपेक्षित तिथि || SAID: अभी active नहीं हुआ है, कब तक होगा / expected date || WHY: Too formal
    [COL-3259c5a9ba] (home_services, too_formal, conf Medium) FORMAL: सक्रिय खाता || SAID: चालू अकाउंट || WHY: Too formal
- अतिरिक्त  ×18
    [COL-56e6b45713] (e_commerce, too_formal, conf Medium) FORMAL: अतिरिक्त चार्जेस || SAID: Extra money || WHY: Too formal
    [COL-9184e6baf2] (home_services, bookish_literary, conf High) FORMAL: आवश्यक सामग्री, इसके अतिरिक्त || SAID: जरूरी सामान / material, इसके अलावा || WHY: Bookish/literary
    [COL-199697077d] (home_services, bookish_literary, conf Medium) FORMAL: इसकी समीक्षा करेगी, इसके अतिरिक्त || SAID: इसे चेक करना, और || WHY: Bookish/literary
- पर  ×16
    [COL-0db793125f] (banking, other, conf High) FORMAL: राशि, ख़ास तौर पर , नियमित रूप से, न्यूनतम राशि, रियायतें || SAID: Money / amount, Mainly / Usually, Regularly / Every month, Minimum amount, Lower charges / Free services || WHY: Too technical
    [COL-d1c9d9528d] (banking, bookish_literary, conf High) FORMAL: स्टेटमेंट भेजने का अनुरोध कर रही हूँ, आमतौर पर इसमें कुछ समय लग सकता है || SAID: statement भेजने की request कर रही हूँ, इसे आने में थोड़ा समय लग सकता है || WHY: Bookish/literary
    [COL-2de7a149e7] (e_commerce, bookish_literary, conf High) FORMAL: प्रगति पर है || SAID: काम चल रहा है || WHY: Bookish / literary
- करना  ×16
    [COL-d627dbf1d4] (banking, too_formal, conf High) FORMAL: जांचना चाहिए, ग्राहक सहायता से संपर्क करना होगा || SAID: चेक करना चाहिए, need to contact customer support || WHY: Too formal
    [COL-763e082e9c] (banking, too_formal, conf Medium) FORMAL: जिस राशि का भुगतान करना है || SAID: amount to be paid || WHY: Too formal
    [COL-b6321448a5] (banking, too_formal, conf Medium) FORMAL: शिकायत दर्ज करना || SAID: Report / File a complaint || WHY: Too formal
- पुष्टि  ×15
    [COL-07264e520b] (banking, too_formal, conf High) FORMAL: इसकी पुष्टि करना चाहेंगे? || SAID: क्या आप इसे confirm करेंगे? || WHY: Too formal
    [COL-0a5ac1ca6f] (home_services, too_formal, conf Medium) FORMAL: स्थिति की पुष्टि करने के लिए || SAID: status confirm करने के लिए || WHY: Too formal
    [COL-44650cd242] (real_estate, bookish_literary, conf High) FORMAL: सफलतापूर्वक बुक कर दी गई है, पुष्टि का एक SMS || SAID: बुक हो गई है / मैंने book कर दी है, एक confirmation SMS || WHY: Bookish/literary
- शुल्क  ×14
    [COL-e055d17a8d] (banking, other, conf High) FORMAL: की तुलना में, शुल्क, औसत || SAID: Compared to, Fee / Charge, Average || WHY: Too technical
    [COL-c0c76c4f03] (banking, too_formal, conf High) FORMAL: न्यूनतम या अधिकतम राशि, मामूली शुल्क || SAID: कम या ज्यादा से ज्यादा रकम , small fee || WHY: Too formal
    [COL-f70b614e0e] (banking, too_formal, conf Medium) FORMAL: वार्षिक रखरखाव शुल्क || SAID: Annual maintenance charge || WHY: Too formal

## Random sample of rows (for patterns the miner cannot see: pragmatics, transitions, closings)
[COL-52b96b089a] (telecom_internet, too_formal, conf High) FORMAL: अतिरिक्त लाभ || SAID: एक्स्ट्रा फायदे / Extra benefits || WHY: Too formal
[COL-66e6b18747] (home_services, too_formal, conf High) FORMAL: मासिक खपत || SAID: महीने भर की खपत || WHY: Too formal
[COL-da892abfc5] (telecom_internet, too_formal, conf Medium) FORMAL: ज़रूरी उपकरण, आमतौर पर, || SAID: Required equipment, Usually || WHY: Too formal
[COL-3675ec48c8] (banking, too_formal, conf High) FORMAL: सत्यापन विधि, वैकल्पिक || SAID: verification method, दूसरा / another || WHY: Too formal
[COL-f0ecbbaaba] (banking, bookish_literary, conf Medium) FORMAL: न्यूनतम मासिक शेष राशि || SAID: Minimum monthly balance || WHY: Bookish/literary
[COL-9e1462fb0c] (travel_hospitality, other, conf High) FORMAL: व्यावसायिक दिन || SAID: Working days। / काम वाले दिन। || WHY: Too technical
[COL-fc07d34015] (e_commerce, too_formal, conf Medium) FORMAL: मँगवाते हैं || SAID: ऑर्डर करते हैं || WHY: Too formal
[COL-54335a812e] (telecom_internet, too_formal, conf Medium) FORMAL: समस्या निवारण चरण || SAID: समस्या ठीक करने के तरीके || WHY: Too formal
[COL-c2d323cc59] (banking, too_formal, conf Medium) FORMAL: कार्ड प्रबंधन, अधिक सुविधाजनक || SAID: Card management, More convenient || CODE-MIXED: Card management / Card settings, Net banking, OTP || WHY: Too formal
[COL-e29ea11200] (travel_hospitality, too_formal, conf Medium) FORMAL: कुछ मामलों में || SAID: कभी-कभी || WHY: Too formal
[COL-35cd6bfeba] (insurance, too_formal, conf Medium) FORMAL: क्या प्रक्रिया रहेगी || SAID: इसका प्रोसेस क्या होगा? || CODE-MIXED: What is the process? || WHY: Too formal
[COL-3bb1a72cad] (banking, too_formal, conf Medium) FORMAL: न्यूनतम राशि, इन आवश्यकताओं के बारे में || SAID: minimum amount, about these requirements || WHY: Too formal
[COL-80983ee71c] (e_commerce, too_formal, conf Medium) FORMAL: वाकई में || SAID: सच में || CODE-MIXED: App || WHY: Too formal
[COL-174b5c7807] (travel_hospitality, too_formal, conf High) FORMAL: तलाश कर रहे हैं || SAID: ढूँढ रहे हैं || WHY: Too formal
[COL-017a9b75f1] (telecom_internet, too_formal, conf Medium) FORMAL: सक्रिय करने की प्रक्रिया शुरू की थी, || SAID: Started the activation process || WHY: Too formal
[COL-5ea8346fa3] (banking, bookish_literary, conf High) FORMAL: प्राप्त करती हूँ, || SAID: निकालती हूँ, चेक करती हूँ || WHY: Bookish/literary
[COL-0625b0e98b] (loans_credit, too_formal, conf High) FORMAL: समीक्षा के चरण में, || SAID: Under review || WHY: Too formal
[COL-b85ea77534] (e_commerce, too_formal, conf Medium) FORMAL: तुरंत || SAID: फटाफट / फ़ौरन || WHY: Too formal
[COL-6c642721d4] (travel_hospitality, bookish_literary, conf High) FORMAL: आपके धैर्य के लिए धन्यवाद, आपके मामले की जाँच की है, मुद्दे को हल करने के लिए || SAID: Wait करने के लिए thanks।, आपका case check किया है, Problem solve करने के लिए || WHY: Bookish/literary
[COL-76281d9c5a] (telecom_internet, too_formal, conf High) FORMAL: संसाधित करना, || SAID: समझना / उस पर काम करना || WHY: Too formal
[COL-d6a1068afb] (banking, too_formal, conf Medium) FORMAL: रिप्लेसमेंट की प्रक्रिया || SAID: Replacement procedure || CODE-MIXED: Registered address पर, Will be sent / Dispatch कर देंगे || WHY: Too formal
[COL-feaa798014] (healthcare, too_formal, conf Medium) FORMAL: विकल्प || SAID: कौन-कौन से पैकेज हैं || CODE-MIXED: Cholesterol test || WHY: Too formal
[COL-6930884292] (loans_credit, too_formal, conf High) FORMAL: पात्रता || SAID: Eligibility || WHY: Too formal
[COL-a6b5a6b4ff] (banking, too_formal, conf Medium) FORMAL: संभवतः, विशेषज्ञ एजेंट || SAID: Possibly / Perhaps, Specialist agent || CODE-MIXED: Our system, Specialist agent || WHY: Too formal
[COL-776449200f] (telecom_internet, too_formal, conf Medium) FORMAL: आपात स्थिति || SAID: Emergency || WHY: Too formal
[COL-9a276d9f89] (banking, bookish_literary, conf High) FORMAL: उल्लेख कर रहे हैं || SAID: बात कर रहे हैं / are referring to || WHY: Bookish/literary
[COL-ae40bc49c2] (insurance, too_formal, conf Medium) FORMAL: प्राप्त हो चुका है || SAID: मिल गया है || WHY: Too formal
[COL-82c45c823e] (banking, too_formal, conf Medium) FORMAL: इस मामले में || SAID: in this case || WHY: Too formal
[COL-f1b14d352f] (travel_hospitality, bookish_literary, conf Medium) FORMAL: खाते को सुरक्षित रूप से सत्यापित करना, जुड़ा ईमेल पता || SAID: अपना अकाउंट वेरिफाई करना, Email linked to your account || WHY: Bookish/literary
[COL-c546a688da] (home_services, too_formal, conf Medium) FORMAL: विज़िटिंग लागत, उपकरण की जाँच, समस्या का निदान, आवश्यक पुर्जे || SAID: visit charge, machine को check करना, problem पता करना / check करना, जरूरी parts || WHY: Too formal
[COL-5b1f1d7b06] (real_estate, too_formal, conf High) FORMAL: आभारी हैं || SAID: धन्यवाद / बहुत thanks || WHY: Too formal
[COL-15a59b743c] (telecom_internet, bookish_literary, conf High) FORMAL: आपको आश्वस्त करना चाहता हूँ || SAID: I want to reassure you || WHY: Bookish/literary
[COL-0a5ac1ca6f] (home_services, too_formal, conf Medium) FORMAL: स्थिति की पुष्टि करने के लिए || SAID: status confirm करने के लिए || WHY: Too formal
[COL-948c616269] (travel_hospitality, bookish_literary, conf Medium) FORMAL: चार्ज विवाद उठाना || SAID: Payment dispute raise करना || WHY: Bookish/literary
[COL-b5dcd2a59b] (healthcare, too_formal, conf High) FORMAL: उपलब्धता || SAID: समय मिलना || WHY: Too formal
[COL-59ae0f2070] (real_estate, too_formal, conf Medium) FORMAL: रुचि रखते हैं || SAID: पसंद है || WHY: Too formal
[COL-c46db9b94b] (insurance, too_formal, conf Medium) FORMAL: शामिल हैं || SAID: उसमें दिए गए हैं || WHY: Too formal
[COL-0c48591042] (e_commerce, too_formal, conf Medium) FORMAL: शिकायत की जांच करने के बाद || SAID: शिकायत चेक करने के बाद || WHY: Too formal
[COL-e4444332eb] (insurance, too_formal, conf High) FORMAL: व्यक्तिगत || SAID: खुद का || CODE-MIXED: Quotation / Quote || WHY: Too formal
[COL-f45e6dae25] (telecom_internet, bookish_literary, conf Medium) FORMAL: सफलतापूर्वक, प्राप्त होगी, समीक्षा करेगी || SAID: Successfully, Will receive, Will review || WHY: Bookish/literary
[COL-fbbe5e89b4] (e_commerce, too_formal, conf Medium) FORMAL: कार्ट में मौजूद सामान || SAID: कार्ट का सामान || WHY: Too formal
[COL-09ad5c8bd3] (travel_hospitality, bookish_literary, conf High) FORMAL: क्या प्रतिक्रिया मिली है || SAID: उनका क्या response आया || WHY: Bookish/literary
[COL-6296020131] (banking, too_formal, conf Medium) FORMAL: समझाऊँगी || SAID: I will explain || CODE-MIXED: New card issue करना || WHY: Too formal
[COL-4b3f53c167] (banking, too_formal, conf Medium) FORMAL: छपा होता है || SAID: Is printed || CODE-MIXED: Account details || WHY: Too formal
[COL-e392625d4a] (insurance, too_formal, conf Medium) FORMAL: जाँचने के लिए || SAID: To check || WHY: Too formal
[COL-1014ca3b11] (travel_hospitality, too_formal, conf Medium) FORMAL: अतिरिक्त बेड || SAID: एक एक्स्ट्रा बेड / एक और बेड || WHY: Too formal
[COL-3eb3e5fe77] (travel_hospitality, too_formal, conf Medium) FORMAL: मौजूदा || SAID: आपकी अभी वाली || WHY: Too formal
[COL-063d4facb6] (telecom_internet, bookish_literary, conf High) FORMAL: नंबर पर सक्रिय सदस्यता, अधिकृत उपयोगकर्ता || SAID: नंबर पर चालू सेवा, Authorized user || WHY: Bookish/literary
[COL-995a0760a6] (real_estate, bookish_literary, conf High) FORMAL: सटीक स्थान, के निकट स्थित || SAID: Actual location / सही जगह, Close to / पास में || WHY: Bookish/literary
[COL-9272b94508] (travel_hospitality, too_formal, conf Medium) FORMAL: कोई उपलब्धता नहीं दिखा रहा है || SAID: कोई कमरा खाली नहीं है || WHY: Too formal
[COL-0b41de4602] (travel_hospitality, bookish_literary, conf Medium) FORMAL: अतिरिक्त शुल्क || SAID: एक्स्ट्रा पैसे || WHY: Bookish/literary
[COL-b22f280852] (telecom_internet, too_formal, conf Medium) FORMAL: योजना बदलने, मौजूदा प्लान || SAID: प्लान बदलने, अभी वाला प्लान || WHY: Too formal
[COL-337a8789b7] (real_estate, bookish_literary, conf High) FORMAL: आमतौर पर, || SAID: Usually || WHY: Bookish/literary
[COL-2270be0410] (loans_credit, too_formal, conf High) FORMAL: सामान्य तौर पर || SAID: Normally || CODE-MIXED: Processing charge || WHY: Too formal
[COL-5b6267058c] (home_services, too_formal, conf Medium) FORMAL: आपके अनुरोध की जानकारी के अनुसार || SAID: As per your request || CODE-MIXED: In progress / Being processed || WHY: Too formal
[COL-ccc4113840] (loans_credit, too_formal, conf High) FORMAL: सरकारी शुल्क || SAID: सरकार द्वारा लिया जाने वाला शुल्क || CODE-MIXED: One-time charge, Stamp duty || WHY: Too formal
[COL-29219d1702] (banking, too_formal, conf Medium) FORMAL: इसके कुछ परिणाम हो सकते हैं || SAID: इसके कुछ असर हो सकते हैं || WHY: Too formal
[COL-d14f887539] (real_estate, bookish_literary, conf High) FORMAL: सफलतापूर्वक बुक कर दी है, इसकी पुष्टि का एक संदेश || SAID: बुक कर दी है, confirmation message || WHY: Bookish/literary
[COL-0a8a4fd037] (travel_hospitality, too_formal, conf Medium) FORMAL: निश्चित तारीख || SAID: पक्की तारीख / किस तारीख को || WHY: Too formal
[COL-9e1a549de7] (travel_hospitality, too_formal, conf Medium) FORMAL: के माध्यम से, जिस होटल में ठहरने वाले हैं || SAID: से / पर, आप किस होटल में रुकने वाले हैं || WHY: Too formal

Output ONLY JSON: {"language": "hi-IN", "skills": [{"id": "HI-S1", "area": "morphology|sentence|code_mixing|register|terminology|function|pragmatics|transition|written_vs_spoken|domain_variation",
"principle": "...", "how_to_apply": "...", "evidence": ["COL-..."], "example_formal": "...", "example_spoken": "...",
"counterexample_or_limit": "...", "support_count": n, "confidence": "high|medium|low"}],
"cannot_learn_from_this_corpus": ["..."], "data_quality_notes": ["..."]}
