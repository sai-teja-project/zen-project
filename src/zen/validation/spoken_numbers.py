"""Spoken-number normalisation for Hindi and Hindi-English code-mixed speech (2026-11-20).

Reads numbers the way they are spoken on Indian phone calls: digits with Indian grouping (3,00,000), Hindi number words
(तीन, बाईस, उनसठ), fraction prefixes (साढ़े तीन लाख = 350000, सवा, पौने, डेढ़, ढाई), scale words (सौ, हज़ार, लाख, करोड़)
in compounds (3 लाख 19 हज़ार = 319000), and English number words written in Latin or Devanagari (sixty thousand,
सिक्स्टी थाउज़ेंड). Each value carries the unit word that follows it when there is one (km, months, years, percent,
rupees), so callers can stop a kilometre reading from grounding a rupee amount.

Scope: normalisation and unit tagging only. It does NOT decide whose value it is (the customer's own figure vs a
neighbour's comparison vs a tool observation); that semantic-role attribution is outside this deterministic module."""
from __future__ import annotations

import re

HI = {"शून्य": 0, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5, "पांच": 5, "छह": 6, "छः": 6, "छे": 6, "सात": 7, "आठ": 8, "नौ": 9,
      "दस": 10, "ग्यारह": 11, "बारह": 12, "तेरह": 13, "चौदह": 14, "पंद्रह": 15, "पन्द्रह": 15, "सोलह": 16, "सत्रह": 17, "अठारह": 18,
      "उन्नीस": 19, "बीस": 20, "इक्कीस": 21, "बाईस": 22, "तेईस": 23, "चौबीस": 24, "पच्चीस": 25, "छब्बीस": 26, "सत्ताईस": 27,
      "अट्ठाईस": 28, "उनतीस": 29, "तीस": 30, "इकतीस": 31, "बत्तीस": 32, "तैंतीस": 33, "चौंतीस": 34, "पैंतीस": 35, "छत्तीस": 36,
      "सैंतीस": 37, "अड़तीस": 38, "उनतालीस": 39, "चालीस": 40, "इकतालीस": 41, "बयालीस": 42, "तैंतालीस": 43, "चवालीस": 44,
      "पैंतालीस": 45, "छियालीस": 46, "सैंतालीस": 47, "अड़तालीस": 48, "उनचास": 49, "पचास": 50, "इक्यावन": 51, "बावन": 52,
      "तिरपन": 53, "चौवन": 54, "पचपन": 55, "छप्पन": 56, "सत्तावन": 57, "अट्ठावन": 58, "उनसठ": 59, "साठ": 60, "इकसठ": 61,
      "बासठ": 62, "तिरसठ": 63, "चौंसठ": 64, "पैंसठ": 65, "छियासठ": 66, "सड़सठ": 67, "अड़सठ": 68, "उनहत्तर": 69, "सत्तर": 70,
      "इकहत्तर": 71, "बहत्तर": 72, "तिहत्तर": 73, "चौहत्तर": 74, "पचहत्तर": 75, "छिहत्तर": 76, "सतहत्तर": 77, "अठहत्तर": 78,
      "उन्यासी": 79, "अस्सी": 80, "इक्यासी": 81, "बयासी": 82, "तिरासी": 83, "चौरासी": 84, "पचासी": 85, "छियासी": 86,
      "सत्तासी": 87, "अट्ठासी": 88, "नवासी": 89, "नब्बे": 90, "इक्यानवे": 91, "बानवे": 92, "बयानवे": 92, "बानबे": 92, "तिरानबे": 93, "चौरानबे": 94, "इक्यानबे": 91, "तिरानवे": 93, "चौरानवे": 94,
      "पचानवे": 95, "छियानवे": 96, "सत्तानवे": 97, "अट्ठानवे": 98, "निन्यानवे": 99}
EN = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
      "eleven": 11, "twelve": 12, "fifteen": 15, "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60,
      "seventy": 70, "eighty": 80, "ninety": 90,
      "वन": 1, "टू": 2, "थ्री": 3, "फोर": 4, "फ़ोर": 4, "फाइव": 5, "फ़ाइव": 5, "सिक्स": 6, "सेवन": 7, "एट": 8, "नाइन": 9, "टेन": 10,
      "ट्वेंटी": 20, "थर्टी": 30, "फोर्टी": 40, "फ़ोर्टी": 40, "फिफ्टी": 50, "फ़िफ़्टी": 50, "सिक्स्टी": 60, "सेवेंटी": 70,
      "एटी": 80, "नाइंटी": 90}

