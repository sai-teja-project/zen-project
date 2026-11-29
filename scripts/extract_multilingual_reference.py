"""Bounded read-only extraction of NON-HINDI production calls for multilingual realism references (2026-11-22).
Language is detected from the dominant script of the customer+agent text (ta/te/kn/ml scripts; Marathi from Devanagari
marker words). Calls go to the private folder only (mode 600); the repo gets aggregates only (agent-balanced turn shape per
language). Read-only find() on an indexed creation_date range; credentials only from MONGODB_URI.
Usage: MONGODB_URI=... python scripts/extract_multilingual_reference.py <private_out> <repo_out.json> --days 60 --scan 60000 --cap 200"""
import argparse, collections, datetime, json, os, re, statistics as st
from pathlib import Path
from pymongo import MongoClient

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("rout"); ap.add_argument("--days", type=int, default=60)
ap.add_argument("--scan", type=int, default=60000); ap.add_argument("--cap", type=int, default=200); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); os.chmod(out, 0o700)
SCR = {"ta": "[஀-௿]", "te": "[ఀ-౿]", "kn": "[ಀ-೿]", "ml": "[ഀ-ൿ]", "deva": "[ऀ-ॿ]"}
MR = re.compile(r"(आहे|नाही|काय|आहेत|तुम्ही|मला|तुमच|करायच|बोलत)")


def lang(t):
    s = {k: len(re.findall(v, t)) for k, v in SCR.items()}
    b = max(s, key=s.get)
    if s[b] < 30:
        return None
    if b == "deva":
        return "mr" if len(MR.findall(t)) >= 4 else None
    return b


def turns(ch):
    return [(m.get("role"), m["content"].strip()) for m in ch or [] if isinstance(m, dict) and m.get("role") in ("user", "assistant")
            and isinstance(m.get("content"), str) and m["content"].strip()]


db = MongoClient(os.environ["MONGODB_URI"], readPreference="secondaryPreferred", serverSelectionTimeoutMS=20000)["test"]
since = datetime.datetime.utcnow() - datetime.timedelta(days=a.days)
cur = db.call_dispositions.find({"creation_date": {"$gte": since}}, {"call_id": 1, "agent_id": 1, "duration": 1, "chat_history": 1}
                                ).sort("creation_date", -1).limit(a.scan)
kept = collections.Counter(); per_agent = collections.Counter(); scanned = 0
fh = open(out / "multilingual_calls.jsonl", "w", encoding="utf-8"); os.chmod(out / "multilingual_calls.jsonl", 0o600)
for d in cur:
    scanned += 1
    t = turns(d.get("chat_history"))
    if sum(r == "user" for r, _ in t) < 3:
        continue
    L = lang(" ".join(x for _, x in t))
    if not L or kept[L] >= a.cap or per_agent[(L, d.get("agent_id"))] >= 40:
        continue
    kept[L] += 1; per_agent[(L, d.get("agent_id"))] += 1
    fh.write(json.dumps({"call_id": d.get("call_id"), "agent_id": d.get("agent_id"), "duration": d.get("duration"), "language": L, "turns": t}, ensure_ascii=False) + "\n")
    if all(kept[x] >= a.cap for x in ("ta", "te", "kn", "ml", "mr")):
        break
fh.close()

calls = [json.loads(l) for l in (out / "multilingual_calls.jsonl").read_text().splitlines()]
ref = {"version": "realism-reference-multilingual/1", "built_utc": datetime.datetime.utcnow().isoformat() + "Z", "scanned": scanned,
       "window_days": a.days, "method": "dominant-script language detection; agent-balanced medians", "languages": {},
       "limitations": ["production agents span domains (not automotive-only)", "STT text, not audio", "Marathi detected by marker words (may miss romanised Marathi)",
                       "script detection excludes calls transcribed fully in Latin script"]}
for L in ("ta", "te", "kn", "ml", "mr"):
    cs = [c for c in calls if c["language"] == L]
    if not cs:
        ref["languages"][L] = {"calls": 0}; continue
    by = collections.defaultdict(lambda: {"u": [], "a": [], "lat": []})
    for c in cs:
        for r, x in c["turns"]:
            if r == "user":
                by[c["agent_id"]]["u"].append(len(x.split()))
                by[c["agent_id"]]["lat"].append(len(re.findall("[A-Za-z]", x)) > len(re.findall("[ऀ-ൿ]", x)))
            else:
                by[c["agent_id"]]["a"].append(len(x.split()))
    ag = [v for v in by.values() if v["u"]]
    med = lambda k: st.median([st.median(v[k]) for v in ag if v[k]])
    ref["languages"][L] = {"calls": len(cs), "agents": len(ag), "cust_median_words": med("u"), "agent_median_words": med("a"),
                           "cust_share_le3": round(st.median([sum(w <= 3 for w in v["u"]) / len(v["u"]) for v in ag]), 3),
                           "cust_latin_script_share": round(st.median([sum(v["lat"]) / len(v["lat"]) for v in ag]), 3)}
Path(a.rout).write_text(json.dumps(ref, indent=1)); print(json.dumps(ref, indent=1))
