"""Production interaction intelligence, window level (2026-11-20). Input: private agent-balanced sample (raw, never in
the repo). Outputs:
  <private>/interaction_resources/  customer_behaviour windows, agent_exemplar windows, failure_recovery windows (raw text,
                                    mode 600; real data kept separate from synthetic)
  <repo_out>                         aggregates + patterns only (no conversation text)
Whole calls are never rejected: every call contributes customer-behaviour statistics; windows are judged LOCALLY.
Agents are split (salted hash) into CONDITIONING agents (exemplar retrieval) and VALIDATION agents (realism reference)
so the same source families are never used for both. Pooled statistics weight every agent equally.
Representation: chat_history 'user' = STT-recognised customer text (not audio); 'assistant' = generated agent text
(delivery/interruption not recorded in chat_history unless metadata says so).
Usage: python scripts/interaction_intel.py <private_sample.jsonl> <private_out_dir> <repo_out.json>"""
import collections, hashlib, json, os, re, statistics as st, sys
from pathlib import Path

src, pout, rout = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
pout.mkdir(parents=True, exist_ok=True); os.chmod(pout, 0o700)
REPAIR = re.compile(r"^(hello|हेलो|हैलो|haan\?|हाँ\?|kya\??|क्या\??|ji\?|जी\?)[\s?.!]*$|samajh nahi|समझ नहीं|फिर से|dobara|दोबारा|sunai nahi|सुनाई नहीं|kya bola|क्या बोला", re.I)
FRUST = re.compile(r"robot|रोबोट|बकवास|pagal|पागल|human|इंसान|insaan|manager|मैनेजर", re.I)
ERR = re.compile(r"error|exception|traceback|undefined|\{\"|null", re.I)
NUM = re.compile(r"\d|हज़ार|हजार|लाख|सौ|hazaa?r|lakh|lac\b|\bsau\b|rupay|rupee", re.I)


def split(agent):
    return "validation" if int(hashlib.sha256(f"zen-intel/1|{agent}".encode()).hexdigest()[:8], 16) % 3 == 0 else "conditioning"


def script(t):
    dev = len(re.findall(r"[ऀ-෿]", t)); lat = len(re.findall(r"[A-Za-z]", t))
    return "indic" if dev > lat else "latin" if lat else "other"


def turns(ch):
    out = []
    for m in ch or []:
        r, c = m.get("role"), m.get("content")
        if r in ("user", "assistant") and isinstance(c, str) and c.strip():
            out.append((r, c.strip()))
        elif r == "tool" or (r == "assistant" and m.get("tool_calls")):
            out.append(("tool", ""))
    return out


def phase(i, n):
    return "opening" if i < 2 else "closing" if i >= n - 2 else "middle"


def cpurpose(prev, x):
    if REPAIR.search(x): return "repair_request"
    if FRUST.search(x): return "frustration"
    if re.search(r"नहीं|nahi|nahin|no\b|मत|mat\b", x, re.I) and len(x.split()) <= 6: return "refusal_or_negative"
    if re.search(r"लेकिन|lekin|par |पर |agar|अगर|tab|तब", x, re.I): return "condition_or_objection"
    if "?" in prev and NUM.search(x): return "numeric_answer"
    if "?" in prev: return "answer"
    if len(x.split()) <= 3: return "acknowledgement"
    return "disclosure"


def apurpose(x):
    if "?" in x: return "question"
    if NUM.search(x): return "information_numeric"
    if re.search(r"धन्यवाद|dhanyavad|thank|shukriya|शुक्रिया", x, re.I): return "closing"
    return "information_or_acknowledgement"


