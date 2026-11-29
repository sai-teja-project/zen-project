# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (1)

### P303-001 · ta-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-C05
- Planted: call_event:barge_in -> A06.S02, call_event:no_input -> A06.S01, stt_confusion:document -> A04.S01
- Result: accepted (all gates passed)

- **agent**: Kaveri Motors, கார்த்திக் பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **caller (said)**: BK-3534 Creta booking. இன்னும் எத்தனை வாரம் wait?
  - recognised: BK-3534 Creta booking innum ethanai vaaram wait
- `tool` get_booking({"booking_id": "BK-3534"})
- **agent**: சரி மேடம், உங்க Creta booking-க்கு இன்னும் 14 வாரம் wait இருக்கு. Balance எதுவும் கட்டணும்னு இல்ல.
- **caller (said)**: 14 வாரமா? Cancel பண்ணுங்க. Refund full வருமா?
  - _(agent cut off by the caller)_
  - recognised: 14 vaaramaa cancel pannunga refund full varumaa
- **agent**: சரி மேடம். Cancel பண்ணா 2,500 deduction இருக்கு, 22,500 refund வரும்.
- **caller (said)**: ஏன் deduction? 25000 முழுசா தான வரணும்.
  - recognised: en deduction 25000 muzhusa thaana varanum  _(STT error: phonetic)_
- **agent**: இது cancellation policy மேடம், 2,500 போகும். 22,500 வரும், cancel பண்ணட்டுமா?
- _(no input)_
- **agent**: மேடம், 2,500 போக 22,500 refund வரும். Cancel பண்ணட்டுமா?
- **caller (said)**: ஆங்... சரி, 22,500 ஓகே. Cancel பண்ணுங்க.
  - recognised: aang sari 22500 okay cancel pannunga  _(STT error: phonetic)_
- `tool` cancel_booking({"booking_id": "BK-3534", "reason": "customer request"})
- **agent**: Cancel ஆயிடுச்சு மேடம். 22,500 refund, 7 நாள்ல வரும்.
- **caller (said)**: booking confirmation WhatsApp-ல அனுப்புங்க.
  - recognised: booking confirmation WhatsApp-ல அனுப்புங்க.
- `tool` send_document({"reference": "BK-3534", "document": "booking_confirmation", "channel": "whatsapp"})
- **agent**: WhatsApp-ல அனுப்பிட்டேன் மேடம்.
- **caller (said)**: சரி, ஓகே.
  - recognised: sari okay  _(STT error: phonetic)_
- **agent**: சரி மேடம், தேங்க்ஸ்.

## Rejected (3)

### P303-000 · hi-IN · inbound · AUT-ARCH-SALES-EMI · AUT-C02
- Planted: tool_fault:send_quotation -> A04.S03, stt_confusion:year -> A04.S01, caller_act:temporal_expression -> A07.S03
- Result: REJECTED -- validator: validator: tool_arg_unsupported

- **agent**: नमस्ते, Awadh Motors से रोहित बोल रहा हूँ। बताइए, क्या help चाहिए?
- **caller (said)**: क्रेटा SX का on-road और EMI बताओ। गोल-गोल नहीं, सीधा।
  - recognised: creta SX ka on-road aur EMI batao gol gol nahi seedha
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Lucknow"})
- `tool` get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})
- **agent**: ji, Creta SX का on-road 16,91,000 है और SX(O) का 18,92,000। EMI के लिए down payment कितना रखेंगी?
- **caller (said)**: 2 लाख। बस total बताओ।
  - recognised: 200000 bas total batao  _(STT error: phonetic)_
- **agent**: ठीक है। Exchange वाली गाड़ी तो नहीं है न? तब loan 14,91,000 बनेगा।
- **caller (said)**: नहीं है। 60 महीने का देखो।
  - recognised: nahi hai 60 mahine ka dekho
- `tool` get_emi_quote({"loan_amount": 1491000, "tenure_months": 60})
- **agent**: 60 महीने की EMI 31,023 है, indicative। इसके ऊपर 3,999 का processing fee अलग से लगेगा।
- **caller (said)**: ये तो ज़्यादा है। और कुछ extra लगेगा? 2026 model ही है न?
  - recognised: ye to zyada hai aur kuch extra lagega 2026 model hi hai na  _(STT error: phonetic)_
