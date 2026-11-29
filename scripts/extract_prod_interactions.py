"""Read-only extraction of real multi-turn call exchanges for interaction intelligence (2026-11-20).
Runs wherever prod Mongo is reachable (e.g. a laptop with the jumphost tunnel). Credentials ONLY from the environment
(MONGODB_URI); nothing is written back to Mongo. Output is raw call text: keep it in a private folder (mode 700/600),
never in the repo. Only find() with an indexed creation_date range is used.

Quality gate ("do not learn from bad calls"): a call is kept as a GOOD exemplar source only if
  - >= 6 user turns and >= 6 assistant turns, duration 45 s .. 15 min
  - no tool/assistant error text, no repeated assistant turn (loop), no assistant turn > 60 words
  - customer never signals breakdown (repeats "hello" 3+, "samajh nahi", "kya bol rahe", "robot", "human se baat", abuse)
  - the call is not ended in the first 3 user turns
Rejected calls are still counted (with reasons) for population statistics of CUSTOMER behaviour, but never used as
agent-side exemplars.
Usage: MONGODB_URI=... python extract_prod_interactions.py <out_dir> --days 14 --limit 3000 [--lang-hint hi]"""
import argparse, collections, datetime, json, os, re, statistics as st
from pathlib import Path

from pymongo import MongoClient

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--days", type=int, default=14)
ap.add_argument("--limit", type=int, default=3000); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True); os.chmod(out, 0o700)
db = MongoClient(os.environ["MONGODB_URI"], readPreference="secondaryPreferred")["test"]
since = datetime.datetime.utcnow() - datetime.timedelta(days=a.days)
BREAK = re.compile(r"samajh nahi|समझ नहीं|kya bol rahe|क्या बोल रहे|robot|रोबोट|human|insaan|इंसान|बकवास|pagal|पागल", re.I)
ERR = re.compile(r"error|exception|timeout|traceback|null|undefined|\{\"", re.I)


def turns(ch):
    return [(m.get("role"), (m.get("content") or "").strip()) for m in ch or [] if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m.get("content").strip()]


def gate(t, dur):
    u = [x for r, x in t if r == "user"]; s = [x for r, x in t if r == "assistant"]
    why = []
    if len(u) < 6 or len(s) < 6: why.append("too_short")
    if not (45 <= (dur or 0) <= 900): why.append("duration")
    if any(ERR.search(x) for x in s): why.append("agent_error_text")
    if len(set(s)) < len(s): why.append("agent_loop")
    if any(len(x.split()) > 60 for x in s): why.append("agent_monologue")
    if any(BREAK.search(x) for x in u) or sum(1 for x in u if re.fullmatch(r"(hello|हेलो|हैलो)[\s?.!]*", x, re.I)) >= 3: why.append("customer_breakdown")
    return why


stats = collections.Counter(); uw = []; keep = 0
cur = db.call_dispositions.find({"creation_date": {"$gte": since}}, {"call_id": 1, "agent_id": 1, "duration": 1, "chat_history": 1, "creation_date": 1}
                                ).sort("creation_date", -1).limit(a.limit)
with open(out / "calls.jsonl", "w", encoding="utf-8") as fh:
    for d in cur:
        t = turns(d.get("chat_history")); why = gate(t, d.get("duration"))
        stats["calls"] += 1; stats.update(why or ["good"])
        uw += [len(x.split()) for r, x in t if r == "user"]
        fh.write(json.dumps({"call_id": d.get("call_id"), "agent_id": d.get("agent_id"), "duration": d.get("duration"),
                             "date": str(d.get("creation_date")), "quality": "good" if not why else "rejected", "reject_reasons": why,
                             "turns": t}, ensure_ascii=False) + "\n")
os.chmod(out / "calls.jsonl", 0o600)
agg = {"extracted_utc": datetime.datetime.utcnow().isoformat() + "Z", "window_days": a.days, "counts": dict(stats),
       "customer_turn_words": {"n": len(uw), "median": st.median(uw) if uw else None, "share_le3": round(sum(1 for w in uw if w <= 3) / len(uw), 3) if uw else None}}
(out / "AGGREGATES.json").write_text(json.dumps(agg, indent=1)); print(json.dumps(agg, indent=1))
