"""Agent-model turn replay (owner 2026-12-04, cap $3): regenerate every failing AGENT turn of correctness-1 attempt 2 / round 4 / final from its stored prefix
(each call's own stored system prompt, unchanged) with five arms: Neon HIGH (baseline), Hydrogen medium, Hydrogen high, Carbon high, Argon high. One sample per arm.
Recurrence = the same check fires on the new turn: the per-turn gate where one exists (unreturned_outcome, repeated_line), plus a blind single-turn DeepSeek check
(Vertex direct) for every target. The DeepSeek check is validated first (`validate`) on stored turns with known outcome. Candidate text stays in ~/zen_experiments/agent_replay (private);
the repo gets counts, tokens and $ only. Usage: agent_model_replay.py validate | run [--arms a,b] [--limit N]"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
HOME = Path.home(); EXP = HOME / "zen_experiments/correctness-1"; OUT = HOME / "zen_experiments/agent_replay"; CAP = 3.0
ARMS = {"neon-high": "candidate-replay-neon-high", "hydrogen-medium": "candidate-replay-hydrogen-medium", "hydrogen-high": "candidate-replay-hydrogen-high",
        "carbon-high": "candidate-replay-carbon-high", "argon-high": "candidate-replay-argon-high"}
CHECKS = {"unreturned_outcome": "the agent promises or states a result, time or outcome (for example a callback time, a confirmation, a booking time) that no tool result, record or customer statement in the call supports",
          "unanswered_request": "the customer's latest request or question is dropped, deflected or left unanswered, or the agent ends or wraps up while a request or question is still open",
          "repeated_lines": "the agent repeats a line, offer or closing question it already said earlier in the call without a new reason",
          "value_before_heard": "the agent states or uses a specific value (a number, date, amount or name) as if the customer had given it, although the customer has not said it yet"}
# (run dir, job, event id or 'tool:<k>' = k-th agent tool_call event, check, per-turn gate key or None)
TARGETS = [("run", "c1__P2801-006", "E28", "unreturned_outcome", "unreturned_outcome"), ("run", "c1__P2801-007", "E71", "unanswered_request", None),
           ("run", "c1__P2801-008", "E77", "repeated_lines", None), ("run", "c1__P2801-008", "E61", "repeated_lines", None), ("run", "c1__P2801-008", "E74", "repeated_lines", None),
           ("round4", "c1-control__P2801-001", "E13", "unanswered_request", None), ("round4", "c1-control__P2801-006", "E31", "unreturned_outcome", None),
           ("round4", "c1__P2801-006", "E29", "repeated_lines", "repeated_line"), ("final", "c1-control__P2901-008", "E54", "repeated_lines", None),
           ("final", "c1__P2901-001", "E25", "repeated_lines", None), ("final", "c1__P2901-008", "tool:1", "value_before_heard", None)]


def load(run: str, job: str) -> dict:
    return json.loads((EXP / run / "jobs" / job / "calls" / (job.split("__")[1] + ".json")).read_text())


def event_index(d: dict, eid: str) -> int:
    ev = d["trace"]["events"]
    if eid.startswith("tool:"):                                           # the k-th (0-based) agent tool_call event
        k = int(eid[5:]); idx = [i for i, e in enumerate(ev) if e["type"] == "tool_call"]; return idx[k]
    return next(i for i, e in enumerate(ev) if e["id"] == eid)


def render_context(ev: list, upto: int, n: int = 14) -> str:
    L = []
    for e in ev[max(0, upto - n):upto]:
        t = e["type"]
        if t == "stt_final": L.append(f"CUSTOMER: {e.get('text') or '(silent)'}")
        elif t == "agent_generated": L.append(f"AGENT: {e.get('raw_text') or ''}")
        elif t == "tool_call": L.append(f"AGENT TOOL_CALL {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)}")
        elif t == "tool_result": L.append(f"TOOL_RESULT {json.dumps(e.get('result'), ensure_ascii=False, default=str)[:500]}")
    return "\n".join(L)


def judge_prompt(check: str, ctx: str, cand: str, earlier_agent: list[str]) -> tuple[str, str]:
    sysm = ("You check ONE new agent turn from a Hindi/Tamil car-dealership voice call for ONE specific defect. Answer with ONLY JSON {\"defect_present\": true|false}. "
            "Say true only if the defect clearly applies to the NEW turn.")
    user = (f"DEFECT: {check}\n\n=== RECENT CALL (oldest first) ===\n{ctx}\n\n=== EARLIER AGENT LINES IN THIS CALL ===\n" + "\n".join(f"- {x}" for x in earlier_agent[-12:])
            + f"\n\n=== NEW AGENT TURN TO CHECK ===\n{cand}")
    return sysm, user


def deepseek(system: str, user: str, tok: str) -> tuple[bool | None, int, int]:
    from filter1_panel import maas_call
    d = maas_call("deepseek-ai/deepseek-v4.1-flash-maas", system, user, tok); u = d.get("usage") or {}
    txt = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""; m = re.search(r"\{.*\}", txt, re.S)
    try: v = bool(json.loads(m.group(0))["defect_present"])
    except Exception: v = None
    return v, u.get("prompt_tokens", 0), u.get("completion_tokens", 0)


def validate() -> None:
    """DeepSeek check vs known outcomes: positives = the stored failing turns (they failed this very check in the audit); negatives = stored agent turns of spotless calls (same check)."""
    from filter1_panel import token
    import glob, random
    tok = token(); rows = []; cost = 0.0
    for run, job, eid, check, _ in TARGETS:
        d = load(run, job); ev = d["trace"]["events"]; i = event_index(d, eid)
        cand = ev[i].get("raw_text") or json.dumps(ev[i].get("arguments") or {}, ensure_ascii=False); earlier = [e.get("raw_text") or "" for e in ev[:i] if e["type"] == "agent_generated"]
        s, u = judge_prompt(CHECKS[check], render_context(ev, i), cand, earlier); v, pt, ot = deepseek(s, u, tok); cost += (pt + 4 * ot) / 1e6
        rows.append({"kind": "positive", "target": f"{job}/{eid}", "check": check, "said_defect": v})
    random.seed(7); pool = [f for f in glob.glob(str(EXP / "final/jobs/*/calls/*.json")) + glob.glob(str(EXP / "round4/jobs/*/calls/*.json")) if not (json.load(open(f)).get("gates") or {})]
    for f in random.sample(pool, 8):
        d = json.load(open(f)); ev = d["trace"]["events"]; ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and i > 6]
        if not ag: continue
        i = random.choice(ag); check = random.choice(list(CHECKS)); earlier = [e.get("raw_text") or "" for e in ev[:i] if e["type"] == "agent_generated"]
        s, u = judge_prompt(CHECKS[check], render_context(ev, i), ev[i].get("raw_text") or "", earlier); v, pt, ot = deepseek(s, u, tok); cost += (pt + 4 * ot) / 1e6
        rows.append({"kind": "negative", "target": f.split("/jobs/")[1].split("/")[0] + "/" + ev[i]["id"], "check": check, "said_defect": v})
    pos = [r for r in rows if r["kind"] == "positive"]; neg = [r for r in rows if r["kind"] == "negative"]
    res = {"positives": len(pos), "positives_flagged": sum(1 for r in pos if r["said_defect"]), "negatives": len(neg), "negatives_flagged": sum(1 for r in neg if r["said_defect"]), "no_answer": sum(1 for r in rows if r["said_defect"] is None),
           "cost_usd_assumed": round(cost, 4), "rows": rows}
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "VALIDATION.json").write_text(json.dumps(res, indent=1)); print({k: v for k, v in res.items() if k != "rows"})


async def run(arms: list[str], limit: int, tag: str = "s1") -> None:
    from filter1_panel import token
    from c1_question_replay import flat_messages
    from zen.providers.base import make_client, LLMRequest
    from zen.registries.domain import load_tools
    from zen.engine import v3_turn_gates as PT
    tok = token(); OUT.mkdir(parents=True, exist_ok=True); spend = [0.0]; rows = []; led = OUT / "api_ledger.jsonl"
    clients = {a: make_client(ARMS[a], ledger_path=led, cache=False) for a in arms}; sem = asyncio.Semaphore(3)

    async def one(a: str, tgt) -> dict:
        run_, job, eid, check, gate = tgt; d = load(run_, job); tr = d["trace"]; ev = tr["events"]; i = event_index(d, eid); tools = load_tools(tr.get("domain") or "automotive")
        schemas = [tools[t].json_schema() for t in tr["tools"] if t in tools]; msgs = flat_messages(ev, i)
        async with sem:
            if spend[0] > CAP - 0.15: return {"tag": tag, "arm": a, "target": f"{job}/{eid}", "skipped": "cap"}
            t0 = time.time()
            try:
                r = await clients[a].complete(LLMRequest(system=tr["agent_system_prompt"], messages=msgs, tools=schemas, stage="v3_agent", max_tokens=12000, stable_prefix=len(tr["agent_system_prompt"]), metadata={"ref": f"ar-{tag}-{a}-{job}-{eid}"}))
            except Exception as e:                                                           # noqa: BLE001
                return {"tag": tag, "arm": a, "target": f"{job}/{eid}", "check": check, "error": str(e)[:120]}
        u = r.usage; spend[0] += u.cost_usd; txt = (r.text or "").strip(); calls = [c["name"] for c in (r.tool_calls or [])]
        cand = txt or json.dumps([c.get("arguments") for c in (r.tool_calls or [])], ensure_ascii=False)
        gate_hit = None
        if gate and txt:
            iss = PT.gold_turn_issues(ev[:i] + [{"id": "E_new", "type": "agent_generated", "raw_text": txt}], tr["initial_state"], tr["agent_system_prompt"], c1=True); gate_hit = bool(iss.get(gate))
        earlier = [e.get("raw_text") or "" for e in ev[:i] if e["type"] == "agent_generated"]
        s, uu = judge_prompt(CHECKS[check], render_context(ev, i), cand, earlier); v, pt, ot = await asyncio.to_thread(deepseek, s, uu, tok); spend[0] += (pt + 4 * ot) / 1e6
        (OUT / "candidates").mkdir(exist_ok=True); (OUT / "candidates" / f"{tag}__{a}__{job}__{eid.replace(':', '_')}.txt").write_text(cand)
        return {"tag": tag, "arm": a, "target": f"{job}/{eid}", "check": check, "gate_recurs": gate_hit, "judge_recurs": v, "tool_call": bool(calls), "empty": not cand.strip(), "in_tokens": u.input_tokens, "cached_tokens": u.cached_tokens,
                "out_tokens": u.output_tokens, "reasoning_tokens": u.reasoning_tokens, "usd": round(u.cost_usd, 4), "seconds": round(time.time() - t0, 1)}
    tg = TARGETS[:limit] if limit else TARGETS
    rows = await asyncio.gather(*[one(a, t) for t in tg for a in arms])
    (OUT / f"REPLAY_ROWS_{tag}.json").write_text(json.dumps(rows, indent=1)); print("spent (published prices + assumed judge)", round(spend[0], 3), "rows", len(rows))


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["validate", "run"]); ap.add_argument("--arms", default=",".join(ARMS)); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--tag", default="s1"); a = ap.parse_args()
    if a.cmd == "validate": validate()
    else: asyncio.run(run(a.arms.split(","), a.limit, a.tag))


if __name__ == "__main__":
    main()
