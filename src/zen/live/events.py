"""live-view/1 event stream (observation only). Append-only <run>/live/events.jsonl.

Enabled only when a run directory is set (set_run() or env ZEN_LIVE_DIR). emit() never raises and never changes engine state:
traces are byte-identical with the stream on and off (tests/unit/test_live_view.py). Anything mentioning ~/zen_private_prod is
redacted before it is written."""
from __future__ import annotations

import contextvars
import hashlib
import json
import os
import re
import threading
import time
from pathlib import Path
from typing import Any

VERSION = "live-view/1"
TYPES = {"run_manifest", "request", "exception", "file_written", "governor", "transport_retry", "decision", "gate_eval", "completeness", "plan", "situation", "storyline", "sandbox_init", "prompt", "model_output", "caller_said", "stt_heard", "agent_said",
         "tool_call", "tool_result", "tool_error", "sandbox_diff", "gate_pass", "gate_fail", "retry", "tighten", "audit", "verdict", "cost",
         "meta_authoring", "meta_review", "meta_alarm"}   # M-META observability (2026-12-01)
ROLES = {"planner", "caller", "agent", "tightener", "audit", "gate", "sandbox", "stt", "engine"}
STAGE_ROLE = {"v3_caller": "caller", "v3_agent": "agent", "v3_tighten": "tightener", "storyline": "planner", "v3_storyline": "planner"}
PRIVATE_MARK = "zen_private_prod"

_dir: contextvars.ContextVar[Path | None] = contextvars.ContextVar("zen_live_dir", default=None)
call_id: contextvars.ContextVar[str | None] = contextvars.ContextVar("zen_live_call", default=None)
turn: contextvars.ContextVar[int | None] = contextvars.ContextVar("zen_live_turn", default=None)
req_id: contextvars.ContextVar[str | None] = contextvars.ContextVar("zen_live_req", default=None)
_lock = threading.Lock()
_seq = [0]


def _next_seq() -> int:
    _seq[0] += 1
    return _seq[0]
_seen_sys: set = set()


def set_run(run_dir: str | Path | None) -> None:
    _dir.set(Path(run_dir).expanduser() if run_dir else None)


def run_dir() -> Path | None:
    d = _dir.get()
    if d is None and os.environ.get("ZEN_LIVE_DIR"):
        d = Path(os.environ["ZEN_LIVE_DIR"]).expanduser()
    return d


def enabled() -> bool:
    return run_dir() is not None


MIN_PRIV = 24


def _private_reason(s: str) -> str | None:
    """incident #4 fix: prod-index/1 decides what is production-derived (in a production record AND in no tracked repo file)."""
    if PRIVATE_MARK in s:
        return "mentions a path under ~/zen_private_prod"
    if len(s) < MIN_PRIV:
        return None
    from zen.privacy.prod_index import index
    return index().reason(s)


def _is_private(s: str) -> bool:
    return _private_reason(s) is not None


