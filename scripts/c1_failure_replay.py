"""correctness-1 round 4 (owner 2026-12-04), step 3 offline: replay the stored attempt-2 calls through the new gates (no model call) and sweep all stored calls for false positives. Counts and ids only."""
import json, glob, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.engine import correctness1 as C1, v3_turn_gates as PT
JOBS = Path.home() / "zen_experiments/correctness-1/run/jobs"


def load(f):
    c = json.load(open(f)); return c["trace"]


def turns(tr):
    ev = tr["events"]; return [(i, e) for i, e in enumerate(ev) if e["type"] == "agent_generated"]


def clock_hits(tr):
    ev = tr["events"]; return [(e["id"], PT.clock_time_issues(ev[:i + 1], tr["initial_state"], tr["agent_system_prompt"])) for i, e in turns(tr)]


def closing_hits(tr):
    texts = []; out = []
    for i, e in turns(tr):
        t = e.get("raw_text") or ""
        out.append((e["id"], C1.closing_question_issues(texts, t, goal_done=True) != [], C1.anything_else_question(t))); texts.append(t)
    return out


def statement_hits(tr):
    hist = []; out = []
    for e in tr["events"]:
        if e["type"] == "customer_speech":
            u = e.get("reference_text") or ""
            if PT.caller_statement_repeat_issues(u, hist): out.append(e["id"])
            hist.append(("you", u))
        elif e["type"] == "agent_generated": hist.append(("agent", e.get("raw_text") or ""))
    return out


def main():
    res = {"stored_failures": {}, "sweep": {}}
    for p, kind in [("c1__P2801-006", "clock"), ("c1__P2801-001", "statement"), ("c1__P2801-008", "closing"), ("c1-control__P2801-008", "closing")]:
        tr = load(JOBS / p / "calls" / (p.split("__")[1] + ".json"))
        if kind == "clock": r = [i for i, x in clock_hits(tr) if x]
        elif kind == "statement": r = statement_hits(tr)
        else: ch = closing_hits(tr); r = {"anything_else_asks": [i for i, _, a in ch if a], "gate_would_fire_at": [i for i, f, _ in ch if f]}
        res["stored_failures"][p] = {"rule": kind, "hits": r}
    files = glob.glob(str(Path.home() / "zen_experiments/**/calls/P*.json"), recursive=True); n = 0; clk = []; cq = []; st = []
    for f in files:
        try: tr = load(f)
        except Exception: continue
        n += 1
        if any(x for _, x in clock_hits(tr)): clk.append(f.split("zen_experiments/")[1].split("/calls")[0] + "/" + Path(f).stem)
        if any(fire for _, fire, _ in closing_hits(tr)): cq.append(f.split("zen_experiments/")[1].split("/calls")[0] + "/" + Path(f).stem)
        if statement_hits(tr): st.append(f.split("zen_experiments/")[1].split("/calls")[0] + "/" + Path(f).stem)
    res["sweep"] = {"calls": n, "clock_rule_calls": len(clk), "closing_question_calls": len(cq), "statement_repeat_calls": len(st), "clock_rule_ids": clk[:40], "closing_ids": cq[:40], "statement_ids": st[:40]}
    out = REPO / "docs/experiments/correctness_1/ROUND4_OFFLINE_REPLAY.json"; out.write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res["sweep"].items() if not k.endswith("ids")}), json.dumps(res["stored_failures"]))


if __name__ == "__main__": main()
