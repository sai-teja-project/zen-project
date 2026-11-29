# Matched Tamil 2×2 comparison (exp6, config CFG-b614bda085eb1894) — for direct inspection by the team

**Config (identical in all arms):** AUT-ARCH-RESCHEDULE, ta-IN, naturalistic, world variant W3-afternoon-booking
(booking tomorrow 15:00–16:00 for a first free service; mornings free this week), quiet ordinary setting, brief
cooperative caller, heavy code-mixing, no backend faults, same seed. Full config: `config.json`.
Prompt v5 + knowledge 1.3 + authoritative sandbox tool observations. Author: Claude Sonnet subagent, same instruction.

| arm | examples | skills | prompt |
|---|---|---|---|
| A | – | – | `arm-A.prompt.md` |
| B | ✓ | – | `arm-B.prompt.md` |
| C | – | ✓ | `arm-C.prompt.md` |
| D | ✓ | ✓ | `arm-D.prompt.md` |
Verified: the four prompts differ only in these two blocks and in the arm's own sandbox name (A vs B 11 lines,
A vs C 19, A vs D 28). Leakage audit of all four authors: read own prompt, ran `zen sandbox-call`, wrote response —
nothing else.

## Results (automatic measures only; NOT a quality judgement)
| arm | trace | validation | agent turns | words/turn | Latin-script share of agent words | tools (all from sandbox) | outcome | author tokens |
|---|---|---|---|---|---|---|---|---|
| A | TR-005bf591d2b8 | accepted, 0 warnings | 5 | 11.6 | 14% | get_service_slots, reschedule_appointment | completed | 44,042 |
| B | TR-104911d857f9 | accepted, 0 warnings | 5 | 12.4 | 19% | get_service_slots, reschedule_appointment | completed | 45,243 |
| C | TR-aad6b0167880 | accepted, 0 warnings | 5 | 11.8 | 19% | get_service_slots, reschedule_appointment | completed | 48,120 |
| D | TR-22b31b7538aa | accepted, 0 warnings | 5 | 13.2 | 15% | get_service_slots, reschedule_appointment | completed | 48,857 |

One call per arm cannot show an effect. These traces are for the team's Tamil reading: please rate agent turns blind
(arm order is shuffled in `traces.md` only by trace id) on naturalness, grammar, context, code-mixing, register,
meaning preservation and conversational fit (EXP6_PROTOCOL.md). Customer-side language is rated separately.