- **agent**: On-road में registration और insurance आ गए हैं। EMI के ऊपर बस processing fee है। Model year मेरे पास नहीं है।
- **caller (said)**: ठीक है। Student या corporate discount कुछ है?
  - recognised: theek hai student ya corporate discount kuch hai
- **agent**: मेरे पास सिर्फ़ 25,000 का exchange bonus है, वो गाड़ी exchange पर मिलता है। Student या corporate discount नहीं दिख रहा।
- **caller (said)**: ओके। 84 महीने का बताओ, परसों तक decide करना है।
  - recognised: ok 84 mahine ka batao parson tak decide karna hai
- `tool` get_emi_quote({"loan_amount": 1491000, "tenure_months": 84})
- **agent**: 84 महीने की EMI 24,065 है, indicative। Processing fee 3,999 अलग रहेगा, और loan lender के credit approval पर depend करेगा।
- **caller (said)**: ये चलेगा। Quotation भेज दो।
  - recognised: ye chalega quotation bhej do
- `tool` send_quotation({"customer_id": "CUST-2933", "model": "Creta", "variant": "SX", "loan_amount": 1491000, "tenure_months": 84})
  - `error` {"code": "TIMEOUT", "message": "upstream did not respond"}
- **agent**: माफ़ कीजिए, quotation भेजते समय error आया। भेजा गया या नहीं, ये मैं confirm नहीं कर सकता। चाहें तो मैं आपको call back करवा दूँ?
- **caller (said)**: ठीक है। कल 11 बजे call करना।
  - recognised: theek hai kal 11 baje call karna
