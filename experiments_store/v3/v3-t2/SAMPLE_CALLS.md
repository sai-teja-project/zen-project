# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (0)

## Rejected (3)

### P2001-000 · ta-IN · inbound · AUT-ARCH-SALES-EMI · AUT-C02
- Planted: call_event:no_input -> A06.S01
- Result: REJECTED -- completeness: per_turn: agent turn 3: result_fidelity: E15: says it is unavailable / failed (கிடைக்கல), but get_on_road_price returned OK || completeness: E12: no agent turn after the get_on_road_price result

- **agent**: வணக்கம் Bhuvana மேடம், Kongu Cars-ல இருந்து Suresh பேசறேன். எந்த car பத்தி தெரிஞ்சுக்கணும், சொல்லுங்க.
- _(no input)_
- **agent**: மேடம், லைன்ல இருக்கீங்களா? எந்த மாடல் பத்தி விவரம் வேணும்னு சொல்லுங்க, நான் check பண்ணி சொல்றேன்.
- **caller (said)**: ஹலோ, Creta பத்தி தான். மாசம் EMI எவ்ளோ வரும்?
  - recognised: halo, Creta paththi thaan. maasam EMI evlo varum?  _(STT error: phonetic)_
- **agent**: சரி மேடம், Creta-க்கு EMI சொல்றதுக்கு முன்னாடி on-road price check பண்ணணும். எந்த variant வேணும்?
- **caller (said)**: SX இல்லனா SX(O). எது கம்மி EMI வரும்?
  - recognised: SX illanaa SX(O). ethu kammi EMI varum?
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Coimbatore"})
  - `error` {"code": "HTTP_ERROR", "message": "no record found for the given reference", "http_status": 404}
- `tool` get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Coimbatore"})

### P2001-001 · hi-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-C05
- Planted: none (naturalistic)
- Result: REJECTED -- per_turn: per_turn: customer turn 2: caller_drift: you said 'BK-2310', which is not one of your own numbers; use the numbers from your situation

- **agent**: नमस्ते, Awadh Motors से मनीष बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
- **caller (said)**: मेरी Creta की booking का कितना टाइम और लगेगा, ये पूछना था।
  - recognised: meri Creta ki booking kaa kitna taaim aur lagega, ye poochhna tha  _(STT error: phonetic)_
- **agent**: जी सर, मैं check करता हूँ। आपका booking ID क्या है, बता दीजिए।

### P2001-002 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-C06
- Planted: call_event:no_input -> A06.S01
- Result: REJECTED -- stt_channel: stt_channel: stt_number_words

- **caller (said)**: हैलो?
  - recognised: hailo?
- **agent**: जी नमस्ते, मैं Yamuna Motors, Delhi से रोहित बोल रहा हूँ। क्या मेरी बात Zoya Tiwari जी से हो रही है?
- _(no input)_
- **agent**: हेलो, क्या आप मुझे सुन पा रहे हैं? मैं Yamuna Motors, Delhi से रोहित बोल रहा हूँ। क्या मेरी बात Zoya Tiwari जी से हो रही है?
- **caller (said)**: हाँ जी, Zoya बोल रही हूँ। वो मेरी Creta SX की delivery date के बारे में पूछना था।
  - recognised: haan ji, Zoya bol rahi hoon vo meri Creta SX ki delivery date ke baare men poochhna tha
- `tool` get_booking({"booking_id": "BK-6055"})
- **agent**: जी Zoya जी, आपकी Creta SX अलॉट हो चुकी है, लेकिन अभी date fix नहीं हो सकती। दो चीज़ें pending हैं: 3,27,600 रुपये का balance payment, और address proof।
- **caller (said)**: क्या बात कर रहे हैं? तीन लाख सत्ताईस हज़ार? पर बैंक से तो loan disburse हो चुका है न, फिर इतना balance कैसे? और ये address proof भी तो मैंने booking के टाइम दिया था। आप ज़रा check करिए, किसी senior से बात कराइए।
  - recognised: kya baat kar rahe hain? tin laakh sattaaees hazaar? par baink se to loan disburse ho chuka hai na, phir itna balance kaise? aur ye address proof bhi to mainne booking ke taaim diya tha aap zara check karie, kisi senior se baat karaaie
- `tool` transfer_to_human({"queue": "customer_care_manager", "summary": "Zoya Tiwari (CUST-1004), booking BK-6055 Creta SX. On-road price 17,45,10)
- **agent**: जी, मैं आपको customer care manager से connect कर रहा हूँ। उन्हें आपकी सारी details बता दी हैं। करीब 3 मिनट wait करना पड़ेगा।