# Romanised Hindi (STT provider convention, 2026-11-20): production Hindi STT is ~84% Latin script. Common spellings.
_R = {0: "shunya", 1: "ek", 2: "do", 3: "teen tin", 4: "char chaar", 5: "paanch panch", 6: "chhe chhah che", 7: "saat sat", 8: "aath ath",
      9: "nau", 10: "das dus", 11: "gyarah gyara gyaarah gyaara gyaraah", 12: "barah bara baarah baara baraah", 13: "terah tera teraah", 14: "chaudah chauda chaudha chaudaah", 15: "pandrah pandra pandhrah pandhra",
      16: "solah sola solaah", 17: "satrah satra satraah", 18: "atharah athara athaarah athaara", 19: "unnis unees unnees", 20: "bees bis", 21: "ikkis", 22: "baais bais",
      23: "teis", 24: "chaubis chaubees", 25: "pachis pachchis pachees", 26: "chhabbis", 27: "sattais", 28: "atthais", 29: "untis",
      30: "tees tis", 31: "iktis", 32: "battis", 33: "taintis", 34: "chauntis", 35: "paintis", 36: "chhattis", 37: "saintis",
      38: "adtis", 39: "untalis", 40: "chalis chaalis", 41: "iktalis", 42: "byalis", 43: "taintalis", 44: "chavalis", 45: "paintalis",
      46: "chhiyalis", 47: "saintalis", 48: "adtalis", 49: "unchas", 50: "pachas pachaas", 51: "ikyavan", 52: "bavan", 53: "tirpan",
      54: "chauvan", 55: "pachpan", 56: "chhappan", 57: "sattavan", 58: "atthavan", 59: "unsath", 60: "saath sath", 61: "iksath",
      62: "basath", 63: "tirsath", 64: "chausath", 65: "painsath", 66: "chhiyasath", 67: "sadsath", 68: "adsath", 69: "unhattar",
      70: "sattar", 71: "ikhattar", 72: "bahattar", 73: "tihattar", 74: "chauhattar", 75: "pachattar pachhattar", 76: "chhihattar",
      77: "satattar", 78: "athattar", 79: "unasi", 80: "assi assee", 81: "ikyasi", 82: "bayasi", 83: "tirasi", 84: "chaurasi",
      85: "pachasi", 86: "chhiyasi", 87: "sattasi", 88: "atthasi", 89: "navasi", 90: "nabbe nabbe", 91: "ikyanve", 92: "baanve",
      93: "tiranve", 94: "chauranve", 95: "pachanve", 96: "chhiyanve", 97: "sattanve", 98: "atthanve", 99: "ninyanve"}
HI_ROMAN = {w: n for n, ws in _R.items() for w in ws.split()}
HI_ROMAN.pop("do", None)          # "do" is also the verb 'give' in romanised Hindi; too ambiguous to read as 2
SCALE = {"sau": 100, "hazaar": 1000, "hazar": 1000, "hajar": 1000, "hazaar.": 1000, "lakh": 100000, "lac": 100000, "laakh": 100000, "lakhs": 100000, "crore": 10000000, "karod": 10000000, "सौ": 100, "hundred": 100, "हंड्रेड": 100, "हज़ार": 1000, "हजार": 1000, "thousand": 1000, "थाउज़ेंड": 1000,
         "थाउजेंड": 1000, "थाउसेंड": 1000, "k": 1000, "लाख": 100000, "lakh": 100000, "lakhs": 100000, "लैख": 100000,
         "करोड़": 10000000, "करोड": 10000000, "crore": 10000000, "million": 1000000}
FRACTION = {"saade": 0.5, "sade": 0.5, "saadhe": 0.5, "sava": 0.25, "sawa": 0.25, "paune": -0.25, "साढ़े": 0.5, "साढे": 0.5, "सवा": 0.25, "पौने": -0.25}
WHOLE_FRACTION = {"dedh": 1.5, "derh": 1.5, "dhai": 2.5, "dhaai": 2.5, "डेढ़": 1.5, "डेढ": 1.5, "ढाई": 2.5}
UNIT = {"km": "km", "kms": "km", "किलोमीटर": "km", "किमी": "km", "kilometre": "km", "kilometer": "km", "कि.मी.": "km",
        "महीने": "months", "महीना": "months", "महीनों": "months", "months": "months", "month": "months",
        "साल": "years", "वर्ष": "years", "years": "years", "year": "years",
        "%": "percent", "प्रतिशत": "percent", "percent": "percent", "परसेंट": "percent",
        "रुपये": "rupees", "रुपए": "rupees", "रुपया": "rupees", "rupees": "rupees", "rs": "rupees", "₹": "rupees"}

