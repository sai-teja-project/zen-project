"""stt-channel/1 (FINAL PLAN A2, v2 generation only: ZEN_V2=1). What the recogniser delivers to the agent, per
registries/linguistic/script_policies.yaml layer `stt` (mixed_native_latin_english):
  - vernacular words in the call language's native script; English words in Latin;
  - IDs / registration numbers / codes in the records' form (canonical);
  - numbers as DIGITS (production: 92-94% of numeric customer turns are digits-only; transcript_format.py lines 17-18).
Applied in CODE to the author's recognised text (Engine W replay); romanised vernacular is not converted (no reliable
transliteration in code) but rejected by the gate. Word-level spoken confusions per language live in
registries/linguistic/stt_confusions_v2.yaml (calibrated_from_real_stt: false) and are applied only as planted conditions.
Convention, not a claim about any particular STT engine."""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

import yaml

VERSION = "stt-channel/1"
# a run of number words becomes digits if its value is >= 10 or a unit follows ("एक बात" stays words; "एक बजे" -> "1 बजे")
UNITS = re.compile(r"^(rupaye|rupay|rupees|rs|रुपये|रुपए|रुपया|ரூபாய்|baje|बजे|மணி|din|दिन|நாள்|km|किलोमीटर|கிலோமீட்டர்|ghante|घंटे|"
                   r"minute|मिनट|நிமிஷம்|hazaar|हज़ार|हजार|lakh|लाख|saal|साल|வருஷம்|tarikh|तारीख|தேதி)$", re.I)


def _val(tokens: list[str]) -> int | None:
    from zen.validation.spoken_numbers import heard_values
    hv = heard_values(" ".join(tokens))
    return max(v for v, _ in hv) if hv else None


SCALES = {"hundred", "thousand", "lakhs", "million",            # owner B3 review 7: English scale words ("two thousand five hundred" -> 2500)
          "sau", "so", "hazaar", "hazar", "lakh", "lac", "crore", "karod", "सौ", "हज़ार", "हजार", "लाख", "करोड़", "நூறு", "ஆயிரம்", "லட்சம்", "கோடி"}


def _clean(tok: str) -> str:
    return re.sub(r"[^\w\u0900-\u0DFF]", "", tok)


def _is_num_word(tok: str) -> bool:
    return not re.search(r"\d", tok) and (tok.lower() in SCALES or _val([tok]) is not None)


# number-homographs/1 (owner fix 7, 2026-11-28): romanised number words that are also ordinary words. They are numbers only next to
# another number word, a digit, a scale or a unit, and never after a possessive / "dono" / "ek" or before "mein" (saath = with).
NUM_HOMOGRAPHS = {"saath": 60, "sath": 60, "sat": 7, "nau": 9, "das": 10, "bees": 20, "tees": 30, "chalis": 40, "sau": 100}
HOMO_BLOCK_BEFORE = {"ke", "ki", "mere", "meri", "tere", "unke", "aapke", "apne", "uske", "iske", "inke", "hamare", "dono", "ek", "sab",
                     "sabke", "kiske", "kisi"}
HOMO_BLOCK_AFTER = {"mein", "me", "main", "hi", "hai", "ho", "chal", "chalo", "rehna", "raho", "liya", "le", "lekar", "de"}
HOMO_UNITS = re.compile(r"^(hazaar|hazar|lakh|lac|crore|rupaye|rupaiye|rupees|rs|km|kilometre|kilometer|saal|mahine|din|minute|baje|"
                        r"ghante|percent|tak|se|\d+)$", re.I)


def _homograph_is_number(prev: str, tok: str, nxt: str) -> bool:
    p, n = prev.lower(), nxt.lower()
    if p in HOMO_BLOCK_BEFORE or n in HOMO_BLOCK_AFTER: return False
    return bool(HOMO_UNITS.match(n) or (p and (_is_num_word(p) or re.search(r"\d", p))) or (n and _is_num_word(n)))


def _digit_share(language: str | None) -> float:
    """stt-confusions/1 number phrasing (code-only production aggregate): share of numbers the recogniser writes as digits."""
    import json as _j
    from pathlib import Path as _P
    f = _P(__file__).resolve().parents[3] / "registries/linguistic/production_aggregates/stt_confusion_pairs_v1.json"
    try:
        return float(_j.loads(f.read_text())["number_phrasing"][(language or "hi-IN").split("-")[0]]["digit_share"])
    except Exception:  # noqa: BLE001
        return 1.0


