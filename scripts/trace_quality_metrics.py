"""Deterministic conversational metrics for canonical traces (no model calls, no text printed). Beyond word count:
rhythm, information density, incremental disclosure, repetition, customer agency, business progression, runtime events.
Usage: python scripts/trace_quality_metrics.py <out.json> <label>=<glob> [...]"""
import glob, json, re, statistics as st, sys
NUM = re.compile(r"\d[\d,]*|हज़ार|हजार|लाख|सौ")
AGENCY = re.compile(r"\?|लेकिन|पर |अगर|क्यों|नहीं चाहिए|ज़्यादा|महंगा|सोच|बाद में|पत्नी|wife|मना")
def toks(t): return set(re.findall(r"\w+", t.lower()))
def metrics(files):
    cw, aw, aq, anum, cnum_bundle, rep, agency, tools, terr, barge, stt_diff, stt_n, ended, n = [], [], [], [], [], [], [], [], [], [], 0, 0, [], 0
    for f in files:
        r = json.load(open(f)); ev = (r.get("trace") or {}).get("events", [])
        if not ev or not any(e["type"] == "customer_speech" for e in ev): continue
        n += 1; prev = []; ref = {e["id"]: e.get("reference_text") or "" for e in ev if e["type"] == "customer_speech"}
        for e in ev:
            if e["type"] == "customer_speech" and e.get("reference_text"):
                t = e["reference_text"]; cw.append(len(t.split())); cnum_bundle.append(len(NUM.findall(t)) >= 2); agency.append(bool(AGENCY.search(t)))
            elif e["type"] == "agent_generated" and e.get("raw_text"):
                t = e["raw_text"]; aw.append(len(t.split())); aq.append(t.count("?") > 1); anum.append(len(NUM.findall(t)))
                tk = toks(t); rep.append(max((len(tk & p) / max(1, len(tk)) for p in prev[-3:]), default=0)); prev.append(tk)
            elif e["type"] == "stt_final":
                stt_n += 1; stt_diff += int(bool(e.get("stt_errors")) or re.sub(r"[^\w]", "", e.get("text") or "") != re.sub(r"[^\w]", "", ref.get(e.get("source_event_id"), e.get("text") or "")))
        tools.append(sum(e["type"] == "tool_call" for e in ev)); terr.append(sum(e["type"] == "tool_error" for e in ev)); barge.append(sum(e["type"] == "barge_in" for e in ev))
        ended.append(r.get("ended_by"))
    if not n: return None
    m = lambda x: round(st.mean(x), 3) if x else None
    return {"calls": n, "cust_turns": len(cw), "cust_median_words": st.median(cw), "cust_share_le3": m([w <= 3 for w in cw]),
            "agent_median_words": st.median(aw), "agent_p90_words": sorted(aw)[int(.9 * (len(aw) - 1))], "agent_multi_question_rate": m(aq),
            "agent_numbers_per_turn": m(anum), "cust_bundled_disclosure_rate": m(cnum_bundle), "agent_restatement_overlap": m(rep),
            "cust_agency_rate": m(agency), "tool_calls_per_call": m(tools), "tool_errors_per_call": m(terr), "barge_ins_per_call": m(barge),
            "stt_changed_share": round(stt_diff / stt_n, 3) if stt_n else None, "turns_per_call": round(len(cw) / n, 1),
            "ended_by": {k: ended.count(k) for k in set(ended)}}
out = {}
for a in sys.argv[2:]:
    k, g = a.split("=", 1); out[k] = metrics(sorted({f for x in g.split(",") for f in glob.glob(x)}))
json.dump(out, open(sys.argv[1], "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v)