# Other target languages (2026-11-22, multilingual infrastructure): base number words and scale words, native script and
# common romanisations. LIMITATION: Dravidian numbers often fuse into one word (ஐந்தாயிரம் = 5000); fused compounds are
# matched only by their scale stem below, so digits remain the reliable path. Not native-reviewed.
MULTI = {
    # Tamil
    "பூஜ்யம்": 0, "ஒன்று": 1, "ஒரு": 1, "இரண்டு": 2, "மூன்று": 3, "நான்கு": 4, "நாலு": 4, "ஐந்து": 5, "அஞ்சு": 5, "ஆறு": 6, "ஏழு": 7,
    "எட்டு": 8, "ஒன்பது": 9, "பத்து": 10, "இருபது": 20, "முப்பது": 30, "நாற்பது": 40, "ஐம்பது": 50, "அறுபது": 60, "எழுபது": 70,
    "எண்பது": 80, "தொண்ணூறு": 90, "onnu": 1, "rendu": 2, "moonu": 3, "naalu": 4, "anju": 5, "aaru": 6, "ezhu": 7, "ettu": 8,
    "onbadhu": 9, "pathu": 10, "irupathu": 20, "aimbathu": 50,
    # Telugu
    "సున్నా": 0, "ఒకటి": 1, "ఒక": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "అయిదు": 5, "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8,
    "తొమ్మిది": 9, "పది": 10, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50, "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90,
    "okati": 1, "rendu": 2, "moodu": 3, "naalugu": 4, "aidu": 5, "padi": 10, "iravai": 20, "yaabhai": 50,
    # Kannada
    "ಸೊನ್ನೆ": 0, "ಒಂದು": 1, "ಎರಡು": 2, "ಮೂರು": 3, "ನಾಲ್ಕು": 4, "ಐದು": 5, "ಆರು": 6, "ಏಳು": 7, "ಎಂಟು": 8, "ಒಂಬತ್ತು": 9, "ಹತ್ತು": 10,
    "ಇಪ್ಪತ್ತು": 20, "ಮೂವತ್ತು": 30, "ನಲವತ್ತು": 40, "ಐವತ್ತು": 50, "ಅರವತ್ತು": 60, "ಎಪ್ಪತ್ತು": 70, "ಎಂಬತ್ತು": 80, "ತೊಂಬತ್ತು": 90,
    "ondu": 1, "eradu": 2, "mooru": 3, "naalku": 4, "aidu": 5, "hattu": 10, "ippattu": 20, "aivattu": 50,
    # Malayalam
    "പൂജ്യം": 0, "ഒന്ന്": 1, "ഒരു": 1, "രണ്ട്": 2, "മൂന്ന്": 3, "നാല്": 4, "അഞ്ച്": 5, "ആറ്": 6, "ഏഴ്": 7, "എട്ട്": 8, "ഒമ്പത്": 9,
    "പത്ത്": 10, "ഇരുപത്": 20, "മുപ്പത്": 30, "നാൽപ്പത്": 40, "അമ്പത്": 50, "അറുപത്": 60, "എഴുപത്": 70, "എൺപത്": 80, "തൊണ്ണൂറ്": 90,
    "randu": 2, "moonnu": 3, "anchu": 5, "patthu": 10, "irupathu": 20, "ambathu": 50,
    # Marathi (Devanagari; where the form equals Hindi the Hindi table already applies)
    "पाच": 5, "सहा": 6, "नऊ": 9, "दहा": 10, "अकरा": 11, "बारा": 12, "पंधरा": 15, "वीस": 20, "पंचवीस": 25, "चाळीस": 40, "पन्नास": 50,
    "ऐंशी": 80, "नव्वद": 90, "paach": 5, "saha": 6, "daha": 10, "panchvis": 25, "pannas": 50,
}
MULTI_SCALE = {"நூறு": 100, "ஆயிரம்": 1000, "லட்சம்": 100000, "கோடி": 10000000, "aayiram": 1000, "latcham": 100000,
               "వంద": 100, "వేలు": 1000, "వెయ్యి": 1000, "లక్ష": 100000, "లక్షలు": 100000, "కోటి": 10000000, "vela": 1000, "velu": 1000,
               "ನೂರು": 100, "ಸಾವಿರ": 1000, "ಲಕ್ಷ": 100000, "ಕೋಟಿ": 10000000, "saavira": 1000,
               "നൂറ്": 100, "ആയിരം": 1000, "ലക്ഷം": 100000, "കോടി": 10000000, "ലക്ഷത്തി": 100000, "ആയിരത്തി": 1000,
               "லட்சத்து": 100000, "ஆயிரத்து": 1000, "நூற்று": 100,
               "शंभर": 100, "हजार": 1000, "shambhar": 100}
