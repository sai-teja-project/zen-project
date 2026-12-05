"""Shadow auditor (owner 2026-12-04, FILTER-1): a non-Anthropic, non-Gemini whole-call judge (DeepSeek V4.1 Flash, Vertex-direct) that runs on every call and RECORDS its verdict;
it never decides keep/discard. Blind: it sees the agent system prompt, the tool names and the rendered call, never gates, audit results, plans or annotations. Identity-guarded: the
served model must be the requested one. Prices are ASSUMED ($1/$4 per Mtok; Vertex returns no cost). Rubric = registries/evaluation/filter_1_rubric.md (unchanged)."""
from __future__ import annotations

import asyncio
import json
import re
import time
import urllib.request
from pathlib import Path

MODEL = "deepseek-ai/deepseek-v4.1-flash-maas"
URL = "https://aiplatform.googleapis.com/v1/projects/callzen-experiments/locations/global/endpoints/openapi/chat/completions"
PRICE = (1.0, 4.0)
RUBRIC = Path(__file__).resolve().parents[3] / "registries/evaluation/filter_1_rubric.md"


def render(trace: dict) -> str:
    L = []
    for e in trace.get("events") or []:
        t = e["type"]; i = e["id"]
        if t == "stt_final": L.append(f"{i} CUSTOMER: {e.get('text') or ''}")
        elif t == "agent_generated": L.append(f"{i} AGENT: {e.get('delivered_text') or e.get('raw_text') or ''}")
        elif t == "tool_call": L.append(f"{i} TOOL_CALL {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)}")
        elif t == "tool_result": L.append(f"{i} TOOL_RESULT {json.dumps(e.get('result'), ensure_ascii=False, default=str)}")
        elif t == "tool_error": L.append(f"{i} TOOL_ERROR {e.get('error')}")
        elif t in ("silence", "no_input"): L.append(f"{i} (customer silent)")
        elif t == "call_ended": L.append(f"{i} CALL ENDED")
    return (f"LANGUAGE OF THE CALL: {trace.get('language')}\n\n=== AGENT SYSTEM PROMPT ===\n{trace.get('agent_system_prompt')}\n\n=== TOOLS ===\n{json.dumps(trace.get('tools'), ensure_ascii=False)}\n\n=== CALL ===\n" + "\n".join(L))


def _post(system: str, user: str) -> dict:
    from zen.privacy.prod_index import enforce_route; enforce_route("shadow_auditor", system, user)      # incident 4: blocking, whole payload
    import google.auth
    from google.auth.transport.requests import Request
    cr, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/cloud-platform"]); cr.refresh(Request())
    body = json.dumps({"model": MODEL, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}], "max_tokens": 12000, "temperature": 0}).encode()
    req = urllib.request.Request(URL, body, {"Authorization": f"Bearer {cr.token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r: return json.loads(r.read())


async def shadow_audit(trace: dict, ledger_path: Path | None = None, ref: str = "") -> dict:
    """{usable, defects, served_model, identity_ok, tokens, usd_assumed} or {error}; never raises."""
    import os
    if os.environ.get("ZEN_SHADOW_STUB") == "1":              # plumbing tests and the mock preflight: no network, canned verdict
        return {"usable": True, "defects": [], "served_model": MODEL, "identity_ok": True, "prompt_tokens": 0, "completion_tokens": 0, "usd_assumed": 0.0, "stub": True}
    t0 = time.time()
    try:
        d = await asyncio.to_thread(_post, RUBRIC.read_text(), render(trace)); served = str(d.get("model") or ""); u = d.get("usage") or {}
        txt = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""; m = re.search(r"\{.*\}", txt, re.S); o = json.loads(m.group(0)) if m else {}
        usd = ((u.get("prompt_tokens", 0) * PRICE[0]) + (u.get("completion_tokens", 0) * PRICE[1])) / 1e6
        res = {"usable": o.get("usable") if isinstance(o.get("usable"), bool) else None, "defects": [x for x in (o.get("defects") or []) if isinstance(x, dict)], "served_model": served, "identity_ok": served == MODEL,
               "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"), "usd_assumed": round(usd, 5), "seconds": round(time.time() - t0, 1)}
        if not res["identity_ok"]: res["usable"] = None; res["error"] = f"identity mismatch: served {served!r}"
    except Exception as e:                                                                 # noqa: BLE001
        res = {"usable": None, "defects": [], "error": f"{type(e).__name__}: {str(e)[:120]}", "identity_ok": None}
    if ledger_path is not None:
        with Path(ledger_path).open("a") as f:
            f.write(json.dumps({"profile": "shadow-deepseek-v4.1", "stage": "shadow_audit", "role": "shadow_auditor", "ref": ref, "input_tokens": res.get("prompt_tokens") or 0, "output_tokens": res.get("completion_tokens") or 0,
                                "cached_tokens": 0, "cost_usd": res.get("usd_assumed") or 0.0, "cost_inr": round((res.get("usd_assumed") or 0.0) * 96, 4), "identity": {"served_model": res.get("served_model"), "verified_routing": res.get("identity_ok")}, "price_assumed": True}) + "\n")
    return res
