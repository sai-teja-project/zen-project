"""Provider-independent LLM interface with caching, retries, concurrency limits and cost accounting.

Model names, endpoints, prices and key env-var names come from configs/providers/*.yaml.
API keys are read from the environment at call time and never written to traces, caches or ledgers.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import yaml

from zen.paths import CONFIGS, DATA
from zen.schemas.checkpoint import Message, Usage


@dataclass
class LLMRequest:
    system: str
    messages: list[Message]
    tools: list[dict[str, Any]] = field(default_factory=list)  # neutral: {name, description, parameters}
    json_schema: dict[str, Any] | None = None  # request structured output when supported
    temperature: float | None = None
    max_tokens: int = 4096
    seed: int | None = None
    stage: str = "unspecified"  # generation | audit | candidate | judge
    metadata: dict[str, Any] = field(default_factory=dict)  # never sent to the API; mock providers may read it
    # cache-layout/1: the first `stable_prefix` characters of `system` are identical on every turn of the call; caching
    # providers put their breakpoint there. None = the whole system string is one block. Never changes the text itself.
    stable_prefix: int | None = None

    def cache_key(self, profile: str) -> str:
        blob = json.dumps({
            "p": profile, "s": self.system, "m": [m.model_dump() for m in self.messages], "t": self.tools,
            "j": self.json_schema, "temp": self.temperature, "max": self.max_tokens, "seed": self.seed,
            "mock": self.metadata.get("cache_salt"),
        }, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(blob.encode()).hexdigest()


@dataclass
class LLMResponse:
    text: str
    tool_calls: list[dict[str, Any]]  # [{id, name, arguments}]
    usage: Usage
    model: str
    profile: str
    raw: dict[str, Any] = field(default_factory=dict)
    cached: bool = False
    error: str | None = None


class ProviderError(Exception):
    def __init__(self, msg: str, retryable: bool = False, status: int | None = None):
        super().__init__(msg)
        self.retryable, self.status = retryable, status


class NoSpendError(RuntimeError):
    """spend-guard/1: a provider call attempted in no-spend mode (rescore / report scripts)."""


class BudgetExhausted(ProviderError):
    """Raised before sending a request whose worst-case cost would exceed the remaining budget."""


class ProviderConfigError(ProviderError):
    pass


class Provider:
    """Base adapter. Subclasses implement `_call`."""

    kind = "base"

    def __init__(self, profile: str, cfg: dict[str, Any]):
        self.profile = profile
        if cfg.get("base_url_env"):  # e.g. a LiteLLM proxy whose URL lives only in the environment
            base = os.environ.get(cfg["base_url_env"], "")
            if not base:
                raise ProviderConfigError(f"profile {profile}: environment variable {cfg['base_url_env']} is not set")
            cfg = {**cfg, "base_url": base.rstrip("/") + cfg.get("base_url_path", "")}
        self.cfg = cfg
        self.model = cfg.get("model") or os.environ.get(cfg.get("model_env", ""), "")
        self.pricing = cfg.get("pricing", {})
        self.params = cfg.get("params", {})

    def api_key(self) -> str:
        env = self.cfg.get("api_key_env")
        key = os.environ.get(env, "") if env else ""
        if env and not key:
            raise ProviderConfigError(f"profile {self.profile}: environment variable {env} is not set")
        return key

    def cost(self, u: Usage) -> float:
        p = self.pricing
        if not p:
            return 0.0
        # categories are disjoint: fresh input + cache read + cache write = input; reasoning is inside output
        fresh = max(0, u.input_tokens - u.cached_tokens - u.cache_write_tokens)
        inp = p.get("input_per_mtok", 0)
        return round((fresh * inp + u.cached_tokens * p.get("cached_input_per_mtok", inp)
                      + u.cache_write_tokens * p.get("cache_write_per_mtok", inp)
                      + u.output_tokens * p.get("output_per_mtok", 0)) / 1e6, 6)

    def worst_case_cost(self, req: "LLMRequest") -> float:
        """Upper bound for one request before it is sent: prompt chars/2 as uncached tokens (conservative for Indic
        scripts) at the highest input price + max_tokens at the output price."""
        p = self.pricing
        if not p:
            return 0.0
        chars = len(req.system or "") + sum(len(m.content or "") + len(json.dumps(m.tool_calls or [])) for m in req.messages)
        chars += len(json.dumps(req.tools or [])) + len(json.dumps(req.json_schema or {}))
        inp = max(p.get("input_per_mtok", 0), p.get("cache_write_per_mtok", 0))
        return round((chars / 2 * inp + req.max_tokens * p.get("output_per_mtok", 0)) / 1e6, 6)

    def check_identity(self, raw: dict[str, Any]) -> dict[str, Any]:
        """Compare serving metadata with the profile's verified routing. Mismatch -> non-retryable error."""
        exp = self.cfg.get("expect")
        h = (raw or {}).get("_http") or {}
        out = {"requested_alias": self.model, **h, "verified_routing": None}
        if exp:
            bad = []
            # Some proxy routes (LiteLLM /v1/messages) omit group/api-base headers but always send the deployment id.
            # A deployment id verified earlier against api-base headers is accepted as equivalent evidence.
            if not h.get("model_group") and not h.get("api_host") and h.get("deployment_id"):
                ok = h["deployment_id"] in (exp.get("deployment_ids") or [])
                out["verified_routing"] = ok; out["verified_by"] = "deployment_id"
                if not ok:
                    out["routing_mismatch"] = [f"unverified deployment {h['deployment_id']!r} and no routing headers"]
                return out
            if exp.get("model_group") and h.get("model_group") != exp["model_group"]:
                bad.append(f"model_group {h.get('model_group')!r} != {exp['model_group']!r}")
            loc = f"{h.get('api_host') or ''}/{h.get('api_model_path') or ''}"
            if exp.get("api_base_contains") and exp["api_base_contains"] not in loc:
                bad.append(f"api base {loc!r} lacks {exp['api_base_contains']!r}")
            out["verified_routing"] = not bad
            if bad:
                out["routing_mismatch"] = bad
        return out

    async def _call(self, req: LLMRequest) -> LLMResponse:  # pragma: no cover - abstract
        raise NotImplementedError