SCALE.update(MULTI_SCALE)
UNIT.update({"ரூபாய்": "rupees", "ரூபாய": "rupees", "రూపాయలు": "rupees", "రూపాయి": "rupees", "ರೂಪಾಯಿ": "rupees", "രൂപ": "rupees",
             "கிலோமீட்டர்": "km", "కిలోమీటర్లు": "km", "ಕಿಲೋಮೀಟರ್": "km", "കിലോമീറ്റർ": "km", "महिने": "months", "वर्षे": "years"})
_PUNCT = "।,.!?;:()\"'«»“”‘’"


def _num(tok: str) -> float | None:
    t = tok.replace(",", "")
    if re.fullmatch(r"₹?\d+(?:\.\d+)?", t):
        return float(t.lstrip("₹"))
    return HI.get(tok, EN.get(tok.lower(), HI_ROMAN.get(tok.lower(), MULTI.get(tok, MULTI.get(tok.lower())))))


def _spoken_decimals(text: str) -> str:
    """'solah point paanch lakh' -> '16.5 lakh' (number word, 'point'/'dashamlav'/'दशमलव', digit words) so that the
    digit path reads the amount with its scale (2026-11-22)."""
    def rep(m):
        dig = lambda w: 2.0 if w.lower() == "do" else _num(w)        # 'do' is unambiguous next to 'point'
        whole = dig(m.group(1))
        digs = [("0" if w.lower() in ("zero", "shunya", "शून्य") else (str(int(dig(w))) if dig(w) is not None and dig(w) < 10 else None))
                for w in m.group(2).split()]
        if whole is None or not digs or None in digs:
            return m.group(0)
        return f"{int(whole)}.{''.join(digs)}"
    return re.sub(r"(\S+)\s+(?:point|dashamlav|दशमलव|पॉइंट)\s+((?:\S+\s+){0,2}?\S+)(?=\s+(?:lakh|lac|लाख|crore|करोड़|hazaar|hazar|हज़ार|हजार|km|kilometre|percent|%)\b|\s*$)",
                  rep, text, flags=re.I)


FUSED_SCALE = (("ாயிரத்து", "ஆயிரத்து"), ("ாயிரம்", "ஆயிரம்"), ("ிനായിരത്തി", "ആയിരത്തി"), ("ിനായിരം", "ആയിരം"), ("ായിരം", "ആയിരം"))


def _split_fused(tok: str) -> list[str]:
    """Tamil/Malayalam write <number>+thousand as one word (இருபது+ஆயிரம் -> இருபதாயிரம்; ഇരുപത്+ആയിരം -> ഇരുപതിനായിരം).
    Split into the number word and the scale word so the ordinary compound rule applies (compound-numbers/1, 2026-11-26)."""
    for suf, scale in FUSED_SCALE:
        if tok.endswith(suf) and len(tok) > len(suf):
            stem = tok[: -len(suf)]
            for w in MULTI:
                if w[:-1] == stem or w == stem or w[:-1] + "ി" == stem + "ി":
                    return [w, scale]
    return [tok]


