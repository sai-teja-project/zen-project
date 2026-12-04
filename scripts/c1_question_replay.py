"""correctness-1 final, owner-approved paid replay (cents): regenerate EVERY stored c1 hi-IN agent turn from its stored prefix with the NEW c1 prompt (question rule correctness-1/4), one sample each,
and report question_ending_rate and the question-kind mix against production. Tool calls of the turn are taken from the stored events (context), not re-executed. Features only: no text printed or stored."""
import asyncio, glob, json, sys, collections
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
R = Path.home() / "zen_experiments/correctness-1"
PATS = ["run/jobs/c1__*/calls/P*.json", "round4/jobs/c1__*/calls/P*.json", "round4_rerun007/jobs/c1__*/calls/P*.json"]


def flat_messages(ev, upto):
    """stored prefix as plain-text turns (tool exchanges rendered as text, no tools offered): Gemini thinking models reject re-sent function calls that lack their thought signatures."""
    from zen.providers.base import Message
    out = []
    def add(role, text):
        if out and out[-1].role == role: out[-1] = Message(role=role, content=out[-1].content + "\n" + text)
        else: out.append(Message(role=role, content=text))
    for e in ev[:upto]:
        t = e["type"]
        if t == "stt_final": add("user", e.get("text") or "(silence: no answer from the customer)")
        elif t == "tool_call": add("assistant", f"(tool call {e['tool_name']} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)[:600]})")
        elif t in ("tool_result", "tool_error"): add("user", f"[tool {'result' if t == 'tool_result' else 'error'} {e.get('tool_name')}: {json.dumps(e.get('result') if t == 'tool_result' else e.get('error'), ensure_ascii=False, default=str)[:1200]}]")
        elif t == "agent_generated": add("assistant", e.get("raw_text") or "")
    if not out or out[0].role != "user": out.insert(0, Message(role="user", content="(call connected)"))
    return out


async def main():
    from c1_turn_replay import new_system, messages
    from zen.providers.base import make_client, LLMRequest
    from zen.registries.domain import load_tools
    from zen.evaluation.question_mix import kind
    client = make_client("vertex-gemini-4-neon", ledger_path=R / "round4/question_replay_ledger.jsonl", cache=False)
    sem = asyncio.Semaphore(6); calls = []
    for pat in PATS:
        for f in sorted(glob.glob(str(R / pat))):
            d = json.load(open(f))
            if (d["trace"].get("language") or "").startswith("hi"): calls.append(d)
    async def turn(d, i, sysnew, schemas, tag):
        async with sem:
            ev = d["trace"]["events"]; msgs = flat_messages(ev, i)
            for att in (1, 2):
                try:
                    r = await client.complete(LLMRequest(system=sysnew, messages=msgs, tools=[], stage="v3_agent", max_tokens=12000, stable_prefix=len(sysnew), metadata={"ref": f"qr-{tag}-{i}-{att}"}))
                    return (r.text or "").strip(), bool(r.tool_calls)
                except Exception as e:                      # e.g. MALFORMED_FUNCTION_CALL: the model tried to call a tool that is not offered; counted as unreplayable
                    err = type(e).__name__
            return None, err
    res = {"calls": len(calls), "turns": 0, "q_end": 0, "kinds": collections.Counter(), "b2b": 0, "tool_call_instead": 0, "stored_q_end": 0}
    for n, d in enumerate(calls):
        tr = d["trace"]; ev = tr["events"]; lang = tr.get("language") or "hi-IN"
        tools = load_tools(tr.get("domain") or "automotive"); schemas = [tools[t].json_schema() for t in tr["tools"] if t in tools]
        sysnew = new_system(tr["agent_system_prompt"], lang)
        idx = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip()]
        outs = await asyncio.gather(*[turn(d, i, sysnew, schemas, f"{d['plan']['plan_id']}-{n}") for i in idx]); prev = None
        for i, (txt, tc) in zip(idx, outs):
            if txt is None: res["unreplayable"] = res.get("unreplayable", 0) + 1; prev = None; continue
            res["turns"] += 1; res["stored_q_end"] += (ev[i].get("raw_text") or "").strip().endswith("?")
            if tc and not txt: res["tool_call_instead"] += 1; prev = None; continue
            qe = txt.endswith("?"); res["q_end"] += qe
            k = kind(txt) if qe else None
            if k: res["kinds"][k] += 1
            if k == "consent" and prev == "consent": res["b2b"] += 1
            prev = k
    t = res["turns"]
    out = {"calls": res["calls"], "turns_replayed": t, "unreplayable_turns": res.get("unreplayable", 0), "tool_call_instead_of_text": res["tool_call_instead"], "replayed_question_ending_rate": round(res["q_end"] / t, 3), "stored_question_ending_rate": round(res["stored_q_end"] / t, 3),
           "replayed_kind_rates": {k: round(v / t, 3) for k, v in sorted(res["kinds"].items())}, "replayed_consent_back_to_back_rate": round(res["b2b"] / t, 3),
           "production_hi_automotive": {"question_ending_rate": [0.534, 0.623], "kind_rates": {"missing_value": 0.295, "identity": 0.109, "choice": 0.069, "other": 0.037, "check_in": 0.036, "consent": 0.030}, "consent_back_to_back_rate": [0.0, 0.007]},
           "note": "single-turn replay from stored (old-prompt) prefixes: it measures what the new rule does to each turn given the same history, not a full new call"}
    (REPO / "docs/experiments/correctness_1/QUESTION_RULE_REPLAY.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))

if __name__ == "__main__": asyncio.run(main())