class Ledger:
    """Append-only cost/usage ledger (one JSONL row per API attempt). Stages are kept separate."""

    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, **row: Any) -> None:
        row.setdefault("ts", time.time())
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def rows(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return [json.loads(l) for l in self.path.read_text(encoding="utf-8").splitlines() if l.strip()]

    def summary(self) -> dict[str, Any]:
        out: dict[str, dict[str, float]] = {}
        for r in self.rows():
            s = out.setdefault(r["stage"], {"api_calls": 0, "cache_hits": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "errors": 0})
            if r.get("cached"):
                s["cache_hits"] += 1
            else:
                s["api_calls"] += 1
            s["input_tokens"] += r.get("input_tokens", 0)
            s["output_tokens"] += r.get("output_tokens", 0)
            s["cost_usd"] = round(s["cost_usd"] + r.get("cost_usd", 0.0), 6)
            s["errors"] += 1 if r.get("error") else 0
            if r.get("usage_estimated"):
                s["tokens_are_estimates"] = True
        return out


from zen.live import events as _LV  # noqa: E402  live-view/1 choke point


class Client:
    """Wraps a provider with disk cache, retry/backoff, concurrency limit and ledger."""

    def __init__(self, provider: Provider, ledger: Ledger | None = None, cache_dir: Path | None = None,
                 concurrency: int = 4, max_retries: int = 3, dry_run: bool = False):
        self.p = provider
        self.ledger = ledger
        self.cache_dir = cache_dir
        self.sem = asyncio.Semaphore(concurrency)
        self.max_retries = max_retries
        self.dry_run = dry_run
        self.guard: Callable[[float], bool] | None = None   # called with worst-case cost before every paid request

    def _cache_path(self, key: str) -> Path | None:
        return self.cache_dir / key[:2] / f"{key}.json" if self.cache_dir else None

    async def complete(self, req: LLMRequest) -> LLMResponse:
        key = req.cache_key(self.p.profile)
        cp = self._cache_path(key)
        if cp and cp.exists():
            d = json.loads(cp.read_text(encoding="utf-8"))
            resp = LLMResponse(text=d["text"], tool_calls=d["tool_calls"], usage=Usage(), model=d["model"],
                               profile=self.p.profile, raw={}, cached=True)
            self._log(req, resp, key, rid=_LV.new_req_id())
            return resp
        if self.p.kind not in ("mock", "handoff"):            # privacy-guard/1 (incident #4 fix): nothing production-derived leaves
            from zen.privacy.prod_index import check_request, note_request
            hits = check_request(req)
            if not hits and _LV.enabled():
                noted = note_request(req)
                if noted:
                    _LV.emit("privacy_note", "engine", {"stage": req.stage, "ref": (req.metadata or {}).get("ref"), "hits": noted,
                                                        "scope": "model-written call content (privacy-guard/2: logged, not blocked)"}, profile=self.p.profile)
            if hits:
                rid = _LV.new_req_id()
                _LV.emit("privacy_guard", "engine", {"req_id": rid, "decision": "refused", "stage": req.stage, "ref": (req.metadata or {}).get("ref"),
                                                     "hits": hits}, profile=self.p.profile)
                e = ProviderError(f"privacy guard: request contains {len(hits)} production-derived string(s) "
                                  f"(> 5 words or < 5 production records); refused before sending", retryable=False)
                self._log_error(req, key, e, 0, rid=rid, not_sent=True, privacy_guard=hits)
                raise e
        if self.dry_run and self.p.kind != "mock":
            raise ProviderError(f"dry-run: refusing paid call to profile {self.p.profile}")
        if os.environ.get("ZEN_NO_SPEND") == "1" and self.p.kind not in ("mock", "handoff"):   # spend-guard/1 (owner, 2026-11-27)
            raise NoSpendError(f"no-spend mode (ZEN_NO_SPEND=1): refusing provider call to {self.p.profile}")
        delay = 1.0
        last: Exception | None = None
        for attempt in range(self.max_retries + 1):
            async with self.sem:
                rid = _LV.new_req_id(); _LV.req_id.set(rid)
                worst = self.p.worst_case_cost(req)
                if self.guard is not None and self.p.kind not in ("mock", "handoff") and not self.guard(worst):
                    _LV.emit("governor", "engine", {"req_id": rid, "decision": "refused", "by": "budget guard", "worst_case_usd": worst}, profile=self.p.profile)
                    self._log_error(req, key, ProviderError("budget: request refused before sending"), attempt, rid=rid, worst_case_usd=worst)
                    raise BudgetExhausted(f"budget: worst-case request cost ${worst:.4f} would exceed the remaining budget")
                from zen.providers import governor
                if governor.enabled() and self.p.kind not in ("mock", "handoff"):   # budget-fit/1 (v2.5 A2): shrink max_tokens to what
                    floor_ = int((self.p.cfg.get("min_output_tokens") or {}).get(req.stage, 0) or 0)  # the cap still allows, never below the
                    fit = governor.fit_max_tokens(req.max_tokens, worst, self.p.pricing.get("output_per_mtok", 0), floor_)  # stage floor
                    if fit and fit < req.max_tokens:
                        import copy as _copy
                        req = _copy.copy(req); req.metadata = {**(req.metadata or {}), "max_tokens_clamped_from": req.max_tokens}
                        req.max_tokens = fit; worst = self.p.worst_case_cost(req)
                resv = governor.Reservation(worst) if governor.enabled() and self.p.kind not in ("mock", "handoff") else None
                ok_ = resv.acquire() if resv is not None else None
                if resv is not None:
                    _LV.emit("governor", "engine", {"req_id": rid, "decision": "allowed" if ok_ else "refused", "worst_case_usd": worst,
                                                    "spent_usd": governor.spent(), "cap_usd": os.environ.get("ZEN_SPEND_CAP_USD"),
                                                    "max_tokens": req.max_tokens, "clamped_from": (req.metadata or {}).get("max_tokens_clamped_from")}, profile=self.p.profile)
                if resv is not None and not ok_:
                    self._log_error(req, key, ProviderError("governor: request refused before sending"), attempt, rid=rid, refused_usd=worst, not_sent=True)
                    raise BudgetExhausted(f"governor: ${governor.spent():.3f} spent; this request could pass the ${os.environ['ZEN_SPEND_CAP_USD']} cap")
                t0 = time.perf_counter()
                try:
                    resp = await self.p._call(req)
                    resp.usage.latency_ms = round((time.perf_counter() - t0) * 1000, 1)
                    resp.usage.cost_usd = self.p.cost(resp.usage)          # before any check: billed either way
                    ident = self.p.check_identity(resp.raw)
                    ident["response_id"] = str((resp.raw or {}).get("id") or "")[:40] or None
                    if self.p.cfg.get("omit_sampling") and req.temperature is not None:
                        ident["sampling_omitted"] = {"temperature": req.temperature}
                    resp.raw["_identity"] = ident
                    if ident.get("verified_routing") is False:
                        self._log(req, resp, key, attempt=attempt, rid=rid)
                        rid = _LV.new_req_id(); _LV.req_id.set(rid)   # the raise below is logged as its own error row
                        raise ProviderError(f"routing changed for {self.p.profile}: {ident['routing_mismatch']}", retryable=False)
                    resp.usage.latency_ms = round((time.perf_counter() - t0) * 1000, 1)
                    resp.usage.cost_usd = self.p.cost(resp.usage)
                    self._log(req, resp, key, attempt=attempt, rid=rid)
                    if cp:
                        cp.parent.mkdir(parents=True, exist_ok=True)
                        cp.write_text(json.dumps({"text": resp.text, "tool_calls": resp.tool_calls, "model": resp.model}, ensure_ascii=False))
                    return resp
                except ProviderError as e:
                    last = e
                    self._log_error(req, key, e, attempt, rid=rid, **({"worst_case_usd": worst} if resv is not None else {}))
                    if not e.retryable or attempt == self.max_retries:
                        raise
                    if getattr(e, "length_exhausted", False):    # retry-budget/1 (2026-11-26): reasoning used the whole budget
                        cap = int(self.p.cfg.get("generation_max_tokens") or 32000)
                        if (req.max_tokens or 0) >= cap or getattr(req, "_length_retried", False):
                            raise
                        import copy as _copy
                        req = _copy.copy(req); req.max_tokens = min(cap, 2 * (req.max_tokens or 4000)); req._length_retried = True
                finally:
                    if resv is not None:
                        resv.release()
            await asyncio.sleep(delay)
            delay = min(delay * 2, 30)
        raise last  # type: ignore[misc]

    def _log(self, req: LLMRequest, resp: LLMResponse, key: str, attempt: int = 0, rid: str | None = None) -> None:
        rid = rid or _LV.new_req_id(); live = _LV.enabled()
        _LV.emit_request(req, rid=rid, provider=self.p, resp=resp, attempt=attempt, ledger=str(self.ledger.path) if self.ledger else None)
        if self.ledger:
            ident = (resp.raw or {}).get("_identity") or {}
            from zen.providers.costs import LEDGER_VERSION, inr_rate, role_of, served_model
            row_ident = {"identity": ident or None}
            self.ledger.record(ledger_version=LEDGER_VERSION, role=role_of(req.stage), alias=self.p.model,
                               served_model=served_model(row_ident), batch=bool((resp.raw or {}).get("_batch")), retry_index=attempt,
                               cost_inr=round(resp.usage.cost_usd * inr_rate(), 4), trace=req.metadata.get("trace"), item=req.metadata.get("item"),
                               stage=req.stage, profile=self.p.profile, model=resp.model, cached=resp.cached,
                               attempt=attempt, request_hash=key[:16], input_tokens=resp.usage.input_tokens,
                               output_tokens=resp.usage.output_tokens, cached_tokens=resp.usage.cached_tokens,
                               cache_write_tokens=resp.usage.cache_write_tokens, reasoning_tokens=resp.usage.reasoning_tokens,
                               max_tokens=req.max_tokens, identity=ident or None,
                               finish=(resp.raw or {}).get("stop_reason") or (((resp.raw or {}).get("choices") or [{}])[0].get("finish_reason")),
                               latency_ms=resp.usage.latency_ms, cost_usd=resp.usage.cost_usd,
                               usage_estimated=self.p.kind in ("mock", "handoff"), ref=req.metadata.get("ref"), **({"live_req_id": rid} if live else {}))

    def _log_error(self, req: LLMRequest, key: str, e: ProviderError, attempt: int, rid: str | None = None, **kw: Any) -> None:
        import traceback as _tb
        rid = rid or _LV.new_req_id()
        if _LV.enabled():
            tb = _tb.format_exc(); tb = None if tb.startswith("NoneType: None") else tb
            _LV.emit_request(req, rid=rid, provider=self.p, error=e, attempt=attempt, ledger=str(self.ledger.path) if self.ledger else None,
                             extra={"error_context": {k: v for k, v in kw.items()}}, tb=tb)
            kw = {**kw, "live_req_id": rid}
        # A failed request may still be billed by the provider; no usage was returned, so cost is recorded as 0 with
        # cost_unknown=true. Reconcile against provider billing before claiming exact totals.
        if self.ledger:
            from zen.providers.costs import LEDGER_VERSION, role_of
            self.ledger.record(ledger_version=LEDGER_VERSION, role=role_of(req.stage), alias=self.p.model, batch=False, retry_index=attempt,
                               stage=req.stage, profile=self.p.profile, model=self.p.model, cached=False,
                               attempt=attempt, request_hash=key[:16], error=str(e)[:300], status=e.status,
                               ref=req.metadata.get("ref"), cost_usd=0.0, cost_unknown=True, max_tokens=req.max_tokens, **kw)


# ---------------- registry ----------------
_FACTORIES: dict[str, Callable[[str, dict[str, Any]], Provider]] = {}


def register(kind: str):
    def deco(cls):
        _FACTORIES[kind] = cls
        cls.kind = kind
        return cls
    return deco


def load_profiles(path: Path | None = None) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    files = [path] if path else sorted((CONFIGS / "providers").glob("*.yaml"))
    for f in files:
        out.update((yaml.safe_load(f.read_text()) or {}).get("profiles", {}))
    return out


def make_provider(profile: str, profiles: dict[str, dict[str, Any]] | None = None) -> Provider:
    from zen.providers import adapters, handoff, mock  # noqa: F401  (registration side effects)

    profiles = profiles or load_profiles()
    if profile not in profiles:
        raise ProviderConfigError(f"unknown provider profile '{profile}'. Known: {sorted(profiles)}")
    cfg = profiles[profile]
    p = _FACTORIES[cfg["provider"]](profile, cfg)
    from zen.providers.hygiene import check_alias
    check_alias(profile, cfg, p.model)                   # alias-allowlist/1: refuses before any request can be built
    return p


def make_client(profile: str, *, ledger_path: Path | None = None, cache: bool = True, dry_run: bool = False,
                concurrency: int | None = None) -> Client:
    p = make_provider(profile)
    return Client(p, ledger=Ledger(ledger_path) if ledger_path else None,
                  cache_dir=(DATA / "cache" / profile) if cache and p.kind != "handoff" else None,  # handoff files may be revised
                  concurrency=concurrency or p.cfg.get("concurrency", 4), max_retries=p.cfg.get("max_retries", 3),
                  dry_run=dry_run)