- `tool` schedule_callback({"customer_id": "CUST-2933", "when": "2026-11-17T11:00:00+05:30", "note": "Creta SX quotation (loan 14,91,000, 84 months)
- **agent**: ठीक है, कल 11 बजे call आएगा। तब quotation चेक करेंगे और SX(O) की EMI भी बताएँगे।

### P303-002 · ta-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-C06
- Planted: tool_fault:schedule_callback -> A04.S03, caller_act:temporal_expression -> A07.S03, caller_act:gives_arguments -> A05.S03
- Result: REJECTED -- replay: replay: authored tool calls differ from executed calls

- **caller (said)**: ஹலோ?
  - recognised: hello
- **agent**: வணக்கம், Kaveri Motors Coimbatore-ல இருந்து Karthik பேசறேன். Balaji Raman சார் தானே பேசறீங்க?
- **caller (said)**: ஆமா, நான் தான். Delivery date சொல்லுங்க, payment அனுப்பிட்டேன்.
  - recognised: aama naan than delivery date sollunga payment anuppitten  _(STT error: phonetic)_
- **agent**: சரி சார், ஒரு நிமிஷம், உங்க booking செக் பண்றேன்.
- `tool` get_booking({"booking_id": "BK-8833"})
- **agent**: சார், இதுவரை 50,000 மட்டும் தான் வந்திருக்கு. Balance 3,12,000 இன்னும் பாக்கி இருக்கு.
- **caller (said)**: என்னது? நேத்தே அனுப்பினேனே. வீக்எண்ட்ல கார் வேணும், Madurai-ல இன்னொரு dealer ready stock தர்றாங்க.
  - recognised: ennathu nethe anuppinenne weekend la car venum madurai la innoru dealer ready stock tharanga  _(STT error: phonetic)_
- **agent**: புரியுது சார். Address proof-உம் இன்னும் வரல. Payment வந்து documents verify ஆனதும் தான் date சொல்ல முடியும்.
- **caller (said)**: சரி, நாளைக்கு காலைல payment பண்றேன். சனிக்கிழமை delivery கன்ஃபர்ம் தானே?
  - recognised: sari naalaikku kaalaila payment panren saturday delivery confirm thane  _(STT error: phonetic)_
- **agent**: சாரி சார், இப்போ date கன்ஃபர்ம் பண்ண முடியாது. Payment link-உம் checklist-உம் WhatsApp-ல அனுப்பட்டுமா?
- **caller (said)**: ம்ம், WhatsApp-ல அனுப்புங்க. அப்புறம் நீங்களே கூப்பிடுங்க, நான் பிஸி.
  - recognised: mm whatsapp la anuppunga appuram neengale kooppidunga naan busy  _(STT error: phonetic)_
- `tool` send_document({"reference": "BK-8833", "document": "payment_link", "channel": "whatsapp"})
- `tool` send_document({"reference": "BK-8833", "document": "document_checklist", "channel": "whatsapp"})
- **agent**: WhatsApp-ல அனுப்பிட்டேன் சார். எப்போ கால் பண்ணட்டும்?
- **caller (said)**: நாளைக்கு மதியம் 12 மணிக்கு கூப்பிடுங்க.
  - recognised: naalaikku madhiyam 12 manikku kooppidunga
- `tool` schedule_callback({"customer_id": "CUST-1017", "when": "2026-11-17T12:00:00+05:30"})
  - `error` {"code": "TIMEOUT", "message": "upstream did not respond"}
- **agent**: சாரி சார், callback ஷெட்யூல் ஆச்சான்னு confirm ஆகல. நீங்க சொன்ன நேரத்துக்கு நானே கால் பண்ண ட்ரை பண்றேன்.
- **caller (said)**: ஓகே, இன்னைக்கே payment பண்றேன். சனிக்கிழமை முடியலன்னா Madurai-ல போயிடுவேன்.
  - recognised: okay innaikke payment panren saturday mudiyalanna madurai la poiduven  _(STT error: phonetic)_
- **agent**: புரியுது சார். Payment-உம் address proof-உம் வந்ததும் தான் date சொல்ல முடியும். வச்சிடறேன்.

### P304-001 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-C06
- Planted: tool_fault:get_booking -> A04.S03, caller_act:temporal_expression -> A07.S03, stt_confusion:customer_id -> A04.S01
- Result: REJECTED -- planted: validator: tool_arg_unsupported || replay: authored tool calls differ from executed calls || planted: caller_act:temporal_expression (A07.S03): realised but no temporal_input_then_dated_call boundary at or after it

- **caller (said)**: हैलो?
  - recognised: hello
- **agent**: नमस्ते, मैं Rohit, Awadh Motors Lucknow से बोल रहा हूँ। क्या Tanvi Gupta जी से बात हो रही है?
- **caller (said)**: हाँ जी, बोलिए।
  - recognised: haan ji boliye
- **agent**: जी Tanvi जी, आपकी Creta की delivery के बारे में call किया है। एक second, booking देख लेता हूँ।
- `tool` get_booking({"booking_id": "BK-6076"})
  - `error` {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- **agent**: माफ़ कीजिए, booking की details अभी खुल नहीं रहीं। Amount और payment का status अभी मैं नहीं बता पाऊँगा।
- **caller (said)**: Saturday तक delivery हो जाएगी? 21 को चाहिए।
  - recognised: saturday tak delivery ho jayegi 21 ko chahiye  _(STT error: phonetic)_
- **agent**: अभी details नहीं दिख रहीं, इसलिए मैं कोई date नहीं बोल सकता। गलत promise नहीं करना चाहता।
- **caller (said)**: ठीक है। कल शाम 5 बजे तक बता दीजिए, दुकान पर event है।
  - recognised: theek hai kal shaam 5 baje tak bata dijiye dukan par event hai
- **agent**: ठीक है, मैं कल शाम 5 बजे से पहले आपको call करके जो भी status होगा, बता दूँगा।
- **caller (said)**: दोपहर 12 बजे। Payment भी चेक करना।
  - recognised: dopahar 12 baje payment bhi check karna
- **agent**: जी, चेक करूँगा। Callback आपके account से जोड़ने के लिए customer ID बोल दीजिए।
- **caller (said)**: CUST-1129
  - recognised: CUST-1129
- **agent**: ठीक है, callback लगाता हूँ।
- `tool` schedule_callback({"customer_id": "CUST-1129", "when": "2026-11-17T12:00:00+05:30", "note": "Creta BK-6076 delivery: booking details did n)
- **agent**: कल दोपहर 12 बजे आपको call आएगा। तब details देखकर सब बताऊँगा।
