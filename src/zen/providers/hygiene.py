"""Model hygiene (alias-allowlist/1 and family-separation/1, 2026-11-24). Config checks only; no requests."""
from __future__ import annotations

import os
import re
from typing import Any

ALLOWED = {"claude-sonnet-anthropic", "gemini-3.7-flash", "gemma-4-26b-full", "text-embedding-model",
           "hydrogen-judge", "gemini-4-hydrogen", "gemini-4-neon", "gemini-3.8-flash"}   # vertex-direct/1: judge/audit only   # A12 (owner 2026-11-28): judge/audit only; must pass canary/1 before use
PINNED_ONLY = {"deepseek-v4.1-flash-or"}
# mislabelled aliases served Gemini 3.6 Flash (2026-11-18); the last two have no routing check
BLOCKED = {"smart-router", "claude-sonnet-5", "deepseek-v4-flash-fireworks", "minimax-m3-fireworks", "glm-5p3-flash-fireworks",
           "claude-fable-anthropic", "deepseek-v4-flash-isoquant", "claude-opus-anthropic"}
BLOCKED_RE = re.compile(r"opus|fable", re.I)                  # every Opus and Fable alias, in every project role
# owner amendment 2026-11-27 (discrimination pilot): Opus may be EVALUATED as a candidate; it stays blocked as author, caller,
# agent, judge or any other engine role. Routing verified 2026-11-27: api.anthropic.com (docs/amendments/2026-11-27-opus-candidate.md)
CANDIDATE_ONLY = {"claude-opus-anthropic"}
# owner amendment GOLD-T1 (2026-11-29, docs/amendments/2026-11-29-gold-t1-opus-roles.md): Opus 5.5 is the CALLER, a blocking auditor
# and a blind judge for GOLD-T1, through this ONE named profile only. It is never the reference agent (author of agent turns).
ENGINE_OPUS_PROFILES = {"engine-claude-opus", "engine-claude-opus-cached"}   # -cached: owner 2026-12-02 (Opus cache probe; explicitly identified candidate route, same alias via the Anthropic protocol; never a default or the baseline)
LOCAL = {"mock", "handoff"}                                   # no network
NO_TOOLS = {"gemma-4-26b-full"}                               # until a native tool-call test is approved


def _pinned(cfg: dict[str, Any]) -> bool:
    pv = (cfg.get("params") or {}).get("provider") or {}
    return bool(pv.get("order") or pv.get("only")) and pv.get("allow_fallbacks") is False


def check_alias(profile: str, cfg: dict[str, Any], model: str) -> None:
    from zen.providers.base import ProviderConfigError
    if cfg.get("provider") in LOCAL:
        return
    m = model or ""
    if profile.startswith("candidate-") and m in CANDIDATE_ONLY:   # amendment 2026-11-27: evaluated subject, never an engine role
        return
    if profile in ENGINE_OPUS_PROFILES and m in CANDIDATE_ONLY:   # GOLD-T1 amendment 2026-11-29
        return
    # integrity incident 2026-11-29 14:17: the proxy served Gemini 3.6 Flash for both DeepSeek aliases. Every DeepSeek alias is on
    # hold for every role until the model check (canary) verifies a real DeepSeek route; only a canary-only process may call it.
    if re.search(r"deepseek", m, re.I) and os.environ.get("ZEN_DEEPSEEK_CANARY_ONLY") != "1":
        raise ProviderConfigError(f"profile {profile}: {m!r} is on integrity hold (2026-11-29: proxy served Gemini); canary-only until verified")
    if m in BLOCKED or BLOCKED_RE.search(m):
        raise ProviderConfigError(f"profile {profile}: model alias {m!r} is hard-blocked (owner decision 2026-11-24)")
    if m in PINNED_ONLY:
        if not _pinned(cfg):
            raise ProviderConfigError(f"profile {profile}: {m!r} needs OpenRouter provider pinning (params.provider.order/only with allow_fallbacks: false)")
        return
    if profile.startswith("screen-") and m in {"gemini-3.5-flash-lite", "openai/gpt-oss-120b-maas"}:   # owner 2026-12-01: stage 1 screening only
        return
    # Evaluated (candidate) models are the benchmark's subjects, not engine roles: any non-blocked model may be evaluated.
    if profile.startswith("candidate-"):
        return
    if m and m not in ALLOWED:
        raise ProviderConfigError(f"profile {profile}: model alias {m!r} is not on the allowlist {sorted(ALLOWED)}")


def check_tools(model: str, tools: list) -> None:
    if tools and model in NO_TOOLS:
        from zen.providers.base import ProviderConfigError
        raise ProviderConfigError(f"{model!r} may not take tool-calling roles until a native tool-call test is approved")


def family(model: str) -> str:
    m = (model or "").lower()
    for f, rx in (("claude", "claude|anthropic"), ("gemma", "gemma"), ("gemini", "gemini"), ("deepseek", "deepseek"), ("mock", "mock")):
        if re.search(rx, m):
            return f
    return m


# (maker role, checker role): the same model family may not do both
SEPARATE = [("item_review", "discovery"), ("valid_variant_writer", "judge"), ("training_teacher", "training_quality_judge"),
            ("author", "judge"), ("agent", "judge")]          # dual-engine plan: the judge's family never writes agent turns


def check_family_separation(roles: dict[str, str]) -> list[str]:
    """roles: {role: model alias or profile}. Returns violations (empty = fine); absent roles are skipped."""
    return [f"{a} and {b} are both {family(roles[a])}" for a, b in SEPARATE
            if roles.get(a) and roles.get(b) and family(roles[a]) == family(roles[b])]


def require_family_separation(roles: dict[str, str]) -> None:
    v = check_family_separation(roles)
    if v:
        from zen.providers.base import ProviderConfigError
        raise ProviderConfigError("family separation: " + "; ".join(v))



# role-only models (owner, 2026-11-26): gemini-4-hydrogen may be used ONLY as the zen-v3 caller -- never author, agent or judge
ROLE_ONLY = [(re.compile(r"hydrogen", re.I), {"caller"})]


def check_role(model: str, role: str) -> None:
    for rx, ok in ROLE_ONLY:
        if rx.search(model or "") and role not in ok:
            from zen.providers.base import ProviderConfigError
            raise ProviderConfigError(f"{model!r} may only be used as {sorted(ok)}, not as {role!r}")