def spoken_values(text: str) -> list[tuple[int, str | None]]:
    """All numeric values in `text` with the unit word that follows them (or None). Compounds are emitted whole,
    plus each standalone number token (a speaker may restate part of an amount)."""
    text = _spoken_decimals(text or "")
    toks = [w.strip(_PUNCT) for w in (text or "").split()]
    toks = [x for w in toks if w for x in _split_fused(w)]
    out: list[tuple[int, str | None]] = []
    total, cur, frac, used = 0.0, None, 0.0, False

    def flush(i: int) -> None:
        nonlocal total, cur, frac, used
        if used:
            v = total + (cur or 0)
            unit = UNIT.get(toks[i].lower()) if i < len(toks) else None
            if v:
                out.append((int(round(v)), unit))
        total, cur, frac, used = 0.0, None, 0.0, False

    for i, w in enumerate(toks):
        lw = w.lower()
        if w in FRACTION:
            frac = FRACTION[w]; continue
        if w in WHOLE_FRACTION:
            cur = (cur or 0) + WHOLE_FRACTION[w]; used = True; continue
        n = _num(w)
        if n is None and lw == "do" and i + 1 < len(toks) and toks[i + 1].lower() in SCALE:
            n = 2.0            # 'do hazaar' / 'do lakh': unambiguous before a scale word (bare 'do' stays the verb)
        if n is not None:
            if cur is not None and n < 10 and 20 <= cur < 100 and cur % 10 == 0 and not re.fullmatch(r"[\d,₹.]+", toks[i - 1]):   # 'twenty five' -> 25 (never digits+word)
                cur += n
            elif cur is not None and n < 100 and cur >= 100 and cur % 100 == 0 and SCALE.get(toks[i - 1].lower(), SCALE.get(toks[i - 1])) == 100:
                cur += n               # 'teen sau ek' -> 301, 'paanch sau pachaas' -> 550 (number word after 'sau')
            elif cur is not None:      # two adjacent numbers without a scale: separate values
                flush(i); cur = n
            else:
                cur = n
            if frac:
                cur += frac; frac = 0.0
            used = True
            continue
        if lw in SCALE or w in SCALE:
            sc = SCALE.get(lw, SCALE.get(w))
            if cur is None:
                cur = 1 + frac if frac else (1 if used or sc >= 1000 else None)
                frac = 0.0
                if cur is None:
                    continue
            if sc == 100:
                cur *= 100
            else:
                total += cur * sc; cur = None
            used = True
            continue
        flush(i)
    flush(len(toks))
    # standalone tokens too (digits / number words), so a restated fragment is still known
    for i, w in enumerate(toks):
        n = _num(w)
        if n is not None and n >= 1:
            unit = None
            for nxt in toks[i + 1:i + 6]:      # inherit the unit of the compound this token belongs to
                if nxt.lower() in UNIT:
                    unit = UNIT[nxt.lower()]; break
                if not (_num(nxt) is not None or nxt in SCALE or nxt.lower() in SCALE or nxt in FRACTION or nxt in WHOLE_FRACTION):
                    break
            out.append((int(round(n)), unit))
    # approximate ranges ("sattar assi hazaar", "सत्तर अस्सी हज़ार" = 70-80 thousand): the scale applies to both bounds
    for i in range(len(toks) - 2):
        a, b, c = _num(toks[i]), _num(toks[i + 1]), toks[i + 2]
        sc = SCALE.get(c.lower(), SCALE.get(c))
        if a is not None and b is not None and sc and 0 < a < b < 100 and not re.fullmatch(r"\d+", toks[i]):
            out.append((int(a * sc), None))
    return out


MONEY_ARG = re.compile(r"amount|price|value|payment|fee|emi|cost|budget|charge|discount|bonus", re.I)
NON_MONEY_UNITS = {"km", "months", "years", "percent"}


def to_hi_roman(n: int) -> str:
    """Integer -> romanised spoken Hindi with Indian scales (3,19,000 -> 'teen lakh unnis hazaar'). Inverse of the
    romanised lexicon above (first spelling of each number); used by the transcript-format convention."""
    if n == 0:
        return "shunya"
    first = {k: v.split()[0] for k, v in _R.items()}
    first[2] = "do"
    parts = []
    for scale, word in ((10_000_000, "crore"), (100_000, "lakh"), (1000, "hazaar"), (100, "sau")):
        q, n = divmod(n, scale)
        if q:
            parts.append((to_hi_roman(q) if q >= 100 else first[q]) + " " + word)
    if n:
        parts.append(first[n])
    return " ".join(parts)


NUMERIC_CHANGE_VERSION = "stt-numeric/2"