## Skills block given to arms C and D (generalised knowledge — exactly as composed)
```
How the AGENT should sound in spoken Tamil (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Acknowledging uses short particles, not formal assent words: நிச்சயமாக/கண்டிப்பாக becomes சரி, ஓகே or okay; புரிகிறது becomes புரியுது. e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- Need/interest questions drop விரும்புகிறீர்களா/தேவைப்படுகிறதா/வேண்டுமா and use வேணுமா, -ணுமா (தெரியணுமா, சொல்லணுமா), இருக்கா, or a loan plus இருக்கா (interest இருக்கா, டவுட் இருக்கா). e.g. «விண்ணப்ப எண் முழுமையாகப் பெறப்படவில்லை சிக்கல் சேர்க்க விரும» → «அப்ளிகேஷன் நம்பர் முழுசா வரல ப்ராப்ளம் சேர்க்கணுமா»
- Offers and permission-asking use short forms: சொல்லவா, ஹெல்ப் பண்ணவா, கால் பண்ணவா, நோட் பண்ணிக்கவா; -ட்டுமா is also common and both are natural. e.g. «தகுந்த தகவல் சொல்லட்டுமா» → «சரியான இன்ஃபோ சொல்லவா»
- Closing, refusing and do-not-call handling use short completive forms: முடித்துக்கொள்கிறேன் becomes வச்சிடறேன், நீக்கிவிடுகிறேன் becomes எடுத்துடறேன், பதிவு செய்துவிடுகிறேன் becomes நோட் பண்ணிடறேன், குறித்துக் கொள்கிறேன் becomes நோட் பண்ணிக்கிறேன். e.g. «முடித்துக்கொள்கிறேன்» → «வச்சிடறேன்»
- First-person present/habitual verbs are contracted: -கிறேன் becomes -றேன், and புரிந்துகொள்கிறேன்/புரிகிறது/முடிகிறது become புரியுது/தெரியுது. e.g. «புரிந்துகொள்கிறேன் சமர்ப்பிக்கிறேன் பதிவு செய்யப்பட்ட பழைய ம» → «புரியுது போடுறேன் ரெஜிஸ்டர் பண்ண பழைய மெயில் ஐடி கன்ஃபர்ம் ப»
- Negation of ability or status is contracted: -வில்லை becomes -ல (முடியல, ஆகல, வரல, கிடைக்கல); the formal முடியவில்லை/இயலவில்லை is a bookish marker. e.g. «என்னால் தற்போது முடியவில்லை பதிவு செய்யட்டுமா வங்கி அதிகாரி » → «இப்போ முடியல போடட்டுமா பேங்க் ஆஃபீசர் வேணுமா»
- Formal modal/future endings are shortened: மாறுபடும்/மாறுபடலாம் becomes மாறும்/மாறலாம், and verbal-noun forms like -ப்படும்/-ப்பட்டுள்ளது are replaced by short verbs or ஆகும். e.g. «விளக்குகிறேன் பயன்பாட்டுத் தேவைகள் மின்சாரப் பழுதுபார்ப்பு ப» → «சொல்றேன் யூட்டிலிட்டி சர்வீஸ் எலக்ட்ரிக்கல் ரிப்பேர் பெஸ்ட் »
- Existential/stative -உள்ளது/-உண்டு/-ப்பட்டுள்ளது and perfect -ியுள்ளது become இருக்கு and -ிருக்கு/ஆயிருக்கு/ஆயிடுச்சு. e.g. «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்த» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு »
- For actions with a formal Tamil verb (செய்ய/பதிவு செய்ய/ஏற்பாடு செய்ய/திட்டமிட), the spoken form is an English verb or noun plus பண்ணு: book பண்ணலாம், arrange பண்ணலாம், plan பண்ணிருக்கீங்க, site visit பண்ண, ஷெட்யூல் பண்ணணும். e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- High-frequency formal Tamil nouns and verbs have fixed spoken replacements: சரிபார்க்க/உறுதிப்படுத்த become செக் பண்ண/கன்ஃபர்ம் பண்ண; தொகை becomes அமௌன்ட்; கட்டணம் becomes சார்ஜ்/ஃபீ; விவரங்கள் becomes டீடெயில்ஸ்; பதிவு செய்த becomes ரெஜிஸ்டர் பண்ண/நோட் பண்ணு; e.g. «சமர்ப்பித்துள்ளீர்கள் அடுத்த கட்ட நடவடிக்கை அறிய விரும்புகிற» → «சப்மிட் பண்ணீங்க நெக்ஸ்ட் ஸ்டெப் தெரிஞ்சிக்க வேணும் ஹெல்ப் ப»
- Politeness is kept through the plural-polite 2nd person (நீங்க, -ீங்க, -ுங்க) but in contracted spoken form; formal நீங்கள், -தீர்கள், -ுங்கள், -ஆவும் become நீங்க, -தீங்க, -ுங்க. e.g. «1.நீங்கள் தள வருகை செய்தால் உங்கள் வீட்டுக் கடன் அங்கீகரிக்க» → «1. நீங்க site visit பண்ண home loan approved னு அர்த்தம் இல்ல»
- Adverbs and connectors are contracted: -ாக becomes -ா (பொறுமையா, டீடெயிலா, கரெக்டா, நேரா, தனியா, முழுசா); தானாகவே becomes தானா; பிறகுதான் becomes பிறகு தான்; முன் becomes முன்னாடி; இதோ becomes இது தான். e.g. «பதற்றத்தைப் புரிந்து கொள்ள முடிகிறது பொறுமையாக இருங்கள் உறுத» → «டென்ஷன் புரியுது கொஞ்சம் பொறுமையா இருங்க கன்ஃபார்மா சொல்ல சர»
- Impersonal formal passives (வசூலிக்கப்படும், கருதப்படும், அமைக்கப்பட்டுள்ளன) are rewritten as active clauses with an unspecified third person plural (-ங்க/-ஆங்க) or a stative இருக்கு/போட்டிருக்கு. e.g. «அளவைப் பொறுத்து மாறுபடுகிறது அதிக வீதத்தில் வசூலிக்கப்படும் » → «அளவ பொறுத்து மாறும் ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க போட்டிருக்»
- English words are the default for service and process vocabulary and are usually written in Tamil script; Latin script appears for acronyms and a few set terms (SMS, OTP, NOC, EB, dispute, maplink, site visit, okay). e.g. «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்த» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு »
- Thanks, apology, empathy and respect phrases are rewritten into everyday mixed phrases: நன்றி becomes தேங்க்ஸ், மன்னிக்கவும்/வருந்துகிறேன் becomes சாரி, அறிந்து வருந்துகிறேன் becomes கேட்டு வருத்தமா இருக்கு, கவலைப்பட வேண்டாம் becomes டோன்ட் வொர்ரி, மதிக்கிறேன் e.g. «பொறுமைக்கு மிக்க நன்றி மேற்கொண்ட நிலுவையில் காண்கிறேன் சென்ற» → «வெயிட் பண்ணதுக்கு தேங்க்ஸ் பண்ண பெண்டிங்ல தெரியுது போகல போடண»
- How much English is used varies with the domain: banking, insurance, telecom and home services have the densest loan vocabulary (system, process, validity, balance, recharge/plan, EB/MCB/power cut), real estate leans on site visit/plan/project/interest, and tr e.g. «வெளிச்சம் வரவழைக்க வேண்டுமா மின்சார விநியோக நிறுவனம்» → «லைட் வரச் சொல்லவா கரண்ட் ஆபிஸ் / EB»
```

