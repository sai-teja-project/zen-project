"""FILTER-1 fact-check (owner 2026-12-04): for every call where our filter and the panel disagree (stored-spotless but panel-wrong = escape; stored-failed but panel-usable),
Opus checks each SPECIFIC claim (turn id + claim) against the transcript, tool results and the agent's own prompt, three independent votes, majority verdict:
real_error | not_an_error | ambiguous_rubric. The checker does not see which side (our gates or which judge) made a claim. Private output in ~/zen_experiments/filter1/factcheck;
counts only reach the repo. Usage: filter1_factcheck.py run | report"""
from __future__ import annotations

import asyncio
import collections
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
HOME = Path.home(); F1 = HOME / "zen_experiments/filter1"; OUT = F1 / "factcheck"
TYPES = ["unanswered_request", "repeated_line", "unreturned_outcome", "ungrounded_value", "tool_arg_mismatch", "early_close", "caller_unnatural", "language_script", "world_inconsistency", "other", "none"]
# which of OUR checks should catch each error type (registry of existing gates / audit checks; "none" = no check exists for it)
SHOULD_CATCH = {"unanswered_request": "audit unanswered_request (S4); per-turn gates early_close/ignored", "repeated_line": "per-turn repeated_line gate (c1 closing_repeat) + audit repeated_lines (S3)",
                "unreturned_outcome": "per-turn unreturned_outcome/2 + audit unreturned_outcome (A1)", "ungrounded_value": "validator tool_arg_unsupported + audit value_before_heard (G2)",
                "tool_arg_mismatch": "validator tool_arg_unsupported / arg-agreement/2", "early_close": "per-turn early_close gate + audit unanswered_request (S4)",
                "caller_unnatural": "audit plant_fits_story (P1) + caller checks (caller-checks/2)", "language_script": "language_en / script gates (per-turn) + validator", "world_inconsistency": "caller_view_sync + audit world checks",
                "other": "no specific check", "none": "-"}
SYS = ("You are a careful fact-checker for ONE synthetic car-dealership phone call (Hindi/Tamil code-mixed). You receive the agent's system prompt (its rules and records), its tools, the full call, "
       "and a numbered list of CLAIMS that something in the call is wrong (turn ids / events and a description). You do not know who made each claim. For EACH claim decide against the transcript, "
       "tool calls/results and the agent's own prompt:\n- real_error: the claim is factually right and it is a real defect (breaks the agent's own rules, states something unsupported, drops a request, repeats needlessly, "
       "the caller says something no caller would, language/script wrong, world contradiction).\n- not_an_error: the claim is factually wrong or the behaviour is correct/acceptable (for example a correct unit conversion, "
       "a justified repeat after the customer repeated or the line was not heard, a stylistic preference).\n- ambiguous_rubric: the facts are as claimed but whether it counts as a defect depends on a judgment the rubric does not settle.\n"
       "Also give error_type (only for real_error, else none) from: " + ", ".join(TYPES) + ".\nReply with ONLY JSON: {\"claims\": [{\"id\": \"C1\", \"verdict\": \"real_error|not_an_error|ambiguous_rubric\", \"error_type\": \"...\", \"why\": \"at most 30 words\"}]}")


def turn_to_event(call: dict, k: int) -> str | None:
    ev = call["trace"]["events"]; ft = call["side"]["final_turns"]
    if k >= len(ft): return None
    kind = {"customer": "stt_final", "agent": "agent_generated", "agent_tool": "tool_call"}.get(ft[k]["speaker"])
    if not kind: return None
    n = sum(1 for t in ft[:k] if t["speaker"] == ft[k]["speaker"]); es = [e["id"] for e in ev if e["type"] == kind]
    return es[n] if n < len(es) else None


def claims_for(row: dict, call: dict, results: dict) -> list[dict]:
    out = []; seen = set()
    if row["stored_spotless"]:                                                         # escape: claims of the judges that said wrong
        for j in ("opus", "deepseek", "glm"):
            for d in (((results.get(j, {}).get(row["id"]) or {}).get("result") or {}).get("defects") or []):
                key = (tuple(d.get("turn_ids") or []), d.get("kind"))
                if key in seen: continue
                seen.add(key); out.append(f"[{', '.join(d.get('turn_ids') or [])}] {d.get('kind')}: {d.get('reason')}")
    else:                                                                              # our fail: audit messages and validator issues
        for r in (call["side"].get("audit_runs") or [])[:1]:
            for k, msgs in (r.get("failures") or {}).items():
                for m in msgs: out.append(f"[{turn_to_event(call, int(k)) or 'turn ' + k}] {m}")
        for it in (call.get("validation") or {}).get("issues") or []: out.append(f"[{it.get('event_id')}] validator {it.get('code')}: {it.get('message')}")
        for g, v in (call.get("gates") or {}).items():
            if g not in ("audit", "validator"): out.append(f"[call] gate {g}: " + "; ".join(str(x)[:300] for x in (v if isinstance(v, list) else [v])))
    return out