def keep_as_words(text: str, language: str | None) -> bool:
    """deterministic per turn: about (1 - digit_share) of number-bearing turns keep their number words, as production ASR does."""
    import hashlib as _h
    return (int(_h.sha256((text or "").encode()).hexdigest()[:6], 16) % 1000) / 1000 >= _digit_share(language)


def digits(text: str) -> tuple[str, list[str]]:
    """Number words -> digits (greedy longest runs). Returns (text, changes)."""
    toks = (text or "").split(); out, changes, i = [], [], 0
    while i < len(toks):
        if not _is_num_word(re.sub(r"[^\wऀ-෿]", "", toks[i])):
            out.append(toks[i]); i += 1; continue
        j = i
        while j < len(toks) and _is_num_word(re.sub(r"[^\wऀ-෿]", "", toks[j])):
            j += 1
        run = [re.sub(r"[^\wऀ-෿]", "", t) for t in toks[i:j]]
        prev_ = _clean(out[-1]) if out else ""; next_ = _clean(toks[j]) if j < len(toks) else ""
        if any(r.lower() in NUM_HOMOGRAPHS for r in run) and (
                (len(run) == 1 and not _homograph_is_number(prev_, run[0], next_)) or
                (run[0].lower() == "ek" and run[-1].lower() in ("saath", "sath")) or prev_.lower() in HOMO_BLOCK_BEFORE):
            out += toks[i:j]; i = j; continue                 # number-homographs/1: the ordinary word ("ke saath", "ek saath")
        v = _val(run)
        if out and v is not None:                       # an ambiguous multiplier before a scale ("do lakh"): take it if it raises the value
            prev = _clean(out[-1]); pv = _val([prev] + run) if not re.search(r"\d", prev) else None
            if pv is not None and pv > v:
                out.pop(); run = [prev] + run; v = pv
        nxt = re.sub(r"[^\wऀ-෿]", "", toks[j]) if j < len(toks) else ""
        if v is not None and (v >= 10 or UNITS.match(nxt)):
            tail = re.sub(r"^[\wऀ-෿]+", "", toks[j - 1])          # keep trailing punctuation of the run
            mk = MARK if any(r.lower() in SCALES for r in run) else ""        # scale-word conversion: may merge with its remainder
            out.append(f"{mk}{v}{mk}{tail}"); changes.append(f"{' '.join(toks[i:j])} -> {v}")
        else:
            out += toks[i:j]
        i = j
    return " ".join(out), changes


def record_form(text: str, records: list[str]) -> tuple[str, list[str]]:
    """Spaced / hyphen-variant spellings of known record IDs ('MH 12 AB 1234', 'jc 4471') -> the records' form."""
    out, changes = text or "", []
    for rid in sorted({r for r in records if r and re.search(r"\d", r) and re.search(r"[A-Za-z]", r)}, key=len, reverse=True):
        core = re.sub(r"[^A-Za-z0-9]", "", rid)
        pat = r"(?<![A-Za-z0-9])" + r"[\s\-]*".join(map(re.escape, core)) + r"(?![A-Za-z0-9])"
        new = re.sub(pat, rid, out, flags=re.I)
        if new != out:
            changes.append(f"-> {rid}"); out = new
    return out, changes


SCALE_VAL = {"crore": 10**7, "karod": 10**7, "करोड़": 10**7, "கோடி": 10**7, "lakh": 10**5, "lac": 10**5, "लाख": 10**5, "லட்சம்": 10**5,
             "hazaar": 1000, "hazar": 1000, "हज़ार": 1000, "हजार": 1000, "ஆயிரம்": 1000, "sau": 100, "सौ": 100, "நூறு": 100}
_SC = "|".join(sorted(map(re.escape, SCALE_VAL), key=len, reverse=True))
_CHAIN = re.compile(rf"(?<![\w.])((?:\d+(?:\.\d+)?\s*(?:{_SC})\s*)+)(\d+(?![\d.]))?", re.I)


