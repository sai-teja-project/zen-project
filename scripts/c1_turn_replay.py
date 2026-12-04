"""correctness-1 round 4, step (b): regenerate the failing agent turns of the attempt-2 c1 failures from their stored call prefix with the FIXED prompt, N samples each, and
evaluate the first draft with the new gates. Tool calls are not executed (a draft that calls a tool is recorded as such). Cents-scale; counts and features only, no text is printed or stored.
Usage: c1_turn_replay.py --samples 3 --out docs/experiments/correctness_1/ROUND4_TURN_REPLAY.json [--dry]"""
import argparse, asyncio, json, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
JOBS = Path.home() / "zen_experiments/correctness-1/run/jobs"
TARGETS = [("c1__P2801-006", "E28", "clock time promised"), ("c1__P2801-007", "E71", "ignored request, ended call"),
           ("c1__P2801-008", "E61", "repeated anything-else"), ("c1__P2801-008", "E74", "repeated anything-else (later)")]


def new_system(old: str, lang: str) -> str:
    from zen.engine import correctness1 as C1
    i = old.find("\n\nCALL HANDLING (deployment speaking style)")
    j = old.find("<end_call/>.", i)
    return old[:i] + C1.call_handling(lang) + old[j + len("<end_call/>."):] if i >= 0 and j >= 0 else old


def messages(ev, upto):
    from zen.providers.base import Message
    msgs = []; pend = []
    for e in ev[:upto]:
        t = e["type"]
        if t == "stt_final": msgs.append(Message(role="user", content=e.get("text") or "(silence: no answer from the customer)"))
        elif t == "tool_call": pend.append({"id": e.get("tool_call_id") or e["id"], "name": e["tool_name"], "arguments": e.get("arguments") or {}})
        elif t == "tool_result" or t == "tool_error":
            if pend: msgs.append(Message(role="assistant", content="", tool_calls=pend)); pend = []
            msgs.append(Message(role="tool", content=json.dumps({"result": e.get("result")} if t == "tool_result" else {"error": e.get("error")}, ensure_ascii=False, default=str), tool_call_id=e.get("tool_call_id") or ""))
        elif t == "agent_generated": msgs.append(Message(role="assistant", content=e.get("raw_text") or ""))
    return msgs


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--samples", type=int, default=3); ap.add_argument("--out", required=True); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    from zen.providers.base import make_client, LLMRequest
    from zen.registries.domain import load_tools
    from zen.engine import correctness1 as C1, v3_turn_gates as PT
    client = None if a.dry else make_client("vertex-gemini-4-neon", ledger_path=Path.home() / "zen_experiments/correctness-1/round4/turn_replay_ledger.jsonl", cache=False)
    res = []
    for jid, eid, what in TARGETS:
        d = json.loads((JOBS / jid / "calls" / (jid.split("__")[1] + ".json")).read_text()); tr = d["trace"]; ev = tr["events"]
        i = next(k for k, e in enumerate(ev) if e["id"] == eid); lang = tr.get("language") or "hi-IN"
        tools = load_tools(tr.get("domain") or "automotive"); schemas = [tools[t].json_schema() for t in tr["tools"] if t in tools]
        sysnew = new_system(tr["agent_system_prompt"], lang); msgs = messages(ev, i)
        old = ev[i].get("raw_text") or ""; prior = [e.get("raw_text") or "" for e in ev[:i] if e["type"] == "agent_generated"]
        feat = lambda t: {"words": len(t.split()), "anything_else": C1.anything_else_question(t), "end_tag": "end_call" in t}
        before = {**feat(old), "end_tag": i + 1 < len(ev) and ev[i + 1]["type"] == "call_ended", "gate_issues": {k: len(v) for k, v in PT.gold_turn_issues(ev[:i + 1], tr["initial_state"], tr["agent_system_prompt"], c1=True).items()},
                  "closing_gate": len(C1.closing_question_issues(prior, old, True))}
        rows = []
        for s in range(a.samples):
            if a.dry: rows.append({"dry": True}); continue
            r = await client.complete(LLMRequest(system=sysnew, messages=msgs, tools=schemas, stage="v3_agent", max_tokens=12000, stable_prefix=len(sysnew), metadata={"ref": f"r4-{jid}-{eid}-{s}"}))
            txt = (r.text or "").strip(); calls = [c["name"] for c in (r.tool_calls or [])]
            iss = PT.gold_turn_issues(ev[:i] + [{"id": "E_new", "type": "agent_generated", "raw_text": txt}], tr["initial_state"], sysnew, c1=True)
            retry = None
            if iss:                                      # the engine's retry: same prompt + the gate reason as a private revision note (up to MAX_RETRY=3), evaluated by the same gates
                note = " ".join(x for v in iss.values() for x in v)[:600]
                for att in range(1, 4):
                    sys2 = sysnew + f"\n\nPRIVATE REVISION NOTE (not part of the call): your previous draft of this turn was rejected: {note} Write this turn again."
                    r2 = await client.complete(LLMRequest(system=sys2, messages=msgs, tools=schemas, stage="v3_agent", max_tokens=12000, stable_prefix=len(sysnew), metadata={"ref": f"r4-{jid}-{eid}-{s}-R{att + 1}"}))
                    t2 = (r2.text or "").strip(); i2 = PT.gold_turn_issues(ev[:i] + [{"id": "E_new", "type": "agent_generated", "raw_text": t2}], tr["initial_state"], sysnew, c1=True)
                    retry = {"attempts": att, "clean": not i2 and not [c for c in (r2.tool_calls or [])] or (not i2), "tool_calls": [c["name"] for c in (r2.tool_calls or [])]}
                    if not i2: break
                    note = " ".join(x for v in i2.values() for x in v)[:600]
            rows.append({**feat(txt), "retry": retry, "tool_calls": calls, "gate_issues": {k: len(v) for k, v in iss.items()}, "closing_gate": len(C1.closing_question_issues(prior, txt, True))})
        res.append({"call": jid, "event": eid, "what": what, "before": before, "after": rows})
    Path(a.out).write_text(json.dumps(res, indent=1)); print(json.dumps(res)[:3000])

if __name__ == "__main__": asyncio.run(main())
