"""Run profiles (2026-11-24). "v1" = every validated control on; default for NEW plans. Plans committed before v1 keep their own flags ("legacy"), so
stored calls reproduce. Must be applied before engine modules are imported (several read their flag at import)."""
from __future__ import annotations

V1 = {"ZEN_CUSTOMER_GUARD": "integrity", "ZEN_SILENCE_MODE": "typed", "ZEN_LOOKUP_CHECK": "diagnostic", "ZEN_PROMPT_CONTRACT": "2", "ZEN_AGENT_STYLE": "coach", "ZEN_PROD_KNOWLEDGE": "off",
      "ZEN_CUSTOMER_LENGTH": "legacy", "ZEN_GROUNDING": "enforced", "ZEN_LENGTH_RETRIES": "2", "ZEN_CALL_LENGTH": "soft", "ZEN_AGENT_RULES": "2", "ZEN_AGENT_LINT": "1", "ZEN_LINT_RETRIES": "2",
      "ZEN_AGENT_BREVITY": "1", "ZEN_AGENT_QUESTION_DRAW": "1", "ZEN_SPEECH_NORMALIZER": "1", "ZEN_NUMBER_PROFILE": "romanised_auto", "ZEN_EVENT_SCHEDULE": "1", "ZEN_FAULT_TARGETS": "expected",
      "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_QUALIFY_REF": "independent", "ZEN_GATE_MODE": "segment", "ZEN_GATE_FIRST": "1",
      "ZEN_VALIDATOR_FIX": "1", "ZEN_JUDGE_CITATIONS": "1", "ZEN_END_STATE": "1", "ZEN_PREFIX_CLEAN": "1", "ZEN_EXEMPLARS_AUTHORISED": "0", "ZEN_LIVE_VIEW_CHECK": "1", "ZEN_AGENT_VIEW_MODE": "per_trace", "ZEN_TAG_RUBRIC": "1", "ZEN_DESIGNED_APPLICABLE": "1"}      # one check per call: 1 of 54 stored calls disagreed. Live check restored 2026-11-24: 1 of 10 one-check calls had an agent error (owner rule: above 5%)
# v1.2 (2026-11-25): v1 plus lifecycle-fix/1, design-check/1 and check-lint/1. Calls made under v1 keep reproducing.
V1_2 = {**V1, "ZEN_LIFECYCLE_FIX": "1", "ZEN_DESIGN_CHECKS": "1", "ZEN_CHECK_LINT": "1", "ZEN_INVOKE_RULE": "1", "ZEN_TOOL_CHAIN": "1", "ZEN_TRIGGER_CHANNEL": "1", "ZEN_BRANCH_AFTER_ONLY": "1"}
# ZEN_JUDGE_FIX is left out on purpose: the owner's labels settle it first.
LEGACY_PLANS = {"cplus-" + x for x in ("batch2", "guard-rsa", "stage1", "golden5", "golden5g", "pilot30", "pilot30r2", "tune1", "tune2", "tune3", "repair1", "repair2", "repair3", "abf", "abd", "abf2", "abd2", "v01", "v01lang")}
V1_CALLER = "litellm-deepseek-v4.1-flash-customer"         # 20-call validation passed 2026-11-24; Flash is the fallback
V1_CALLER_FALLBACK = "litellm-gemini-3.7-flash-customer"


def profile_of(plan: dict) -> str:
    p = plan.get("profile")
    if p is None:
        p = "legacy" if plan.get("name", "").rsplit("-", 1)[0] in LEGACY_PLANS else "v1"
    if p not in ("legacy", "v1", "v1.2"):
        raise ValueError(f"unknown profile {p!r}")
    return p


def flags(plan: dict) -> dict[str, str]:
    p = profile_of(plan)
    return dict(V1_2) if p == "v1.2" else dict(V1) if p == "v1" else {}
