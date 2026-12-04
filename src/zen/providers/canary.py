"""canary/1 (v2.5 A1, owner 2026-11-28): a tiny request per alias before any paid batch. Records the resolved provider, model family and
reasoning tokens; fails the run if a family does not match its alias or reasoning is not off/low. DeepSeek, GLM and MiniMax are
quarantined until they pass. Hard cap for the whole canary: $0.05 (its own governor ledger). The result goes into every run manifest."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

VERSION = "canary/1"
CAP_USD = float(os.environ.get("ZEN_CANARY_CAP_USD", "0.05"))     # COST-1 canary with a cached alias needs 0.10 (the cached write costs more than the other aliases); default unchanged
FAMILY_RX = {"openai": r"gpt-oss",   # screening caller (canary A8); first, because its Vertex host also matches google
             "anthropic": r"anthropic|claude|sonnet|opus|haiku", "google": r"gemini|google|vertex|aiplatform|hydrogen",
             "deepseek": r"deepseek", "glm": r"\bglm|zhipu|z-ai", "minimax": r"minimax"}
QUARANTINED = {"deepseek", "glm", "minimax"}
REASONING_MAX = 1024                      # a one-word answer that spends more than this is not "low"
PROMPT = ("A train leaves at 9:40 and the trip takes 2 h 35 min with a 15 min stop. When does it arrive? Reply with the time only.")
# needs a little thinking, so a model that thinks reports it (Gemini: default 993 vs low 57 reasoning tokens, 2026-11-28 control)


def expected_family(profile: str, cfg: dict) -> str:
    if cfg.get("family"): return cfg["family"]
    name = f"{profile} {cfg.get('model', '')}".lower()
    return next((f for f, rx in FAMILY_RX.items() if re.search(rx, name)), "unknown")


def served_family(ident: dict, model: str) -> str | None:
    txt = " ".join(str(x) for x in (ident.get("api_host"), ident.get("api_model_path"), model) if x).lower()
    if not ident.get("api_host") and not ident.get("api_model_path"):          # deployment-id-only routes: trust only a verified id
        txt = model.lower() if ident.get("verified_routing") else ""
    return next((f for f, rx in FAMILY_RX.items() if re.search(rx, txt)), None)


async def probe(profile: str, ledger: Path) -> dict[str, Any]:
    from zen.providers.base import LLMRequest, Message, load_profiles, make_client
    cfg = load_profiles().get(profile) or {}
    row: dict[str, Any] = {"alias": profile, "requested_model": cfg.get("model"), "expected_family": expected_family(profile, cfg)}
    try:                                                          # max_tokens 1024 for Opus-priced aliases: 2048 x $25/M alone exceeds the $0.05 cap
        cl = make_client(profile, ledger_path=ledger, cache=False)
        r = await cl.complete(LLMRequest(system="You are a connectivity check.", messages=[Message(role="user", content=PROMPT)],
                                         stage="canary", max_tokens=2048 if (cfg.get("pricing") or {}).get("output_per_mtok", 0) <= 10 else 1024, metadata={"ref": f"canary-{profile}"}))
        ident = (r.raw or {}).get("_identity") or {}
        row.update({"served_model": (ident.get("api_model_path") or "").replace("models/", "") or (r.raw or {}).get("modelVersion") or r.model,   # fix 5
                    "resolved_provider": ident.get("api_host"), "api_model_path": ident.get("api_model_path"), "model_group": ident.get("model_group"),
                    "deployment_id": ident.get("deployment_id"), "verified_routing": ident.get("verified_routing"), "response_model": r.model,
                    "served_family": served_family(ident, r.model or ""), "reasoning_tokens": r.usage.reasoning_tokens,
                    "reasoning_reported": "reasoning_tokens" in json.dumps((r.raw or {}).get("usage") or {}) or "thinking_tokens" in json.dumps((r.raw or {}).get("usage") or {})
                                          or "thoughtsTokenCount" in json.dumps((r.raw or {}).get("usageMetadata") or {}),
                    "output_tokens": r.usage.output_tokens, "cost_usd": r.usage.cost_usd, "answer_ok": "12:30" in (r.text or "")})
    except Exception as e:  # noqa: BLE001
        row.update({"error": f"{type(e).__name__}: {str(e)[:200]}"})
    why = []
    if row.get("error"): why.append("request failed")
    else:
        if row["served_family"] != row["expected_family"]: why.append(f"family {row['served_family']!r} != alias family {row['expected_family']!r}")
        if row["reasoning_tokens"] > REASONING_MAX: why.append(f"reasoning {row['reasoning_tokens']} tokens for a one-word reply (not off/low)")
        if row["expected_family"] == "google" and not row["reasoning_reported"]: why.append("reasoning tokens not reported")
    row["passed"] = not why; row["why"] = why
    row["quarantined"] = row["expected_family"] in QUARANTINED and not row["passed"]
    return row


TOOL_PROBE_TOOLS = [
    {"name": "get_price", "description": "On-road price of a car variant.", "parameters": {"type": "object", "properties": {
        "model": {"type": "string"}, "seats": {"type": "integer", "enum": [5, 7]}}, "required": ["model", "seats"]}},
    {"name": "check_stock", "description": "Stock at the dealership for a car variant.", "parameters": {"type": "object", "properties": {
        "model": {"type": "string"}, "seats": {"type": "integer", "enum": [5, 7]}}, "required": ["model", "seats"]}}]
TOOL_PROBE_PROMPT = ("Synthetic connectivity check. Call get_price AND check_stock for model 'Testcar', seats 7, in parallel in this "
                     "same turn. Then report both results in one short sentence.")


async def tool_probe(profile: str, ledger: Path) -> dict[str, Any]:
    """tool-canary/1 (GOLD-T1b): one live Vertex agent exchange with an integer enum, a parallel function call and a tool_fault (one
    of the two results is an error). Passes when the enum comes back as an int, there are >= 2 parallel calls, and the follow-up with
    the grouped responses is accepted (no HTTP 400) and returns text. Synthetic prompt only."""
    from zen.providers.base import LLMRequest, Message, make_client
    row: dict[str, Any] = {"alias": profile, "probe": "tool_fault+parallel"}
    try:
        cl = make_client(profile, ledger_path=ledger, cache=False)
        msgs = [Message(role="user", content=TOOL_PROBE_PROMPT)]
        r1 = await cl.complete(LLMRequest(system="You are a dealership assistant. Use the tools.", messages=msgs, tools=TOOL_PROBE_TOOLS,
                                          stage="canary", max_tokens=2048, metadata={"ref": f"canary-tools-{profile}-1"}))
        calls = r1.tool_calls; row["parallel_calls"] = len(calls)
        row["enum_restored"] = bool(calls) and all(isinstance((c.get("arguments") or {}).get("seats"), int) for c in calls)
        msgs.append(Message(role="assistant", content=r1.text or "", tool_calls=calls))
        for i, c in enumerate(calls):
            payload = {"error": {"code": "TIMEOUT", "message": "backend timeout", "retryable": True}} if i == 0 else {"ok": True, "value": 7}
            msgs.append(Message(role="tool", content=json.dumps(payload), tool_call_id=c.get("id"), name=c["name"]))
        r2 = await cl.complete(LLMRequest(system="You are a dealership assistant. Use the tools.", messages=msgs, tools=TOOL_PROBE_TOOLS,
                                          stage="canary", max_tokens=2048, metadata={"ref": f"canary-tools-{profile}-2"}))
        row["follow_up_ok"] = bool((r2.text or "").strip() or r2.tool_calls)
    except Exception as e:  # noqa: BLE001
        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    why = []
    if row.get("error"): why.append("request failed: " + row["error"])
    else:
        if row["parallel_calls"] < 2: why.append(f"{row['parallel_calls']} function calls (need 2 parallel)")
        if not row["enum_restored"]: why.append("integer enum not restored")
        if not row["follow_up_ok"]: why.append("no reply after the grouped responses")
    row["passed"] = not why; row["why"] = why
    return row


CACHE_FILLER = ("Reference note for a connectivity check. This paragraph is synthetic filler used only to make the prompt long enough to "
                "test prompt caching; it contains no customer or production text. ")


async def cache_probe(profile: str, ledger: Path, min_tokens: int = 4096) -> dict[str, Any]:
    """fix 8: send the same >= min_tokens prompt twice; report whether the second request got cached reads."""
    from zen.providers.base import LLMRequest, Message, make_client
    system = CACHE_FILLER * (min_tokens * 4 // len(CACHE_FILLER) + 40)        # ~4.6k+ tokens of synthetic text
    out: dict[str, Any] = {"prompt_chars": len(system)}
    try:
        cl = make_client(profile, ledger_path=ledger, cache=False)
        for k in (1, 2):
            r = await cl.complete(LLMRequest(system=system, messages=[Message(role="user", content="Reply with OK.")], stage="canary",
                                             max_tokens=1024, metadata={"ref": f"canary-cache-{profile}-{k}"}))
            out[f"request_{k}"] = {"input_tokens": r.usage.input_tokens, "cached_tokens": r.usage.cached_tokens}
        out["cached_reads"] = (out["request_2"]["cached_tokens"] or 0) > 0
        out["prompt_tokens"] = out["request_1"]["input_tokens"]
    except Exception as e:  # noqa: BLE001
        out["error"] = f"{type(e).__name__}: {str(e)[:160]}"
    return out


async def run(profiles: list[str], out: Path, cache_probes: list[str] | None = None, tool_probes: list[str] | None = None) -> dict[str, Any]:
    """Probe each alias under a $0.05 governor of its own; returns the manifest block."""
    d = Path(out) / "canary"; d.mkdir(parents=True, exist_ok=True)
    keep = {k: os.environ.get(k) for k in ("ZEN_SPEND_CAP_USD", "ZEN_BUDGET_LEDGER_DIRS", "ZEN_REASONING_BUDGET")}
    os.environ.update({"ZEN_SPEND_CAP_USD": str(CAP_USD), "ZEN_BUDGET_LEDGER_DIRS": str(d), "ZEN_REASONING_BUDGET": "1"})
    try:
        rows = [await probe(p, d / "api_ledger.jsonl") for p in profiles]
        for r in rows:
            if r["alias"] in (cache_probes or []) and r["passed"]:
                r["cache_probe"] = await cache_probe(r["alias"], d / "api_ledger.jsonl")
        for r in rows:
            if r["alias"] in (tool_probes or []):
                r["tool_probe"] = await tool_probe(r["alias"], d / "api_ledger.jsonl")
                if not r["tool_probe"]["passed"]:
                    r["passed"] = False; r["why"] = list(r.get("why") or []) + ["tool probe: " + "; ".join(r["tool_probe"]["why"])]
    finally:
        for k, v in keep.items():
            if v is None: os.environ.pop(k, None)
            else: os.environ[k] = v
    from zen.providers.costs import rows as _rows
    spend = round(sum((r.get("cost_usd") or 0) for r in _rows(d / "api_ledger.jsonl")), 6) if (d / "api_ledger.jsonl").exists() else 0.0
    res = {"version": VERSION, "cap_usd": CAP_USD, "spend_usd": spend, "aliases": rows,
           "quarantined_families": sorted(QUARANTINED - {r["expected_family"] for r in rows if r["passed"]})}
    (d / "CANARY.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


def require(res: dict[str, Any], roles: dict[str, str]) -> None:
    """Fail the run unless every alias a role uses passed, and the audit family differs from the author family (A10)."""
    by = {r["alias"]: r for r in res["aliases"]}
    bad = {role: by.get(p, {}).get("why") or ["not probed"] for role, p in roles.items() if not by.get(p, {}).get("passed")}
    if bad:
        raise SystemExit(f"canary/1: run refused: {bad}")
    if "audit" in roles and by[roles["audit"]]["served_family"] == by[roles["author"]]["served_family"]:
        raise SystemExit("canary/1: run refused: the audit runs on the author's family")
    if "agent" in roles:                                          # GOLD-T1: no auditor shares the reference agent's family
        same = [r for r, p in roles.items() if r.startswith("audit") and by[p]["served_family"] == by[roles["agent"]]["served_family"]]
        if same: raise SystemExit(f"canary/1: run refused: {same} run on the agent's family")
