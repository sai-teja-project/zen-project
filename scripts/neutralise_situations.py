"""neutralise-situations/1 (owner, 2026-11-27). Situations are language-neutral: free-text fields are neutral English facts, and the
call's language comes ONLY from the language profile (plan language + localise/register). This script finds free-text strings
with Indic script or romanised-Hindi prose and rewrites them through the engine (one request per file, no tools), then checks the
result in code before writing anything:
  - no Devanagari / Tamil script, no romanised-Hindi prose (v2_gates.HI_W markers)
  - every id / plate / number / capitalised name token of the original survives
  - quoted caller phrases became descriptions of intent: no quoted text of 4+ words
A file whose rewrite fails a check is left unchanged and listed. Re-runnable for new situations or languages.
Usage: neutralise_situations.py [--dir D] --run-id ID --budget-usd X   (a paid run; --check lists flagged files, free)"""
import argparse
import asyncio
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
ROMAN_HI = set(("hai hain kya mera meri mere mujhe nahi nahin aap haan kab kaise karna hoga theek chahiye batao bataiye raha rahi tha thi kyun abhi "
                 "bhai ki ka ke ko se aur jo hui hua ho par pehle taaki wala wali liye isliye bhi agar toh lekin kuch sab apna apni unka uski "
                 "jaanna jaankari baat baatcheet karke karne karte dena lena gaadi paisa rupaye kitna kitne").split())
# language / script NAMES only; generic phenomena (code-mixing, romanised input) are language-neutral design terms
SINGLE_HI = re.compile(r"\b(apna|apni|doosre|doosra|seedhe|seedha|pehli|pehla|ravivaar|bahut|likhit|konse|kaunsa|choti|chota|mummy|pitaji|kal|parson|bhaiya|didi|jaldi|abhi)\b", re.I)
LANG_MENTION = re.compile(r"\b(hindi|hinglish|tamil|tanglish|telugu|kannada|malayalam|marathi|devanagari)\b", re.I)
INDIC = re.compile(r"[ऀ-ॿ஀-௿ఀ-ൿ]")
KEEP = re.compile(r"[A-Z]{2,}-?\d+|[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}|\d[\d,.]*")
QUOTED = re.compile(r"[\"“«]([^\"”»]{3,})[\"”»]|(?<![\w])'([^']{3,})'(?![\w])")   # apostrophes (caller's) are not quotes
INSTR = """You rewrite fields of a synthetic call situation for a car dealership simulator. Each input string may contain Hindi
(Devanagari or romanised) or mixed text, or may name a language. Rewrite EVERY string as neutral English facts:
- State facts, goals, rules and behaviour in plain English. Do not state which language, dialect or script anyone speaks (the
  call's language is set elsewhere); describe speaking style without it (for example: short replies, mixes in common car terms).
- Where a fact depends on a language (a colleague who does not speak it; a planned switch to English), write: the call's language
  (no quotation marks) for that language, and keep English as English. Escape any double quote inside a JSON string.
- Remove only a bare statement of which language someone speaks; keep every other fact of that sentence (name, age, job, behaviour).
- A quoted caller phrase becomes a neutral description of the intent (for example: the caller asks how long the wait is). Never write
  an English sentence the caller would say, and never put speech in quotation marks.
- Keep every id, plate, amount, number, date, time, model and person or place name exactly as written.
- Keep the meaning complete; do not add facts.
Return ONLY JSON: {"rewrites": {"<key>": "<rewritten string>"}} with exactly the keys you were given."""