def digit_scales(text: str) -> tuple[str, list[str]]:
    """'2 lakh' -> 200000, '2 lakh 50 hazaar' -> 250000, '1.5 lakh' -> 150000, '5 hazaar 500' -> 5500 (digits already written)."""
    changes = []
    def rep(m):
        tot = 0.0
        for n, sc in re.findall(rf"(\d+(?:\.\d+)?)\s*({_SC})", m.group(1), re.I):
            tot += float(n) * SCALE_VAL[sc.lower() if sc.lower() in SCALE_VAL else sc]
        if m.group(2): tot += int(m.group(2))
        v = str(int(round(tot))); changes.append(f"{m.group(0).strip()} -> {v}")
        return MARK + v + MARK + (" " if m.group(0).endswith(" ") and not m.group(2) else "")
    return _CHAIN.sub(rep, text or ""), changes


MARK = "\u2063"          # invisible separator: marks numbers produced by a scale-word conversion (removed before output)


def merge_amounts(text: str) -> str:
    """Merge a round amount with the remainder that follows it ONLY when both came from scale-word conversions
    ('2 lakh pachaas hazaar' -> 200000 50000 -> 250000); ordinary adjacent numbers ('100 5 minute') are left alone."""
    def rep(m):
        a, b = m.group(1), m.group(2); z = len(a) - len(a.rstrip("0"))
        return MARK + str(int(a) + int(b)) + MARK if z >= len(b) and int(a) >= 100 else m.group(0)
    prev = None
    while prev != text:
        prev = text; text = re.sub(MARK + r"(\d+)" + MARK + " " + MARK + r"(\d+)" + MARK, rep, text)
    return text.replace(MARK, "")


MULT = {"ek": 1, "do": 2, "teen": 3, "tin": 3, "char": 4, "chaar": 4, "paanch": 5, "panch": 5, "chhe": 6, "chhah": 6, "saat": 7, "aath": 8,
        "nau": 9, "das": 10, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5, "पांच": 5, "छह": 6, "छः": 6, "सात": 7, "आठ": 8, "नौ": 9, "दस": 10}
FRACTION = {"sava": 0.25, "savaa": 0.25, "सवा": 0.25, "saadhe": 0.5, "sadhe": 0.5, "saade": 0.5, "साढ़े": 0.5, "साढे": 0.5,
            "paune": -0.25, "पौने": -0.25}
WHOLE = {"dhai": 2.5, "dhaai": 2.5, "ढाई": 2.5, "dedh": 1.5, "derh": 1.5, "डेढ़": 1.5, "डेढ": 1.5,
         # owner fix 5 (2026-12-01): Tamil fractions before a scale word ("அரை லட்சம்" = 50000)
         "அரை": 0.5, "arai": 0.5, "ஒன்றரை": 1.5, "onnarai": 1.5, "ஒண்ணரை": 1.5, "இரண்டரை": 2.5, "ரெண்டரை": 2.5, "rendarai": 2.5}
_FR = "|".join(sorted(map(re.escape, FRACTION), key=len, reverse=True)); _WH = "|".join(sorted(map(re.escape, WHOLE), key=len, reverse=True))


def fractions(text: str) -> tuple[str, list[str]]:
    """'sava do lakh' -> 225000, 'saadhe teen lakh' -> 350000, 'paune do lakh' -> 175000, 'dhai lakh' -> 250000,
    'dedh hazaar' -> 1500 (before number words, so 'do lakh' is never read first)."""
    changes = []
    def num(tok):                                     # small multipliers after sava/saadhe/paune ('do' alone is ambiguous elsewhere)
        return int(tok) if tok.isdigit() else MULT.get(tok.lower(), MULT.get(tok)) or _val([tok])
    def rep_fr(m):
        n = num(m.group(2)); sc = SCALE_VAL.get(m.group(3).lower(), SCALE_VAL.get(m.group(3)))
        if n is None or sc is None: return m.group(0)
        v = str(int(round((n + FRACTION[m.group(1).lower() if m.group(1).lower() in FRACTION else m.group(1)]) * sc)))
        changes.append(f"{m.group(0)} -> {v}"); return MARK + v + MARK
    def rep_wh(m):
        sc = SCALE_VAL.get(m.group(2).lower(), SCALE_VAL.get(m.group(2)))
        v = str(int(round(WHOLE[m.group(1).lower() if m.group(1).lower() in WHOLE else m.group(1)] * sc)))
        changes.append(f"{m.group(0)} -> {v}"); return MARK + v + MARK
    t = re.sub(rf"(?<!\w)({_FR})\s+(\S+)\s+({_SC})(?!\w)", rep_fr, text or "", flags=re.I)
    t = re.sub(rf"(?<!\w)({_WH})\s+({_SC})(?!\w)", rep_wh, t, flags=re.I)
    return t, changes