calls = [json.loads(l) for l in src.read_text().splitlines() if l.strip()]
per_agent = collections.defaultdict(lambda: collections.defaultdict(list))
res = {"customer_behaviour": [], "agent_exemplar": [], "failure_recovery": []}
meta_keys = collections.Counter()
for c in calls:
    a = c["agent_id"]; t = turns(c.get("chat_history")); sp = split(a)
    if isinstance(c.get("metadata"), str) and c["metadata"].startswith("{"):
        try: meta_keys.update(json.loads(c["metadata"]).keys())
        except Exception: pass
    pa = per_agent[a]; pa["calls"].append(1); pa["duration"].append(c.get("duration") or 0)
    speech = [(r, x) for r, x in t if r != "tool"]
    pa["user_turns_per_call"].append(sum(1 for r, _ in speech if r == "user"))
    pa["tool_calls_per_call"].append(sum(1 for r, _ in t if r == "tool"))
    for i, (r, x) in enumerate(speech):
        w = len(x.split())
        if r == "user":
            pa["u_words"].append(w); pa["u_q"].append("?" in x); pa["u_num"].append(bool(NUM.search(x)))
            pa["u_repair"].append(bool(REPAIR.search(x))); pa["u_frust"].append(bool(FRUST.search(x))); pa["u_script"].append(script(x))
            prev = speech[i - 1][1] if i and speech[i - 1][0] == "assistant" else ""
            pa["prev_agent_q"].append("?" in prev)
            if prev and "?" in prev: pa["answer_words_after_q"].append(w)
            if i >= 1:
                res["customer_behaviour"].append({"agent_id": a, "split": sp, "phase": phase(i, len(speech)), "purpose": cpurpose(prev, x),
                                                  "script": script(x), "agent_said": prev, "customer": x})
        else:
            pa["a_words"].append(w); pa["a_q"].append(x.count("?"))
            nxt = speech[i + 1][1] if i + 1 < len(speech) and speech[i + 1][0] == "user" else None
            prev_u = speech[i - 1][1] if i and speech[i - 1][0] == "user" else None
            prev_a = next((y for r2, y in reversed(speech[:i]) if r2 == "assistant"), None)
            local_ok = (w <= 35 and x.count("?") <= 1 and not ERR.search(x) and x != prev_a and nxt is not None
                        and not REPAIR.search(nxt) and not FRUST.search(nxt) and prev_u is not None)
            if local_ok:
                res["agent_exemplar"].append({"agent_id": a, "split": sp, "phase": phase(i, len(speech)), "purpose": apurpose(x),
                                              "customer_before": prev_u, "agent_text": x, "customer_after": nxt})
            if prev_u and REPAIR.search(prev_u):
                res["failure_recovery"].append({"agent_id": a, "split": sp, "phase": phase(i, len(speech)), "trouble": prev_u, "agent_response": x, "customer_after": nxt,
                                                "recovered": bool(nxt) and not REPAIR.search(nxt or "") and not FRUST.search(nxt or "")})
for k, v in res.items():
    p = pout / f"{k}.jsonl"; p.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in v)); os.chmod(p, 0o600)


def agg(pa):
    u = pa["u_words"]; a = pa["a_words"]
    f = lambda xs: round(sum(xs) / len(xs), 3) if xs else None
    return {"calls": len(pa["calls"]), "median_duration_s": st.median(pa["duration"]) if pa["duration"] else None,
            "median_user_turns_per_call": st.median(pa["user_turns_per_call"]) if pa["user_turns_per_call"] else None,
            "cust_median_words": st.median(u) if u else None, "cust_share_le3": f([x <= 3 for x in u]),
            "cust_answer_median_after_question": st.median(pa["answer_words_after_q"]) if pa["answer_words_after_q"] else None,
            "cust_question_rate": f(pa["u_q"]), "cust_number_rate": f(pa["u_num"]), "cust_repair_rate": f(pa["u_repair"]),
            "cust_frustration_rate": f(pa["u_frust"]), "cust_latin_script_share": f([s == "latin" for s in pa["u_script"]]),
            "agent_median_words": st.median(a) if a else None, "agent_p90_words": sorted(a)[int(.9 * (len(a) - 1))] if a else None,
            "agent_multi_question_rate": f([q > 1 for q in pa["a_q"]]), "tool_calls_per_call": f(pa["tool_calls_per_call"])}


agents = {a: agg(pa) for a, pa in per_agent.items() if pa["u_words"]}
keys = [k for k in next(iter(agents.values())) if k != "calls"]
balanced = {}
for k in keys:
    vals = [v[k] for v in agents.values() if isinstance(v[k], (int, float))]
    balanced[k] = {"median_across_agents": st.median(vals), "p25": sorted(vals)[len(vals) // 4], "p75": sorted(vals)[3 * len(vals) // 4]} if vals else None
fr = res["failure_recovery"]
out = {"version": "interaction-intelligence/1", "source": "production call_dispositions (db test), agent-balanced bounded sample",
       "provenance": "empirical (real customers; STT-recognised text; generated agent text)", "n_calls": len(calls), "n_agents": len(agents),
       "agent_split": dict(collections.Counter(split(a) for a in agents)),
       "agent_balanced": balanced, "per_agent": {hashlib.sha256(a.encode()).hexdigest()[:10]: v for a, v in agents.items()},
       "windows": {k: {"total": len(v), "conditioning": sum(1 for x in v if x["split"] == "conditioning")} for k, v in res.items()},
       "repair_recovery_rate": round(sum(x["recovered"] for x in fr) / len(fr), 3) if fr else None,
       "metadata_fields_seen": dict(meta_keys.most_common(30)),
       "limitations": ["customer text is STT output, not audio", "delivery/interruption of agent speech is not in chat_history",
                       "agents span several businesses/domains; mostly Hindi", "AI-agent calls, not human-agent calls",
                       "window quality judged by local heuristics (no repair/frustration next, <=35 words, <=1 question); not human-validated"]}
rout.parent.mkdir(parents=True, exist_ok=True); rout.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps({k: out[k] for k in ("n_calls", "n_agents", "agent_split", "windows", "repair_recovery_rate")}, indent=1))
print(json.dumps(balanced, indent=1))
