"""Opus cache probe (owner approval 2026-12-02, hard cap $0.05). Same logical request (the first caller request of a stored synthetic GOLD-T5 call) is sent
  A1 and A2: engine-claude-opus-cached (Anthropic protocol, cache_control)  - first request writes, second should read;
  O1:        engine-claude-opus (OpenAI-compatible route, today's baseline)  - control: no cache expected.
Offline checks first (no spend): prefix byte-stability across stored caller requests; serialization of both routes captured WITHOUT sending.
A cache hit is NOT proof of semantic equivalence between routes: this script only records protocol facts, usage and identity.
Usage: opus_cache_probe.py --out DIR [--offline-only]"""
from __future__ import annotations

import argparse
import asyncio
import collections
import json
import os
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
T5 = Path.home() / "zen_experiments/gold-t5"
CAP = 0.05


def stored_caller_requests() -> list[dict]:
    out = []
    for l in open(T5 / "live/events.jsonl"):
        e = json.loads(l)
        if e["type"] == "request" and e["payload"]["request"].get("stage") == "v3_caller": out.append(e)
    return out


def prefix_stability(evs: list[dict]) -> dict:
    by = collections.defaultdict(set); n = collections.Counter(); sysrepeat = 0
    for e in evs:
        rq = e["payload"]["request"]; by[e["call_id"]].add(rq.get("system_sha")); n[e["call_id"]] += 1; sysrepeat += bool(rq.get("system_repeat"))
    return {"calls": len(by), "caller_requests": len(evs), "unique_system_sha_per_call": {k: len(v) for k, v in sorted(by.items())}, "all_calls_have_one_system_sha": all(len(v) == 1 for v in by.values()),
            "requests_marked_system_repeat": sysrepeat, "cross_call_identical_system": len({s for v in by.values() for s in v}) == 1, "note": "the system block (template + synced view + style) is byte-identical within a call and differs across calls (per-call view)"}


async def capture_bodies(req_args: dict) -> dict:
    """build the real request bodies of both routes without sending anything."""
    import zen.providers.adapters as AD
    from zen.providers.base import Client, LLMRequest, Message, make_provider
    cap = {}
    async def fake_post(url, headers, body, timeout=300):
        cap["url_path"] = url.split("://", 1)[-1].split("/", 1)[-1]; cap["body"] = json.loads(json.dumps(body)); cap["header_names"] = sorted(k.lower() for k in headers)
        return {"choices": [{"message": {"content": "x"}, "finish_reason": "stop"}], "content": [{"type": "text", "text": "x"}], "usage": {"prompt_tokens": 1, "completion_tokens": 1, "input_tokens": 1, "output_tokens": 1}, "model": "x"}
    orig = AD._post; AD._post = fake_post; res = {}
    os.environ.setdefault("LITELLM_BASE_URL", "http://127.0.0.1:1"); os.environ.setdefault("LITELLM_API_KEY", "dummy")
    try:
        for prof in ("engine-claude-opus", "engine-claude-opus-cached"):
            p = make_provider(prof); cap.clear(); p.cfg.pop("expect", None); cl = Client(p, ledger=None, cache_dir=None, concurrency=1, max_retries=0, dry_run=False)          # offline capture only: identity expectations dropped (no real response); Client.complete stays the only caller of Provider._call
            await cl.complete(LLMRequest(system=req_args["system"], messages=[Message(role="user", content=req_args["user"])], stage="v3_caller", max_tokens=req_args["max_tokens"], metadata={"ref": "probe-offline"}))
            b = cap["body"]; sysv = b.get("system"); sys_text = sysv if isinstance(sysv, str) else "".join(x["text"] for x in sysv) if sysv else (b["messages"][0]["content"] if b["messages"][0]["role"] == "system" else None)
            msgs = [m for m in b["messages"] if m["role"] != "system"]; u = msgs[0]["content"]; u_text = u if isinstance(u, str) else "".join(x["text"] for x in u)
            res[prof] = {"provider_class": type(p).__name__, "url_path": cap["url_path"], "body_keys": sorted(b), "model": b["model"], "max_tokens": b["max_tokens"], "temperature_sent": "temperature" in b, "thinking_or_reasoning_param_sent": any(k in b for k in ("thinking", "reasoning_effort", "reasoning")),
                         "stop_sequences_sent": "stop" in b or "stop_sequences" in b, "system_location": "top-level system blocks" if "system" in b else "first chat message (role system)", "system_sha": __import__("hashlib").sha256((sys_text or "").encode()).hexdigest()[:16], "user_sha": __import__("hashlib").sha256(u_text.encode()).hexdigest()[:16],
                         "cache_control_blocks": json.dumps(b).count("cache_control"), "tools_sent": "tools" in b, "params_extra": {k: v for k, v in b.items() if k not in ("model", "messages", "system", "max_tokens")}}
    finally:
        AD._post = orig
    a, c = res["engine-claude-opus"], res["engine-claude-opus-cached"]
    res["comparison"] = {"same_model_alias": a["model"] == c["model"], "same_system_text": a["system_sha"] == c["system_sha"], "same_user_text": a["user_sha"] == c["user_sha"], "same_max_tokens": a["max_tokens"] == c["max_tokens"], "neither_sends_temperature": not a["temperature_sent"] and not c["temperature_sent"],
                         "neither_sends_thinking_param": not a["thinking_or_reasoning_param_sent"] and not c["thinking_or_reasoning_param_sent"], "differences": ["protocol/URL path (chat completions vs messages)", "system as chat message vs top-level block list", "message content string vs list of text blocks", "cache_control marker on the system block (cached route only)", "proxy translates the OpenAI-format request to Anthropic format on the baseline route: that translation is NOT observable here"]}
    return res


