"""COST-1 step 0 (owner 2026-12-04), offline, no spend: for 5 stored requests each of caller, auditor and adjudicator, build the exact wire body each Opus route would send
(engine-claude-opus = OpenAI-compatible chat completions; engine-claude-opus-cached = Anthropic messages with cache_control) by capturing the adapters' own _post, and diff them
after normalising only the protocol envelope. Must be identical except the cache_control markers. Also the prefix-layout check across turns. Output: counts and field names only.
Usage: cost1_adapter_equiv.py [--out docs/cost/COST1_ADAPTER_EQUIV.json]"""
import argparse, asyncio, glob, hashlib, json, os, random, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments/correctness-1"; ROLES = {"caller": "v3_caller", "audit": "audit_gate", "adjudicate": "adjudicate"}


def stored_requests() -> dict:
    out = {r: [] for r in ROLES}
    for f in sorted(glob.glob(str(EXP / "final/jobs/c1__*/live/events.jsonl"))):
        sysmap = {}
        for l in open(f):
            e = json.loads(l)
            if e.get("type") != "request": continue
            rq = e["payload"]["request"]
            if not rq.get("system_repeat"): sysmap[rq["system_sha"]] = rq["system"]
            rq = {**rq, "system": rq["system"] if not rq.get("system_repeat") else sysmap.get(rq["system_sha"], "")}
            if e["role"] in ROLES: out[e["role"]].append((f.split("/jobs/")[1].split("/")[0], rq))
    return out


async def capture(profile: str, rq: dict):
    from zen.providers import adapters
    from zen.providers.base import make_client, LLMRequest, Message
    cap = {}
    async def fake(url, headers, body, timeout=300):
        cap.update(url=url, body=body, header_names=sorted(k.lower() for k in headers)); return {"choices": [{"message": {"content": "x"}, "finish_reason": "stop"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1}, "content": [{"type": "text", "text": "x"}], "model": "m", "stop_reason": "end_turn"}
    orig = adapters._post; adapters._post = fake
    try:
        cl = make_client(profile, cache=False)
        msgs = [Message(role=m["role"], content=m.get("content") or "", tool_calls=m.get("tool_calls") or [], tool_call_id=m.get("tool_call_id")) if isinstance(m, dict) else m for m in rq["messages"]]
        try:
            await cl.complete(LLMRequest(system=rq["system"], messages=msgs, tools=rq.get("tools") or [], stage=rq["stage"], max_tokens=rq["max_tokens"], temperature=rq.get("temperature"), stable_prefix=rq.get("stable_prefix"), metadata={}))
        except Exception: pass                   # the fake response fails the identity check after the request body was captured; nothing was sent
    finally: adapters._post = orig
    return cap


def norm_openai(b: dict) -> dict:
    sysm = "".join(m["content"] for m in b["messages"] if m["role"] == "system"); rest = [(m["role"], m["content"] if isinstance(m["content"], str) else json.dumps(m["content"], sort_keys=True)) for m in b["messages"] if m["role"] != "system"]
    other = {k: v for k, v in b.items() if k not in ("messages", "model", "max_tokens", "tools")}
    return {"system": sysm, "messages": rest, "tools": b.get("tools"), "max_tokens": b.get("max_tokens") or b.get("max_completion_tokens"), "other": other}


def norm_anth(b: dict) -> dict:
    s = b["system"]; sysm = s if isinstance(s, str) else "".join(x["text"] for x in s); markers = [] if isinstance(s, str) else [i for i, x in enumerate(s) if x.get("cache_control")]
    rest = []
    for m in b["messages"]:
        c = m["content"]; rest.append((m["role"], c if isinstance(c, str) else "".join(x.get("text", "") for x in c if x.get("type") == "text")))
    other = {k: v for k, v in b.items() if k not in ("messages", "model", "max_tokens", "system", "tools")}
    return {"system": sysm, "messages": rest, "tools": b.get("tools"), "max_tokens": b.get("max_tokens"), "other": other, "cache_control_blocks": markers}


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="docs/cost/COST1_ADAPTER_EQUIV.json"); a = ap.parse_args(); random.seed(11); st = stored_requests(); res = {}
    for role, reqs in st.items():
        pick = random.sample(reqs, min(5, len(reqs))); rows = []
        for job, rq in pick:
            o = norm_openai((await capture("engine-claude-opus", rq))["body"]); c = await capture("engine-claude-opus-cached", rq); n = norm_anth(c["body"]); diffs = []
            if o["system"] != n["system"]: diffs.append("system text")
            if len(o["messages"]) != len(n["messages"]): diffs.append(f"message count {len(o['messages'])} vs {len(n['messages'])}")
            else:
                for i, (x, y) in enumerate(zip(o["messages"], n["messages"])):
                    if x != y: diffs.append(f"message {i}")
            if (o["tools"] is None) != (n["tools"] is None) or (o["tools"] and len(o["tools"]) != len(n["tools"])): diffs.append("tools")
            if o["max_tokens"] != n["max_tokens"]: diffs.append(f"max_tokens {o['max_tokens']} vs {n['max_tokens']}")
            if set(o["other"]) != set(n["other"]): diffs.append(f"other params {sorted(o['other'])} vs {sorted(n['other'])}")
            rows.append({"job": job, "stage": rq["stage"], "stable_prefix": rq.get("stable_prefix"), "system_len": len(rq["system"]), "n_messages": len(rq["messages"]), "temperature_in_request": rq.get("temperature"), "stop_in_request": "stop" in rq, "diffs": diffs,
                         "cache_control_blocks": n["cache_control_blocks"], "baseline_params_sent": sorted(o["other"]), "cached_params_sent": sorted(n["other"]), "baseline_has_cache_marker": "cache_control" in json.dumps(o)})
        res[role] = rows
    # prefix layout: per call, the system text of every request of a role; static part (up to stable_prefix) must be byte-identical across turns
    lay = {}
    for role, reqs in st.items():
        by = {}
        for job, rq in reqs: by.setdefault(job, []).append(rq)
        info = []
        for job, rs in by.items():
            pre = {hashlib.sha256(r["system"][:r["stable_prefix"]].encode()).hexdigest()[:8] if r.get("stable_prefix") else None for r in rs}
            full = {r["system_sha"] for r in rs}; info.append({"requests": len(rs), "distinct_static_prefix": len(pre), "has_stable_prefix": all(r.get("stable_prefix") for r in rs), "distinct_full_system": len(full)})
        lay[role] = {"calls": len(by), "requests": sum(i["requests"] for i in info), "calls_with_one_static_prefix": sum(1 for i in info if i["distinct_static_prefix"] == 1), "calls_where_stable_prefix_set": sum(1 for i in info if i["has_stable_prefix"]),
                     "calls_with_one_full_system": sum(1 for i in info if i["distinct_full_system"] == 1), "static_prefix_len_median": sorted(r["stable_prefix"] or 0 for _, r in reqs)[len(reqs) // 2], "system_len_median": sorted(len(r["system"]) for _, r in reqs)[len(reqs) // 2]}
    os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump({"equivalence": res, "prefix_layout": lay}, open(a.out, "w"), indent=1)
    for role, rows in res.items(): print(role, "requests", len(rows), "with diffs", sum(1 for r in rows if r["diffs"]), "diff kinds", sorted({d for r in rows for d in r["diffs"]}), "cache blocks", [r["cache_control_blocks"] for r in rows][:3], "temp", {r["temperature_in_request"] for r in rows})
    print(json.dumps(lay, indent=0))
if __name__ == "__main__": asyncio.run(main())
