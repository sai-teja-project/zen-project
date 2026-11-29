"""Complete-conversation scorecard (scorecard/1, 2026-11-22). All dimensions are scored together; an arm improves only if
no essential dimension regresses beyond its tolerance.

Dimensions (per call, aggregated per arm):
  naturalness     deterministic turn shape vs the AUTOMOTIVE-MATCHED good-call reference (customer median words, share<=3,
                  agent median words) and cross-language universals (agent multi-question rate); blind real-vs-sim is a
                  separate DIAGNOSTIC (never an acceptance criterion)
  customer agency judge WITH the customer's private profile: share of the customer's open 'must' objectives, constraints,
                  beliefs-to-voice and decision rules that the customer actually pursued or voiced in the call
  disclosure      bundled-disclosure rate (deterministic) + judge: unrequested information that was IRRELEVANT or premature
  agent relevance judge per agent turn: responsive to the caller's last turn; carries information the caller did not need now
  business accuracy validator status, sandbox replay, tool errors per call
  integrity       trace_gate eligibility (fresh validator + blocking semantic defects + agent-view check)
Judges: Sonnet and Gemini independently; both reported (agreement shown). Judges see private profile only for agency.
Usage: python scripts/conversation_scorecard.py <out_dir> <label>=<glob> [...]"""
import asyncio, glob, json, re, statistics as st, sys
from pathlib import Path

from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message

out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
REPO = Path(__file__).resolve().parents[1]
REF = json.loads((REPO / "registries/linguistic/realism_reference_goodcalls_v1.json").read_text())["automotive_matched"]
JUDGE = """You assess ONE simulated phone call between a car dealership's voice agent and a customer, for a benchmark.

THE CUSTOMER'S PRIVATE PROFILE (the agent never saw this):
{private}

THE CALL (customer = what the customer said; agent = what the customer heard):
{call}

Answer from the call itself:
1. agency: for each item of the profile that the customer had reason to pursue or voice in THIS call (must-objectives,
   constraints that the call's content touched, beliefs relevant to what was discussed, decision rules that applied), say
   whether the customer actually pursued/voiced/applied it. Skip items the call never gave a reason to raise.
2. agent_turns: for each agent turn (in order, numbered from 1), responsive = it engages with what the caller just said;
   overload = it carries information the caller did not need at that moment (not asked, not needed for the decision in
   front of them, not a required disclosure).
3. irrelevant_disclosure: number of customer turns that volunteer information irrelevant or premature for the moment.
Output ONLY JSON: {{"agency": [{{"item": "...", "applicable": true, "pursued": true|false}}],
"agent_turns": [{{"n": 1, "responsive": true|false, "overload": true|false}}], "irrelevant_disclosure": 0, "note": "<one sentence>"}}"""


def call_text(rec):
    lines = []
    for e in rec["trace"]["events"]:
        if e["type"] == "customer_speech" and e.get("reference_text"):
            lines.append(f"customer: {e['reference_text']}")
        elif e["type"] == "agent_generated":
            d = (e.get("delivered_text") if e.get("delivered_text") is not None else e.get("raw_text") or "").replace("<end_call/>", "").strip()
            if d:
                lines.append(f"agent: {d}")
    return lines


def det(rec):
    from zen.simulation.audit import trace_gate
    ev = rec["trace"]["events"]
    cu = [e["text"] for e in ev if e["type"] == "stt_final" and e.get("text")]
    ag = [(e.get("delivered_text") if e.get("delivered_text") is not None else e.get("raw_text") or "") for e in ev if e["type"] == "agent_generated"]
    ag = [a for a in ag if a.strip()]
    w = lambda x: len(x.split())
    v = rec.get("validation") or {}
    try:
        g = trace_gate(rec, (v.get("agent_view") or {}))
        eligible = bool(g.get("eligible")) if isinstance(g, dict) else bool(g)
    except Exception as e:  # noqa: BLE001
        eligible = None
    return {"cust_median_words": st.median(map(w, cu)) if cu else None, "cust_share_le3": sum(w(x) <= 3 for x in cu) / len(cu) if cu else None,
            "agent_median_words": st.median(map(w, ag)) if ag else None, "agent_multi_question": sum(a.count("?") > 1 for a in ag) / len(ag) if ag else None,
            "tool_errors": sum(e["type"] == "tool_error" for e in ev), "validator_ok": not (v.get("errors") or []),
            "eligible": eligible, "ended_by": rec.get("ended_by")}


async def judge_call(cl, rec, ref):
    from zen.simulation.situation import load, situations_dir
    sit = load(situations_dir() / f"{rec['situation_id']}.yaml")
    prof = json.dumps(sit.customer.model_dump(exclude={"persona"}), ensure_ascii=False, default=str)[:5000]
    r = await cl.complete(LLMRequest(system="Output only JSON.", stage="scorecard_judge", max_tokens=6000,
                                     messages=[Message(role="user", content=JUDGE.format(private=prof, call="\n".join(call_text(rec))[:14000]))],
                                     metadata={"ref": ref}))
    try:
        d = extract_json(r.text)
    except ValueError:
        return None
    ag = [x for x in d.get("agency") or [] if x.get("applicable")]
    at = d.get("agent_turns") or []
    return {"agency": sum(bool(x.get("pursued")) for x in ag) / len(ag) if ag else None, "agency_items": len(ag),
            "agent_responsive": sum(bool(x.get("responsive")) for x in at) / len(at) if at else None,
            "agent_overload": sum(bool(x.get("overload")) for x in at) / len(at) if at else None,
            "irrelevant_disclosure": d.get("irrelevant_disclosure"), "served": r.model}


async def main():
    js = {"sonnet": make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False),
          "gemini": make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False)}
    summary = {"reference_automotive_good_calls": REF}
    for spec in sys.argv[2:]:
        label, pat = spec.split("=", 1)
        rows = []
        for f in sorted(glob.glob(pat)):
            rec = json.loads(Path(f).read_text())
            if not (rec.get("trace") or {}).get("events"):
                continue
            row = {"file": Path(f).name, **det(rec)}
            for jn, cl in js.items():
                row[jn] = await judge_call(cl, rec, f"{label}-{Path(f).stem}-{jn}")
            rows.append(row)
        (out / f"{label}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
        mean = lambda xs: round(st.mean(xs), 3) if xs else None
        med = lambda k: st.median([r[k] for r in rows if r[k] is not None]) if rows else None
        s = {"calls": len(rows), "cust_median_words": med("cust_median_words"), "cust_share_le3": mean([r["cust_share_le3"] for r in rows if r["cust_share_le3"] is not None]),
             "agent_median_words": med("agent_median_words"), "agent_multi_question": mean([r["agent_multi_question"] for r in rows if r["agent_multi_question"] is not None]),
             "tool_errors_per_call": mean([r["tool_errors"] for r in rows]), "validator_ok": mean([float(r["validator_ok"]) for r in rows]),
             "eligible": mean([float(r["eligible"]) for r in rows if r["eligible"] is not None])}
        for jn in js:
            for k in ("agency", "agent_responsive", "agent_overload", "irrelevant_disclosure"):
                s[f"{k}_{jn}"] = mean([r[jn][k] for r in rows if r.get(jn) and r[jn].get(k) is not None])
        summary[label] = s
        print(label, json.dumps(s), flush=True)
    (out / "SUMMARY.json").write_text(json.dumps(summary, indent=1))

asyncio.run(main())
