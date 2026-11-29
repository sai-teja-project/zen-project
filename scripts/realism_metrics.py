"""Deterministic conversation-realism metrics (realism-metrics/1, 2026-11-22). Aggregates only; never prints text.
Agent:    confirm_rate   share of agent turns containing a confirmation check ("sahi hai?", "theek hai na?", "confirm")
          restate_rate   share of agent turns (after the first) whose content words are >=50% already said by the agent
          multi_q_rate   share of agent turns with 2+ questions
          median_words
Customer: median_words, short_share (<=3 words), opener_variety (distinct first words / turns),
          goal_turns     share of customer turns that raise an own goal/objection/condition (lexical, approximate)
Usage: realism_metrics.py <label>=<glob of screening records> ... [--good]   (--good adds the good-call reference)"""
import glob, json, re, statistics as st, sys
from pathlib import Path

CONF = re.compile(r"(sahi hai\s*\?|सही है\s*\?|theek hai na|ठीक है ना|ठीक है न\b|confirm|कन्फर्म|pakka\s*\?|पक्का\s*\?|right\s*\?|correct\s*\?|"
                  r"है ना\s*\?|hai na\s*\?|matlab .{0,30}\?)", re.I)
GOAL = re.compile(r"(lekin|लेकिन|par |पर |magar|मगर|nahi chahiye|नहीं चाहिए|mujhe .{0,20}(chahiye|चाहिए)|मुझे .{0,20}चाहिए|kyun|क्यों|"
                  r"zyada|ज़्यादा|ज्यादा|discount|डिस्काउंट|kab tak|कब तक|guarantee|गारंटी|warranty|वारंटी|agar|अगर|tabhi|तभी|pehle|पहले)", re.I)
W = lambda t: re.findall(r"\w{4,}", (t or "").lower())


def from_record(f):
    r = json.loads(Path(f).read_text()); ev = (r.get("trace") or {}).get("events") or []
    turns = []
    for e in ev:
        if e["type"] == "agent_generated":
            t = (e.get("delivered_text") or e.get("raw_text") or "").replace("<end_call/>", "").strip()
            if t:
                turns.append(("agent", t))
        elif e["type"] == "stt_final" and (e.get("text") or "").strip():
            turns.append(("customer", e["text"]))
    return turns


def metrics(calls):
    a_w, c_w, conf, rest, multq, a_n, c_first, goal = [], [], 0, 0, 0, 0, [], 0
    rest_den = 0
    for turns in calls:
        said = set()
        for i, (r, t) in enumerate(turns):
            if r == "agent":
                a_n += 1; a_w.append(len(t.split()))
                conf += bool(CONF.search(t)); multq += t.count("?") >= 2
                w = set(W(t))
                if said and w:
                    rest_den += 1; rest += len(w & said) / len(w) >= 0.5
                said |= w
            else:
                c_w.append(len(t.split())); c_first.append((t.split() or [""])[0].lower()); goal += bool(GOAL.search(t))
    n = max(1, len(c_w))
    return {"calls": len(calls), "agent_turns": a_n, "agent_median_words": st.median(a_w) if a_w else None,
            "confirm_rate": round(conf / max(1, a_n), 3), "restate_rate": round(rest / max(1, rest_den), 3),
            "multi_q_rate": round(multq / max(1, a_n), 3), "customer_turns": len(c_w),
            "customer_median_words": st.median(c_w) if c_w else None, "customer_short_share": round(sum(x <= 3 for x in c_w) / n, 3),
            "customer_opener_variety": round(len(set(c_first)) / n, 3), "customer_goal_turns": round(goal / n, 3)}


if __name__ == "__main__":
    out = {}
    for a in sys.argv[1:]:
        if a == "--good":
            G = Path.home() / "zen_private_prod/good_calls/good_calls.jsonl"
            gc = [json.loads(l) for l in G.read_text().splitlines() if l.strip()]
            auto = [c for c in gc if c.get("automotive_matched") or "auto" in str(c.get("domain", "")).lower()]
            out["good_all"] = metrics([[tuple(x) for x in c["turns"]] for c in gc])
            if auto:
                out["good_auto"] = metrics([[tuple(x) for x in c["turns"]] for c in auto])
            continue
        lab, g = a.split("=", 1)
        recs = [f for f in sorted(glob.glob(g)) if (json.loads(Path(f).read_text()).get("trace") or {}).get("events")]
        out[lab] = metrics([from_record(f) for f in recs])
    print(json.dumps(out, indent=1))