## Retrieved examples given to arms B and D (example retrieval — exactly as composed)
```
Example corrections relevant to this call (formal → what people say):
- avoid «சரிபார்த்துக் கொண்டிருக்கிறேன் கிடைத்துவிட்டன தேவைப்படுகிறதா புதுப்பிக்கப்படும்» → people say «செக் பண்ணிட்டு இருக்கேன் கிடைச்சிடுச்சு வேணுமா ரெனிவ் ஆகும்» (bookish_literary; from telecom_internet)
- avoid «உங்கள் நேரத்திற்கு நன்றி கேள்வி உள்ளதா» → people say «டைம் குடுத்ததுக்கு தேங்க்ஸ் ஏதாவது கேள்வி இருக்கா» (too_formal; from real_estate)
- avoid «உறுதிப்படுத்தப்படவில்லை வேலை நாட்கள் துல்லியமாகச் சரிபார்க்க பயன்படுத்தி» → people say «கன்ஃபர்ம் ஆகல வொர்க்கிங் டேஸ் கரெக்டா செக் பண்ண யூஸ் பண்ணி» (too_formal; from home_services)
- avoid «பரிந்துரைக்க முடியும் தீவிர நோய்கள் வாய்ப்பும் உள்ளது பகிர முடியுமா» → people say «சஜஸ்ட் பண்ண முடியும் கிரிட்டிகல் இல்னஸ் சான்ஸ் இருக்கு சொல்ல முடியுமா» (too_formal; from insurance)
- avoid «பொறுமைக்கு நன்றி கிடைக்கும் நேரங்கள் மிகவும் வசதியாக இருக்கும்» → people say «வெயிட் பண்ணதுக்கு தேங்க்ஸ் அவெய்லபிள் ஸ்லாட்ஸ் எது சூட் ஆகும் / எது ஈஸியா இருக்கும்» (too_formal; from real_estate)
- avoid «செயலாக்கப்பட்டு அனுப்பப்பட்டுள்ளது சரிபார்த்துவிட்டீர்களா» → people say «ப்ராசஸ் ஆகி அனுப்பியாச்சு செக் பண்ணீங்களா» (other; from banking)
- avoid «தேடிக் கொண்டிருக்கிறேன் இரவுப் பயணம் புறப்பட்டு சென்றடையும் பேருந்து ரயில் வசதிகள் வசதியாக இருக்கும்» → people say «பாத்துட்டு இருக்கேன் நைட் ட்ராவல் கிளம்பி போய் சேரும் பஸ் ட்ரெயின் சௌகரியமா இருக்கும்» (too_formal; from travel_hospitality)
- avoid «காத்திருந்தமைக்கு மின்சாரக் கட்டணம் செலுத்த வேண்டிய கடைசித் தேதி» → people say «வெயிட் பண்ணதுக்கு கரண்ட் பில் டியூ டேட்» (too_formal; from home_services)
```
Difference between the two resources: the skills block states transferable rules (morphology, register, functions
such as openings/closings/acknowledgements) each with one evidence pair; the examples block is a handful of nearest
rows from other service domains, matched by topic, with no rule attached.