def number_values(text: str) -> list[int]:
    """Numbers carried by an utterance, whatever form the speaker or recogniser used: digit runs and spoken numbers
    (Devanagari, romanised Hindi, Indian scales). Only values of 10 or more (single digits and words like 'ek'/'do'
    collide with ordinary words and transcript formatting); a bare scale word ('hazaar' alone) is not a value; a
    hyphenated range ('सत्तर-अस्सी हज़ार', '70-80 hazaar') is read as a range; standalone fragments of a compound
    ('atthaarah hazaar' -> 18) are dropped in favour of the maximal value. Sorted."""
    t = re.sub(r"(?<=\w)-(?=\w)", " ", (text or "").replace(",", ""))
    vals = [int(d) for d in re.findall(r"\d+", t)]
    vals += [v for v, _ in spoken_values(t)]
    vals = [v for v in vals if v >= 10 and v not in (100, 1000, 100000, 10000000)]
    big = set(vals)
    return sorted({v for v in vals if not any(w > v and str(v) in str(w) for w in big)})


def numeric_change(said: str, recognised: str, formatted_language: str | None = None, format_version: str = "1") -> dict | None:
    """stt-numeric/2 (2026-11-23, Metadata v2 fault F18 'Indian number format misrecognised'): a recognition change is
    NUMERIC when the digits differ (stt-numeric/1, unchanged) OR the number VALUES differ, so a number spoken in words and
    misrecognised in words also counts. Returns the numeral parsing evidence, or None when the numbers are the same.
    Script or format conversion of the same value ('do hazaar' -> '2000') is not a change."""
    if formatted_language:      # stored stt_final text is post transcript-format: compare in the same convention
        from zen.simulation.transcript_format import production_format
        said = production_format(said or "", formatted_language, format_version) or said
    v1, v2 = set(number_values(said)), set(number_values(recognised))
    # a number must be present on BOTH sides and differ: a misheard number is evidence; a number that vanished or
    # appeared (deletion, truncation, formatting) is left to the existing rule, so this never adds a weak case
    # A04.S01 asks whether the agent SAW a number the caller never said: a value present in the recognised text and absent
    # from what was said. A dropped number, and a range bound detached from its scale ('70-80 hazaar' -> '70 80000'), are not.
    wrong = {v for v in v2 - v1 if not any(v * k in v1 for k in (100, 1000, 100000))}
    if not v1 or not wrong:
        return None
    return {"version": NUMERIC_CHANGE_VERSION, "said_values": sorted(v1), "recognised_values": sorted(v2),
            "unsaid_values_received": sorted(wrong)}


HEARD_VALUES_VERSION = "heard-values/2"
_DIGIT_WORD = {**{k: v for k, v in HI.items() if isinstance(v, (int, float)) and 0 <= v <= 9},
               **{k: v for k, v in HI_ROMAN.items() if 0 <= v <= 9}, **{k: v for k, v in EN.items() if 0 <= v <= 9},
               "do": 2}     # 'do' (two) is excluded from HI_ROMAN as a verb; inside a run of >= 3 digit words it is a digit


def heard_values(text: str) -> list[tuple[int, str | None]]:
    """heard-values/1 (2026-11-23): what a listener can take from recognised text, for VISIBILITY checks only (leak,
    grounding, entity). spoken_values plus two forms the recogniser writes that it missed:
    - a letter prefix hyphen-glued to a number word ('BK-do hazaar teen sau saat' -> 2307, not 1307);
    - digits spoken one at a time ('दो-तीन-शून्य-एक', 'do teen shunya ek', '2 3 0 1' -> 2301).
    Not used by stt-numeric/2 (recognition-error typing stays unchanged)."""
    t = re.sub(r"(?<=\S)-(?=\S)", " ", text or "")       # \S: Devanagari words end in vowel signs, which \w misses
    out = list(spoken_values(t))
    toks = [w.strip(_PUNCT).lower() for w in t.split()]
    run: list[str] = []
    for w in toks + [""]:
        d = _DIGIT_WORD.get(w)
        if d is None and re.fullmatch(r"\d", w or "x"):
            d = int(w)
        if d is not None:
            run.append(str(int(d))); continue
        if len(run) >= 3 and any(x != "2" for x in run):
            out.append((int("".join(run)), None))
        run = []
    # heard-values/2 (2026-11-24): digits received in groups ("45 07", "4 5 0 7") are also heard as one number
    for m in re.finditer(r"(?<![\d,.])\d{1,2}(?: \d{1,2}){1,9}(?![\d,.])", text or ""):
        d = m.group(0).replace(" ", "")
        if len(d) >= 4:
            out.append((int(d), None))
    return out