RANGE_SEP = r"(\s*[-–—]\s*|\s+(?:से|se|to|ya|या|அல்லது)\s+)"


def _num1(tok: str) -> float | None:
    """one token as a number: digits, a whole fraction word (dhai, அரை), a small multiplier, or a number word."""
    if re.fullmatch(r"\d+(?:\.\d+)?", tok): return float(tok)
    for d in (WHOLE, MULT):
        if tok in d or tok.lower() in d: return float(d.get(tok, d.get(tok.lower())))
    v = _val([tok]); return float(v) if v is not None else None


def ranges(text: str) -> tuple[str, list[str]]:
    """number-ranges/1 (owner fix 5, GOLD-T5 008 E33): a range of two numbers sharing one scale word takes the scale on BOTH ends:
    'पंद्रह-सोलह हज़ार' -> '15000-16000', 'पंद्रह से सोलह हज़ार' -> '15000 से 16000', 'दो-ढाई लाख' -> '200000-250000'."""
    changes = []
    def rep(m):
        a, sep, b, sc = m.group(1), m.group(2), m.group(3), m.group(4)
        va, vb = _num1(a), _num1(b); s_ = SCALE_VAL.get(sc.lower(), SCALE_VAL.get(sc))
        if va is None or vb is None or s_ is None or not (0 < va < 1000 and 0 < vb < 1000): return m.group(0)
        x, y = str(int(round(va * s_))), str(int(round(vb * s_)))
        out = MARK + x + MARK + ("-" if sep.strip() in ("-", "–", "—") else sep) + MARK + y + MARK
        changes.append(f"{m.group(0)} -> {x}-{y}"); return out
    t = re.sub(rf"(?<![\w.])(\S+?){RANGE_SEP}(\S+)\s+({_SC})(?!\w)", rep, text or "", flags=re.I)
    return t, changes


def channel(text: str, language: str, records: list[str]) -> tuple[str, list[str]]:
    t, c1 = record_form(text, records)
    if keep_as_words(text, language) and not c1:              # stt-confusions/1 number phrasing: ~5% of turns keep number words
        return t, c1
    t, cr = ranges(t)                                         # owner fix 5: ranges before fractions/scales (both ends scaled)
    t, cf = fractions(t)
    t, c0 = digit_scales(t)
    t, c2 = digits(t)
    t = merge_amounts(t)
    return t, c1 + cr + cf + c0 + c2


def script_issues(text: str, language: str) -> list[str]:
    """Gate: romanised vernacular in the STT layer (policy: romanized_vernacular forbidden)."""
    from zen.evaluation.language_checks import analyze
    return [x for x in analyze(text or "", language).script_violations() if "romanised" in x]


@lru_cache(maxsize=1)
def confusions() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/linguistic/stt_confusions_v2.yaml").read_text())


def confuse(value: str, language: str, k: int = 0) -> str | None:
    """Planted STT confusion on an entity value (deterministic: the k-th applicable rule); None if no rule applies.
    Numbers: only a whole spoken group is confused -- the value itself (< 100), or the thousands / lakhs group of a round
    amount (15000 'पंद्रह हज़ार' <-> 50000 'पचास हज़ार'). Dates, ids and other strings: word pairs only."""
    rules = (confusions().get("languages") or {}).get(language, {}); s = str(value).strip(); cands = []
    pairs = {int(a): int(b) for a, b in (rules.get("digit_pairs") or [])}; pairs.update({b: a for a, b in list(pairs.items())})
    if re.fullmatch(r"\d+", s):
        v = int(s)
        for unit in (1, 1000, 100000):
            g, rest = divmod(v, unit)
            if g in pairs and (unit == 1 or rest == 0 or rest < unit):
                cands.append(str(pairs[g] * unit + rest))
    elif re.fullmatch(r"[A-Za-z0-9\-]*[A-Za-z][\-\s]?\d{2,}", s):   # ID or plate (BK-1042, UP19AB2014): trailing digits read in pairs from the right
        pre, dg = re.match(r"(.*?[A-Za-z][\-\s]?)(\d+)$", s).groups()
        for k in range(len(dg) - 2, -1, -2):
            g = int(dg[k:k + 2])
            if g in pairs:
                cands.append(pre + dg[:k] + f"{pairs[g]:02d}" + dg[k + 2:])
    else:
        for a, b in (rules.get("word_pairs") or []):
            if a in s: cands.append(s.replace(a, b, 1))
            elif b in s: cands.append(s.replace(b, a, 1))
    cands = [c for c in dict.fromkeys(cands) if c != s]
    return cands[k % len(cands)] if cands else None



