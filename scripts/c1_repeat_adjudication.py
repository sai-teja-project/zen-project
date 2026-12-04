"""correctness-1 round 4 (owner 2026-12-04): adjudicate a sample of 10 of the stored calls flagged by caller_statement_repeat_issues (3 independent Opus votes each, labels only).
UNNATURAL_REPEAT = the caller says the same thing again with no reason after the agent answered or was acting; REALISTIC_INSISTENCE = the agent had not resolved it or the caller has a reason to re-raise it.
Prints and stores labels and counts only (no text)."""
import asyncio, glob, json, os, random, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
SYSTEM = """You review one automatic check in a simulated phone call between a car dealership's voice agent and a customer (Indian languages, code-mixed; the customer's words came through speech recognition).
The check FLAGGED the customer's LAST statement as a repeat of something the customer already said earlier. Decide whether the repeat is natural.
- UNNATURAL_REPEAT: the customer says essentially the same thing again with no new reason, after the agent had already answered it or was acting on it; a real person would not say it again like this.
- REALISTIC_INSISTENCE: a real caller could plausibly say it again, because the agent had not actually answered or resolved it, the agent went off-topic, or the customer is pressing a point that is still open.
Judge only this, using only the dialogue given. Answer with JSON only: {"verdict": "UNNATURAL_REPEAT" or "REALISTIC_INSISTENCE", "reason": "<one sentence, at most 25 words>"}"""


def candidate_gate(utt, history, min_shared=6, min_contain=0.35):
    """the REMOVED candidate gate (kept here for the record, not in the engine): a caller statement repeating an earlier own statement the agent answered in between."""
    from zen.engine import v3_turn_gates as PT
    a = PT._qset(utt)
    if len(a) < min_shared: return []
    known = set().union(*[PT._nums(t) for _, t in history]) if history else set()
    if PT._nums(utt) - known: return []
    for i, (sp, t) in enumerate(history):
        if sp != "you": continue
        sh = a & PT._qset(t)
        if len(sh) >= min_shared and len(sh) / len(a) >= min_contain and any(s2 == "agent" for s2, _ in history[i + 1:]): return ["repeat"]
    return []


def flagged():
    from zen.engine import v3_turn_gates as PT
    seen = {}; 
    for f in sorted(glob.glob(str(Path.home() / "zen_experiments/**/calls/P*.json"), recursive=True)):
        try: tr = json.load(open(f))["trace"]
        except Exception: continue
        ev = tr["events"]; hist = []; ids = []
        for e in ev:
            if e["type"] == "customer_speech":
                u = e.get("reference_text") or ""
                if candidate_gate(u, hist, int(os.environ.get('MINSH', 6)), float(os.environ.get('CONT', 0.35))): ids.append(e["id"])
                hist.append(("you", u))
            elif e["type"] == "agent_generated": hist.append(("agent", e.get("raw_text") or ""))
        if ids and tr["trace_id"] not in seen: seen[tr["trace_id"]] = (f, ids[0])
    return seen


def evidence(f, eid):
    from zen.engine import v3_turn_gates as PT
    tr = json.load(open(f))["trace"]; ev = tr["events"]; j = next(i for i, e in enumerate(ev) if e["id"] == eid)
    flagged_t = ev[j].get("reference_text") or ""; fs = PT._qset(flagged_t)
    first = next(i for i, e in enumerate(ev[:j]) if e["type"] == "customer_speech" and len(fs & PT._qset(e.get("reference_text") or "")) >= 6)
    lines = []
    for e in ev[first:j + 1]:
        if e["type"] == "agent_generated": lines.append("AGENT: " + (e.get("raw_text") or ""))
        elif e["type"] == "customer_speech": lines.append(("CUSTOMER (flagged repeat): " if e["id"] == eid else "CUSTOMER: ") + (e.get("reference_text") or ""))
        elif e["type"] == "tool_call": lines.append(f"[tool call {e.get('tool_name')}]")
        elif e["type"] == "tool_result": lines.append(f"[tool result {e.get('tool_name')} {json.dumps(e.get('result'), ensure_ascii=False)[:500]}]")
    return "\n".join(lines)


async def main():
    from zen.providers.base import make_client, LLMRequest, Message
    from zen.engine.adjudicator import parse
    fl = flagged(); keys = sorted(fl); random.Random(2801).shuffle(keys); pick = keys[:int(os.environ.get("N", 10))]
    client = make_client("engine-claude-opus", ledger_path=Path.home() / "zen_experiments/correctness-1/round4/repeat_adjudication_ledger.jsonl", cache=False)
    out = []
    for k in pick:
        f, eid = fl[k]; ev_ = evidence(f, eid)
        async def one(v):
            r = await client.complete(LLMRequest(system=SYSTEM, messages=[Message(role="user", content=ev_)], stage="adjudicate", max_tokens=400, metadata={"ref": f"r4-rep-{k}-v{v}"}))
            t = r.text or ""; i = t.find("{")
            try: d = json.JSONDecoder().raw_decode(t[i:])[0]
            except Exception: d = {}
            v_ = str(d.get("verdict", "")).upper(); return v_ if v_ in ("UNNATURAL_REPEAT", "REALISTIC_INSISTENCE") else "UNPARSEABLE"
        vs = await asyncio.gather(*[one(v) for v in range(3)])
        maj = next((x for x in ("UNNATURAL_REPEAT", "REALISTIC_INSISTENCE") if vs.count(x) >= 2), "NO_MAJORITY")
        out.append({"trace": k, "flagged_event": eid, "votes": vs, "label": maj, "source": f.split("zen_experiments/")[1].split("/calls")[0]})
    res = {"flagged_unique_calls": len(fl), "sampled": len(pick), "labels": {x: sum(1 for o in out if o["label"] == x) for x in ("UNNATURAL_REPEAT", "REALISTIC_INSISTENCE", "NO_MAJORITY")}, "rows": out}
    (REPO / "docs/experiments/correctness_1/ROUND4_REPEAT_ADJUDICATION.json").write_text(json.dumps(res, indent=1)); print(json.dumps({k: v for k, v in res.items() if k != "rows"}))

asyncio.run(main())
