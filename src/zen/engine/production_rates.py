"""production-rates/1 (call-spec L1 and R5, 2026-11-27). Event rates measured on production aggregates (counts only, never text):
code-only production aggregates (production_aggregates/situation_patterns_v1.json); production_labels/ retired 2026-11-29 (incident)."""
from __future__ import annotations

import json
import re
from functools import lru_cache

ASSUMED = {"language_switch": 0.05}          # used only if a measure is missing


AGG = "registries/linguistic/production_aggregates/situation_patterns_v1.json"   # code-only aggregate (owner approval 2026-11-29)
UC_OF = lambda arch: "sales" if re.search(r"SALES|EMI|TEST-DRIVE|QUOTE", arch or "") else "rsa" if re.search(r"RSA|ROADSIDE", arch or "") else "service"


def rates_for(archetype: str | None = None) -> dict:
    """situation-patterns/1: natural-event rates of THIS call's use case from the code-only production aggregate; the old
    model-labelled reference is used only for events the aggregate does not measure."""
    from zen.paths import PROMPTS
    out = rates()
    f = PROMPTS.parent / AGG
    if f.exists():
        uc = json.loads(f.read_text())["use_cases"].get(UC_OF(archetype)) or {}
        r = uc.get("rates") or {}
        for k, src in (("repeat_request", "repeat_request"), ("language_switch", "language_switch"), ("hello_loop", "hello_loop"),
                       ("caller_busy", "caller_busy_or_later")):
            if src in r: out[k] = {"share": r[src], "source": f"situation-patterns/1 ({UC_OF(archetype)}, {uc.get('calls')} calls, code only)"}
    return out


@lru_cache(maxsize=1)
def rates() -> dict:
    """pooled natural-event rates, CODE ONLY (situation-patterns/1 pooled over use cases); production_labels/ retired (incident)."""
    from zen.paths import PROMPTS
    f = PROMPTS.parent / AGG; out = {}
    if f.exists():
        uc = json.loads(f.read_text())["use_cases"]; n = sum(u["calls"] for u in uc.values()) or 1
        for k, src in (("repeat_request", "repeat_request"), ("language_switch", "language_switch")):
            out[k] = {"share": round(sum(u["rates"].get(src, 0) * u["calls"] for u in uc.values()) / n, 3), "source": f"situation-patterns/1 pooled ({n} calls)"}
    out.setdefault("language_switch", {"share": ASSUMED["language_switch"], "source": "assumed"})
    return out


NATURAL_TEXT = {"language_switch": "at one point the customer says a turn or two in English (for example a figure or a model name), then continues",
                "interruption": "the customer cuts in once while the agent is speaking",
                "repeat_request": "the customer asks the agent to repeat something once",
                "hello_loop": "the line is unclear at the start: the customer says hello twice before the call settles",
                "caller_busy": "the customer is busy and asks to keep it short or to be called later"}