async def run() -> None:
    from filter1_panel import render, manifest
    from zen.providers.base import make_client, LLMRequest, Message
    res = json.loads((F1 / "FILTER1_RESULT.json").read_text())["rows"]; mf = {m["id"]: m for m in manifest()}
    results: dict = {}
    for f in (F1 / "results").glob("*.json"):
        d = json.loads(f.read_text()); results.setdefault(d["judge"], {})[d["id"]] = d
    todo = [r for r in res if (r["stored_spotless"] and r["panel_wrong"]) or ((not r["stored_spotless"]) and r["panel_wrong"] is False)]
    OUT.mkdir(exist_ok=True); client = make_client("engine-claude-opus-cached", ledger_path=F1 / "api_ledger_opus.jsonl", cache=False); sem = asyncio.Semaphore(4); spend = [0.0]; CAPF = 1.25

    only = sys.argv[2] if len(sys.argv) > 2 else None
    async def one(r):                                                              # the 3 votes of one call run in sequence so votes 2 and 3 read the cache written by vote 1
        call = json.loads(Path(mf[r["id"]]["file"]).read_text()); cl = claims_for(r, call, results)
        f0 = OUT / f"{r['id'].replace(':', '_')}__v1.json"
        if not cl:
            for v in (1, 2, 3): (OUT / f"{r['id'].replace(':', '_')}__v{v}.json").write_text(json.dumps({"id": r["id"], "vote": v, "no_claims": True}))
            return
        sysm, user = render(mf[r["id"]]["file"]); static = SYS + "\n\n" + user                    # static, byte-identical across the 3 votes -> cached prefix
        ask = "=== CLAIMS ===\n" + "\n".join(f"C{i + 1}. {c}" for i, c in enumerate(cl)) + "\n\nGive your verdicts now."
        async with sem:
            for v in (1, 2, 3):
                f = OUT / f"{r['id'].replace(':', '_')}__v{v}.json"
                if f.exists(): continue
                if spend[0] > CAPF: return
                o = None; usage = None
                for att in range(3):
                    x = await client.complete(LLMRequest(system=static, messages=[Message(role="user", content=ask)], tools=[], stage="filter1_factcheck", max_tokens=2000, stable_prefix=len(static), metadata={"ref": f"f1fc-{r['id']}-{v}-{att}"}))
                    spend[0] += x.usage.cost_usd; usage = {"in": x.usage.input_tokens, "cache_read": x.usage.cached_tokens, "cache_write": x.usage.cache_write_tokens, "out": x.usage.output_tokens, "usd": round(x.usage.cost_usd, 5)}
                    m = re.search(r"\{.*\}", x.text or "", re.S)
                    try: o = json.loads(m.group(0)); assert isinstance(o["claims"], list); break
                    except Exception: o = None
                f.write_text(json.dumps({"id": r["id"], "vote": v, "n_claims": len(cl), "usage": usage, "result": o}, ensure_ascii=False))
    await asyncio.gather(*[one(r) for r in todo if not only or r["id"] == only]); print("factcheck spent (Opus cached route, true prices)", round(spend[0], 3), "calls", len(todo))


def report() -> None:
    res = json.loads((F1 / "FILTER1_RESULT.json").read_text()); rows = {r["id"]: r for r in res["rows"]}; per = collections.defaultdict(dict)
    for f in OUT.glob("*.json"):
        d = json.loads(f.read_text())
        if d.get("result"): per[d["id"]][d["vote"]] = d["result"]["claims"]
    final = {}; types = collections.Counter(); verd = collections.Counter(); nacl = []
    for cid, votes in per.items():
        n = max(len(v) for v in votes.values()); cl = []
        for i in range(n):
            vs = [v[i]["verdict"] for v in votes.values() if i < len(v)]; c = collections.Counter(vs).most_common(); maj = c[0][0] if c[0][1] >= 2 else "ambiguous_rubric"
            ts = [v[i].get("error_type") for v in votes.values() if i < len(v) and v[i]["verdict"] == "real_error"]; et = collections.Counter(ts).most_common(1)[0][0] if ts else "none"
            cl.append({"verdict": maj, "type": et, "votes": vs}); verd[maj] += 1
        final[cid] = cl
    def call_wrong(cid): return any(c["verdict"] == "real_error" for c in final[cid])
    esc = [r for r in rows.values() if r["stored_spotless"] and r["panel_wrong"]]; fp = [r for r in rows.values() if (not r["stored_spotless"]) and r["panel_wrong"] is False]
    esc_real = [r["id"] for r in esc if r["id"] in final and call_wrong(r["id"])]; fp_real = [r["id"] for r in fp if r["id"] in final and call_wrong(r["id"])]
    sp = sum(1 for r in rows.values() if r["stored_spotless"]); fl = sum(1 for r in rows.values() if not r["stored_spotless"])
    fails_panel_wrong = sum(1 for r in rows.values() if not r["stored_spotless"] and r["panel_wrong"])
    esc_types = collections.Counter(c["type"] for r in esc for c in final.get(r["id"], []) if c["verdict"] == "real_error")
    out = {"disagreements": {"escapes": len(esc), "our_fail_panel_usable": len(fp)},
           "claim_verdicts_majority": dict(verd),
           "raw_panel": {"escape_rate": f"{len(esc)}/{sp}", "precision_of_fails": f"{fails_panel_wrong}/{fl}"},
           "fact_checked": {"escapes_confirmed": f"{len(esc_real)}/{sp}", "escape_rate": round(len(esc_real) / sp, 3), "ids": esc_real,
                            "our_fails_where_a_real_error_exists": f"{fails_panel_wrong + len(fp_real)}/{fl}", "precision_of_fails": round((fails_panel_wrong + len(fp_real)) / fl, 3),
                            "our_fails_not_confirmed": [r["id"] for r in fp if r["id"] not in fp_real]},
           "escape_error_types": dict(esc_types), "should_have_caught": {t: SHOULD_CATCH[t] for t in esc_types},
           "calls": {cid: [{"verdict": c["verdict"], "type": c["type"], "votes": c["votes"]} for c in cl] for cid, cl in final.items()}}
    (F1 / "FACTCHECK_RESULT.json").write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != "calls"}, indent=1))


if __name__ == "__main__":
    asyncio.run(run()) if sys.argv[1] == "run" else report()