async def paid(out: Path, req_args: dict) -> dict:
    from zen.providers.base import LLMRequest, Message, make_client
    os.environ.update({"ZEN_SPEND_CAP_USD": str(CAP), "ZEN_BUDGET_LEDGER_DIRS": str(out)}); led = out / "api_ledger.jsonl"; res = []
    for ref, prof in (("probe-A1-cached-first", "engine-claude-opus-cached"), ("probe-A2-cached-second", "engine-claude-opus-cached"), ("probe-O1-openai-route-control", "engine-claude-opus")):
        cl = make_client(prof, ledger_path=led, cache=False); t0 = time.time()
        r = await cl.complete(LLMRequest(system=req_args["system"], messages=[Message(role="user", content=req_args["user"])], stage="v3_caller", max_tokens=req_args["max_tokens"], metadata={"ref": ref}))
        raw = getattr(r, "raw", None) or {}
        res.append({"ref": ref, "profile": prof, "latency_s": round(time.time() - t0, 3), "usage": {"input_total": r.usage.input_tokens, "cache_write": r.usage.cache_write_tokens, "cache_read": r.usage.cached_tokens, "output": r.usage.output_tokens, "reasoning": r.usage.reasoning_tokens,
                    "uncached_input": max(0, r.usage.input_tokens - r.usage.cached_tokens - r.usage.cache_write_tokens)}, "provider_reported_usage_raw": raw.get("usage"), "response_model": r.model, "finish": raw.get("stop_reason") or ((raw.get("choices") or [{}])[0].get("finish_reason")), "text_chars": len(r.text or "")})
    rows = [json.loads(l) for l in open(led) if l.strip()]
    for x, row in zip(res, rows): x["ledger"] = {k: row.get(k) for k in ("served_model", "identity", "input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "cost_usd", "latency_ms", "model", "profile")}
    return {"calls": res, "total_estimated_usd": round(sum(r.get("cost_usd") or 0 for r in rows), 6), "cap_usd": CAP}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--offline-only", action="store_true"); a = ap.parse_args()
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True); evs = stored_caller_requests()
    first = next(e for e in evs if e["call_id"] == "P2601-002" and e["payload"]["request"].get("system") and not e["payload"]["request"]["messages"][0]["content"].startswith("[redacted"))
    rq = first["payload"]["request"]; req_args = {"system": rq["system"], "user": rq["messages"][0]["content"], "max_tokens": 60, "source_ref": (rq.get("metadata") or {}).get("ref")}
    rec = {"probe": "opus-cache-probe/1", "source_request": req_args["source_ref"], "system_chars": len(req_args["system"]), "user_chars": len(req_args["user"]), "prefix_stability": prefix_stability(evs), "serialization": asyncio.run(capture_bodies(req_args)),
           "minimum_cacheable_prefix_tokens": {"claimed_by_reference": 512, "model": "Claude Opus 5.5 (claude-api skill prompt-caching reference: 'check the prompt caching docs before relying on their values')", "verified": "only if A1 reports cache_write > 0 (prefix is far above 512 tokens, so this does NOT test the minimum itself)"}}
    ind = sum(1 for ch in req_args["system"] + req_args["user"] if "ऀ" <= ch <= "෿"); lat = len(req_args["system"] + req_args["user"]) - ind; est_tok = 0.3618 * lat + 1.0258 * ind
    est = est_tok * 5.0 / 1e6 * (1.25 + 0.1 + 1.0) + 3 * 60 * 25 / 1e6; rec["estimated_cost_usd_upper"] = round(est, 4); rec["estimated_prefix_tokens"] = round(est_tok)
    if est > 0.045 and not a.offline_only: sys.exit(f"estimated probe cost ${est:.4f} exceeds the safety margin under the $0.05 cap; shorten the prompt")
    if not a.offline_only: rec["paid"] = asyncio.run(paid(out, req_args))
    (out / "PROBE_RESULT.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False)); print(json.dumps({"offline": {"prefix_one_sha_per_call": rec["prefix_stability"]["all_calls_have_one_system_sha"], "comparison": rec["serialization"]["comparison"]}, "estimated_cost_usd_upper": rec["estimated_cost_usd_upper"], "paid": rec.get("paid") and {"total_usd": rec["paid"]["total_estimated_usd"], "usage": [c["usage"] for c in rec["paid"]["calls"]]}}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