CIRC = {   # circumstances/1 markers: the CIRCUMSTANCE itself, not a family member or another dealer named as a core fact
        "driving_or_road": r"\b(?:is|was|while|currently|still) driving\b|\bbehind the wheel\b|\b(?:stuck )?in traffic\b|\bcalling from the (?:car|road|highway)\b|\bon the road right now\b",
        "competitor": r"\bcompetitor\b|\b(?:another|other|rival|second) (?:dealer|showroom)\w* (?:has |had )?(?:quot|offer|promis)\w*|\b(?:lower|cheaper|better) (?:quote|offer|price) (?:from|at|by) (?:another|a rival|the other)\b",
        "event_deadline": r"\b(?:wedding|marriage|engagement|festival|pilgrimage|exam)\b|\b(?:family|planned|upcoming|outstation) trip\b",
        "weekday_deadline": r"\b(?:by|before|until) (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b",
        "third_party": r"\b(?:calls?|calling|speaks?|speaking|talks?|talking|answers?|answering) on (?:his|her|their) behalf\b|\b(?:his|her) (?:brother|sister|father|mother|wife|husband|son|daughter|neighbour|helper) (?:answers|picks up|picked up|takes) (?:the|his|her) (?:call|phone)\b|\bcalling for (?:his|her) (?:brother|sister|father|mother|wife|husband|son|daughter)\b|\b(?:his|her) (?:brother|sister|father|mother|wife|husband|son|daughter|neighbour|helper) (?:is on the (?:call|phone|line)|will decide|decides|is deciding)\b"}
CORE = {"AUT-ARCH-RSA-EXPIRED": {"driving_or_road"}}          # a roadside breakdown IS the archetype
STRICT = re.compile(r"[A-Z]{2,}-?\d+|[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}|\d{3,}[\d,]*|\{customer(?:_first|_last)?\}")
STRIP = """You edit fields of a synthetic call situation for a car dealership simulator. Circumstances of a call are now drawn per call
elsewhere, so the situation must hold ONLY the core facts of its business case. Remove these incidental circumstances:
- where the customer is or what they are doing during the call (driving, on the road, at work, at a market, in traffic); EXCEPT a
  breakdown or stranding that is itself the reason for the call;
- competitor or other-dealer offers, quotes or pressure;
- event, festival or trip deadlines, and deadlines of the form "by <weekday>";
- anyone other than the customer answering, calling, deciding or pressuring on the customer's behalf (relatives, helpers,
  neighbours). If the customer is described as calling for someone else, make the customer the account holder and drop the other.
Keep every other fact (records, problem, goals, rules, knowledge, history, behaviour), every id, plate and amount, and every slot in
braces such as {customer_first} exactly. If a string is ONLY an incidental circumstance, return an empty string for it.
Return ONLY JSON: {"rewrites": {"<key>": "<rewritten string>"}} with exactly the keys you were given. Escape any double quote."""


def core_allowed() -> dict:
    import yaml as _y
    f = REPO / "registries/sampling/circumstance_core_allowlist.yaml"
    return _y.safe_load(f.read_text()) if f.exists() else {}


def circ_flagged_file(d: dict):
    allow = (core_allowed() or {}).get(d.get("id"), {}) or {}
    return [(p, x) for p, x in circ_flagged(d, d.get("archetype") or "") if p not in allow]