def redact(x: Any, _path: str = "payload", _log: list | None = None) -> Any:
    """Replace data sourced from ~/zen_private_prod by a marker that states the reason; every redaction is logged in _log."""
    if isinstance(x, str):
        why = _private_reason(x)
        if why:
            if _log is not None: _log.append({"path": _path, "reason": why, "chars": len(x)})
            return f"[redacted: {why}]"
        return x
    if isinstance(x, dict):
        return {k: redact(v, f"{_path}.{k}", _log) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [redact(v, f"{_path}[{i}]", _log) for i, v in enumerate(x)]
    return x


HOME = str(Path.home())


def dehome(x: Any) -> Any:
    """paths are written relative to ~ (the home directory name is personal); not a redaction, nothing is hidden."""
    if isinstance(x, str):
        return x.replace(HOME, "~") if HOME in x else x
    if isinstance(x, dict):
        return {k: dehome(v) for k, v in x.items()}
    if isinstance(x, list):
        return [dehome(v) for v in x]
    return x


_ENDPOINT = re.compile(r"https?://[A-Za-z0-9.-]*(?:\.run\.app|litellm[A-Za-z0-9.-]*)(?::\d+)?")


def mask_endpoints(x: Any) -> Any:
    """private proxy hosts (Cloud Run / LiteLLM) are written as <private-proxy>; the path stays (endpoint-mask/1)."""
    if isinstance(x, str):
        return _ENDPOINT.sub("<private-proxy>", x) if ("run.app" in x or "litellm" in x) else x
    if isinstance(x, dict):
        return {k: mask_endpoints(v) for k, v in x.items()}
    if isinstance(x, list):
        return [mask_endpoints(v) for v in x]
    return x


def _jsonable(x: Any) -> Any:
    try:
        return mask_endpoints(dehome(json.loads(json.dumps(x, ensure_ascii=False, default=str))))
    except Exception:  # noqa: BLE001
        return str(x)


def emit(type_: str, role: str = "engine", payload: Any = None, *, profile: str | None = None, turn_: int | None = None,
         call: str | None = None) -> None:
    d = run_dir()
    if d is None:
        return
    try:
        red: list = []
        row = {"ts": round(time.time(), 6), "seq": _next_seq(), "call_id": call or call_id.get(), "turn": turn_ if turn_ is not None else turn.get(),
               "role": role, "profile": profile, "type": type_, "payload": redact(_jsonable(payload), "payload", red)}
        if red: row["redactions"] = red
        line = json.dumps(row, ensure_ascii=False) + "\n"
        with _lock:
            (d / "live").mkdir(parents=True, exist_ok=True)
            with open(d / "live" / "events.jsonl", "a", encoding="utf-8") as f:
                f.write(line)
    except Exception:  # noqa: BLE001  observation only: never break the engine
        pass


def new_req_id() -> str:
    import uuid
    return uuid.uuid4().hex[:16]


def _role_of(stage: str | None) -> str:
    st = stage or ""
    return STAGE_ROLE.get(st) or ("audit" if "audit" in st else "judge" if "judge" in st or "blind" in st else "canary" if "canary" in st
                                  else "planner" if "plan" in st or "storyline" in st else st or "engine")


def emit_request(req: Any, *, rid: str, provider: Any, resp: Any = None, error: BaseException | None = None, attempt: int = 0,
                 ledger: str | None = None, extra: dict | None = None, tb: str | None = None) -> None:
    """THE choke point (called from Client._log/_log_error, the same place the ledger row is written): one `request` event per
    attempt with the exact request, the raw response or the error, tokens, latency, cost and whether the cost is assumed."""
    if not enabled():
        return
    try:
        d = run_dir(); sysp = req.system or ""; h = hashlib.sha256(sysp.encode()).hexdigest()[:16]
        key = (str(d), h); repeat = key in _seen_sys; _seen_sys.add(key)
        msgs = [{"role": m.role, "content": m.content, **({"tool_calls": m.tool_calls} if getattr(m, "tool_calls", None) else {}),
                 **({"tool_call_id": m.tool_call_id} if getattr(m, "tool_call_id", None) else {})} for m in (req.messages or [])]
        cfg = getattr(provider, "cfg", {}) or {}; kind = getattr(provider, "kind", None)
        base = str(cfg.get("base_url") or "")
        endpoint = base.split("?")[0] if base else (f"{kind}: model {getattr(provider, 'model', '?')}, location {cfg.get('location') or cfg.get('region') or 'default'} (project not recorded)" if kind else None)
        request = {"stage": req.stage, "ref": (req.metadata or {}).get("ref"), "system_sha": h, "system": None if repeat else sysp,
                   "system_repeat": repeat, "messages": msgs, "tools": req.tools, "max_tokens": req.max_tokens,
                   "temperature": getattr(req, "temperature", None), "stable_prefix": getattr(req, "stable_prefix", None),
                   "metadata": req.metadata, "params": getattr(provider, "params", None), "model_alias": getattr(provider, "model", None),
                   "provider_kind": kind, "endpoint": endpoint}
        out: dict[str, Any] = {"req_id": rid, "attempt": attempt, "ledger": ledger, "request": request}
        if resp is not None:
            raw = getattr(resp, "raw", {}) or {}; u = resp.usage
            out["response"] = {"text": resp.text, "tool_calls": resp.tool_calls, "model": resp.model, "cached": resp.cached,
                               "finish": raw.get("stop_reason") or (((raw.get("choices") or [{}])[0]).get("finish_reason") if isinstance(raw.get("choices"), list) else None),
                               "identity": raw.get("_identity"), "http": raw.get("_http")}
            out["usage"] = {k: getattr(u, k, None) for k in ("input_tokens", "output_tokens", "cached_tokens", "cache_write_tokens",
                                                             "reasoning_tokens", "latency_ms", "cost_usd")}
            pr = getattr(provider, "pricing", {}) or {}
            out["cost"] = {"usd": getattr(u, "cost_usd", 0.0), "source": "configured price table" if pr else "no price configured",
                           "assumed": (not pr) or str(kind or "").startswith("vertex") or bool(cfg.get("pricing_assumed")),
                           "estimated_usage": kind in ("mock", "handoff")}
        if error is not None:
            out["error"] = {"type": type(error).__name__, "message": str(error), "status": getattr(error, "status", None),
                            "retryable": getattr(error, "retryable", None), "traceback": tb}
        if extra: out.update(extra)
        emit("request", _role_of(req.stage), out, profile=getattr(provider, "profile", None))
    except Exception:  # noqa: BLE001
        pass


def emit_exception(where: str, exc: BaseException, **ctx: Any) -> None:
    import traceback as _tb
    emit("exception", "engine", {"where": where, "type": type(exc).__name__, "message": str(exc),
                                 "traceback": "".join(_tb.format_exception(type(exc), exc, exc.__traceback__)), **ctx})


_hooked = [False]


def install_hooks() -> None:
    """file writes and uncaught exceptions become events (observation only: the original calls run unchanged)."""
    if _hooked[0]:
        return
    _hooked[0] = True
    import builtins, pathlib, sys
    _open, _wt, _wb = builtins.open, pathlib.Path.write_text, pathlib.Path.write_bytes
    busy = threading.local()

    def note(path, how):
        if getattr(busy, "on", False): return  # noqa: E701
        try:
            sp = str(path)
            if sp.endswith("live/events.jsonl"): return  # noqa: E701
            busy.on = True; emit("file_written", "engine", {"path": sp, "how": how})
        finally:
            busy.on = False

    def open_(file, mode="r", *a, **k):
        f = _open(file, mode, *a, **k)
        if any(c in mode for c in "wax+") and not isinstance(file, int): note(file, f"open({mode})")
        return f

    def wt(self, *a, **k):
        r = _wt(self, *a, **k); note(self, "write_text"); return r

    def wb(self, *a, **k):
        r = _wb(self, *a, **k); note(self, "write_bytes"); return r
    builtins.open = open_; pathlib.Path.write_text = wt; pathlib.Path.write_bytes = wb
    prev = sys.excepthook

    def hook(t, e, tb):
        try:
            emit_exception("uncaught", e)
        finally:
            prev(t, e, tb)
    sys.excepthook = hook


def manifest(args: dict, extra: dict | None = None) -> dict:
    """run_manifest: git commit + dirty flag, config, profile/prompt versions, ZEN_* environment flags (credential-named variables are
    not recorded at all; their names are listed)."""
    import subprocess
    repo = Path(__file__).resolve().parents[3]

    def git(*a):
        try: return subprocess.run(["git", *a], cwd=repo, capture_output=True, text=True, timeout=10).stdout.strip()
        except Exception: return None  # noqa: E701
    cred = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", re.I)
    env = {k: v for k, v in os.environ.items() if k.startswith("ZEN_") and not cred.search(k)}
    m = {"live_view": VERSION, "git_commit": git("rev-parse", "HEAD"), "git_dirty": bool(git("status", "--porcelain")),
         "git_dirty_files": (git("status", "--porcelain") or "").splitlines()[:200], "args": args, "env_flags": env,
         "env_not_recorded": sorted(k for k in os.environ if cred.search(k)), "python": __import__("sys").version.split()[0], **(extra or {})}
    emit("run_manifest", "engine", m)
    return m


def read(run: str | Path) -> list[dict]:
    p = Path(run).expanduser() / "live" / "events.jsonl"
    if not p.exists():
        return []
    out = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            pass
    return out