@lru_cache(maxsize=1)
def production_formats() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/linguistic/stt_production_formats.yaml").read_text())


def recognition_convention(language: str) -> str:
    """v2/v3 recognition convention for the author, from the measured production formats (owner: production mix)."""
    f = (production_formats()["languages"]).get(language) or {}
    sh = target_script_share(language)
    lat, nat = round(100 * sh.get("latin", 0)), round(100 * sh.get("native", 0))
    name = {"hi-IN": "Hindi", "ta-IN": "Tamil"}.get(language, language)
    script = (f"writes {name} in Latin script (romanised) on every caller turn" if lat == 100 else
              f"writes {name} in {name} script on every caller turn, English words in Latin" if nat == 100 else
              f"writes {name} in Latin script (romanised) on {lat}% of caller turns" + (f" and in {name} script on about {nat}%" if nat >= 5 else ""))
    return ("RECOGNISER OUTPUT CONVENTION (measured on production ASR text): the recogniser " + script + ". Numbers and identifiers "
            "come out as digits and in the records' form (\"BK-2301\", \"2500\", \"7 baje\"). No punctuation. Caller turns are short "
            f"(median {f.get('caller_words', {}).get('median', 7)} words); about {round(100 * f.get('fragment_turn_share_le2_words', 0.2))}% are one or two words, "
            f"and about {round(100 * f.get('message_split_rate', 0.1))}% of caller turns arrive split in two. \"said\" stays the speaker's actual words; "
            "\"recognised\" follows this convention on EVERY customer turn.")


def script_mode() -> str:
    from zen.simulation.opening import profile
    return (profile() or {}).get("stt_script", "production_mix")


def target_script_share(language: str) -> dict[str, float]:
    """The script mix the active profile asks for: production shares, all native, or all romanised."""
    m = script_mode()
    if m == "native": return {"latin": 0.0, "native": 1.0, "mixed": 0.0}
    if m == "romanised": return {"latin": 1.0, "native": 0.0, "mixed": 0.0}
    return dict(((production_formats()["languages"]).get(language) or {}).get("script_share") or {})


def script_of(text: str) -> str:
    n = len(re.findall(r"[\u0900-\u0DFF]", text or "")); l = len(re.findall(r"[A-Za-z]", text or ""))
    return "empty" if n + l == 0 else "native" if n >= 2 * l else "latin" if l >= 2 * n else "mixed"


def batch_script_check(turns_by_language: dict[str, list[str]]) -> dict[str, Any]:
    """Realised script share per language vs production (batch-level; tolerance from the registry). Reported, per owner decision."""
    pf = production_formats(); tol = pf["batch_tolerance"]["script_share_abs"]; out = {}
    for lang, ts in turns_by_language.items():
        ts = [t for t in ts if (t or "").strip()]
        if not ts: continue
        real = {k: sum(script_of(t) == k for t in ts) / len(ts) for k in ("latin", "native", "mixed")}
        prod = target_script_share(lang)
        dev = {k: round(real[k] - prod.get(k, 0), 3) for k in real}
        out[lang] = {"turns": len(ts), "mode": script_mode(), "realised": {k: round(v, 3) for k, v in real.items()}, "target": prod,
                     "within_tolerance": all(abs(v) <= tol for v in dev.values()), "deviation": dev}
    return out


# stt-noise-gap/1 (amendment 13c, owner 2026-11-30): production ASR shows noise as words that are simply missing, never as a marker
# (REF-2: no noise token in 43,744 hi/ta caller turns). The noise beat's [noise] marker and a hyphen-cut word next to it are dropped
# from what the agent receives; the caller's own words (customer_speech.reference_text) keep the marker as the plant's evidence.
NOISE = re.compile(r"\[noise\]", re.I)
CUT_WORD = re.compile(r"(?<!\S)[^\s\[\]]+-(?=\s|$)")


def noise_gap(text: str) -> tuple[str, int]:
    """(text with the noise marker and cut-off words removed, number of removed spans)."""
    if not NOISE.search(text or ""): return text, 0
    n = len(NOISE.findall(text)); t = NOISE.sub(" ", text)
    t, c = CUT_WORD.subn(" ", t)
    return " ".join(t.split()), n + c