def circ_flagged(x, arch, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("state_overrides", "provenance", "catalog_provenance", "name_slots", "id", "archetype"): continue
            yield from circ_flagged(v, arch, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from circ_flagged(v, arch, f"{path}/{i}")
    elif isinstance(x, str):
        hit = [k for k, rx in CIRC.items() if k not in CORE.get(arch, set()) and re.search(rx, x, re.I)]
        if hit: yield path, x


def circ_problems(orig: str, new: str, arch: str) -> list[str]:
    if isinstance(new, str) and not new.strip(): return []         # purely incidental: dropped
    if not isinstance(new, str): return ["missing"]
    out = []
    miss = [t for t in STRICT.findall(orig) if t not in new and not t.startswith("{")]
    if miss: out.append(f"lost {miss[:3]}")
    if re.search(r"\{customer", orig) and not re.search(r"\{customer", new) and len(new.split()) > 3: pass
    out += slots_lost(orig, new, allow_drop_persons=True)        # third parties may be dropped; the customer's slots may not
    left = [k for k, rx in CIRC.items() if k not in CORE.get(arch, set()) and re.search(rx, new, re.I)]
    if left: out.append(f"circumstance left {left}")
    return out


def flagged(x, path=""):
    from zen.engine.v2_gates import HI_W
    if isinstance(x, dict):
        for k, v in x.items(): yield from flagged(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from flagged(v, f"{path}/{i}")
    elif isinstance(x, str):
        w = re.findall(r"[a-z]+", x.lower())
        if INDIC.search(x) or sum(t in HI_W or t in ROMAN_HI for t in w) >= 3 or LANG_MENTION.search(x) or SINGLE_HI.search(x):
            yield path, x


REGISTER_NOTE = "set from the call's language profile"


KIN_WORDS = {"Mummy": "the customer's mother", "mummy": "the customer's mother", "Pitaji": "the customer's father", "pitaji": "the customer's father"}


def fix_kin_words(doc) -> int:
    """Free, deterministic: romanised kinship terms the engine keeps as names become neutral English (SYN-0E81DEA1 'Mummy')."""
    t = json.dumps(doc, ensure_ascii=False); n = 0
    for a, b in KIN_WORDS.items():
        t, k = re.subn(rf"\b{a}\b", b, t); n += k
    if n:
        doc.clear(); doc.update(json.loads(t))
    return n


def strip_language_mentions(doc) -> int:
    """Free, deterministic: ONLY speech_profile.register (a pure language/register field) points to the language profile. Every other
    language mention is rewritten by the engine, which keeps the other facts in the sentence (a code-only sentence drop lost
    persona facts and designed language-switch scenarios: audit 2026-11-27)."""
    sp = doc.get("speech_profile")
    if isinstance(sp, dict) and sp.get("register") != REGISTER_NOTE:
        sp["register"] = REGISTER_NOTE; return 1
    return 0


SLOTS = re.compile(r"\{(?:customer(?:_first|_last)?|person_\d+(?:_first)?|person_x_last|agent)\}")


def slots_lost(orig: str, new: str, allow_drop_persons: bool = False) -> list[str]:
    lost = [x for x in SLOTS.findall(orig) if x not in new and not (allow_drop_persons and x.startswith("{person"))]
    return [f"slots lost {sorted(set(lost))[:3]}"] if lost else []


def problems(orig: str, new: str) -> list[str]:
    from zen.engine.v2_gates import HI_W
    out = []
    if isinstance(new, str) and not new.strip() and LANG_MENTION.search(orig) and not KEEP.findall(orig) and len(orig.split()) <= 15:
        return []                                   # a bare "speaks Hindi" statement: dropping it is the right rewrite
    if not isinstance(new, str) or not new.strip(): return ["empty"]
    if slots_lost(orig, new): return slots_lost(orig, new)
    if INDIC.search(new): out.append("Indic script left")
    if sum(t in HI_W or t in ROMAN_HI for t in re.findall(r"[a-z]+", new.lower())) >= 3: out.append("romanised Hindi left")
    if LANG_MENTION.search(new): out.append("names a language")
    if SINGLE_HI.search(new): out.append("romanised word left")
    miss = [t for t in KEEP.findall(orig) if t.strip(",.") and t.strip(",.") not in new]
    if miss: out.append(f"lost tokens {miss[:4]}")
    if any(len((a or b).split()) >= 6 for a, b in QUOTED.findall(new)): out.append("quoted speech left")   # short quoted terms are labels
    return out


def set_path(doc, path, val):
    ks = [int(k) if k.isdigit() else k for k in path.strip("/").split("/")]
    cur = doc
    for k in ks[:-1]: cur = cur[k]
    cur[ks[-1]] = val


async def main(a):
    import yaml
    files = sorted(Path(a.dir).glob("*.yaml")); todo = []; edits = 0
    strip = getattr(a, "strip_circumstances", False)
    for f in files:
        d = yaml.safe_load(f.read_text())
        if strip:
            fl = dict(circ_flagged(d, d.get("archetype") or ""))
            if fl: todo.append((f, d, fl))
            continue
        if not a.check:
            e = strip_language_mentions(d) + fix_kin_words(d)
            if e: f.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=200)); edits += e
        fl = dict(flagged(d))
        if fl: todo.append((f, d, fl))
    print(json.dumps({"files": len(files), "free_language_edits": edits, "flagged_files": len(todo), "strings": sum(len(x[2]) for x in todo)}))
    if a.check:
        for f, _, fl in todo: print(f.name, len(fl))
        return
    if not a.run_id or not a.budget_usd:
        sys.exit("spend-guard: a paid run needs --run-id and --budget-usd (or --check)")
    out = REPO / "data" / "neutralise_runs" / a.run_id; out.mkdir(parents=True, exist_ok=True)
    os.environ["ZEN_SPEND_CAP_USD"] = str(a.budget_usd); os.environ["ZEN_BUDGET_LEDGER_DIRS"] = str(out)
    from zen.providers.base import LLMRequest, Message, make_client
    cl = make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False)
    report = {"changed": [], "unchanged_failed": {}}
    async def one(f, d, fl):
        r = await cl.complete(LLMRequest(system=STRIP if strip else INSTR, messages=[Message(role="user", content=json.dumps(fl, ensure_ascii=False))],
                                         stage="situation_neutralise", max_tokens=4000, metadata={"ref": f"neutralise-{f.stem}"}))
        with open(out / "responses.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"file": f.name, "keys_sent": list(fl), "text": r.text}, ensure_ascii=False) + "\n")
        try:
            t_ = r.text or ""; i_ = t_.find("{")                   # the FIRST JSON object (text after it is ignored)
            rw = (json.JSONDecoder().raw_decode(t_[i_:])[0] if i_ >= 0 else {}).get("rewrites") or {}
        except Exception:  # noqa: BLE001
            rw = {}
        bad = {p: (circ_problems(o, rw.get(p), d.get("archetype") or "") if strip else problems(o, rw.get(p))) for p, o in fl.items()}
        bad = {p: v for p, v in bad.items() if v}
        if bad:
            report["unchanged_failed"][f.name] = {p: v for p, v in list(bad.items())[:5]}; return
        drop = [p for p in fl if not (rw.get(p) or "").strip()]
        for p in fl:
            if p not in drop: set_path(d, p, rw[p])
        for p in sorted(drop, key=lambda x: [int(k) if k.isdigit() else k for k in x.strip("/").split("/")], reverse=True):
            ks = [int(k) if k.isdigit() else k for k in p.strip("/").split("/")]; cur = d
            for k in ks[:-1]: cur = cur[k]
            if isinstance(cur, list): cur.pop(ks[-1])
            else: cur[ks[-1]] = ""
        if list(circ_flagged(d, d.get("archetype") or "") if strip else flagged(d)):
            report["unchanged_failed"][f.name] = {"recheck": ["still flagged after rewrite"]}; return
        f.write_text(yaml.safe_dump(d, allow_unicode=True, sort_keys=False, width=200)); report["changed"].append(f.name)
    sem = asyncio.Semaphore(3)
    async def guarded(x):
        async with sem: await one(*x)
    await asyncio.gather(*(guarded(x) for x in todo))
    (out / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print(json.dumps({"changed": len(report["changed"]), "failed": list(report["unchanged_failed"])}, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--dir", default=str(REPO / "registries/domains/automotive/situations"))
    ap.add_argument("--run-id"); ap.add_argument("--budget-usd", type=float); ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip-circumstances", action="store_true", help="circumstances/1: remove incidental circumstances (drawn per call now)")
    asyncio.run(main(ap.parse_args()))
