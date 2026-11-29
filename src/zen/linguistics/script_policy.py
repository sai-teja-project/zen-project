"""Per-layer script policies (registries/linguistic/script_policies.yaml)."""
from __future__ import annotations

from functools import lru_cache

import yaml

from zen.paths import PROMPTS

PATH = PROMPTS.parent / "registries" / "linguistic" / "script_policies.yaml"


@lru_cache(maxsize=1)
def _doc() -> dict:
    return yaml.safe_load(PATH.read_text(encoding="utf-8"))


def policy(language: str, layer: str) -> dict:
    d = _doc()
    name = d["layers"].get(layer)
    return {"profile": name, **d["profiles"][name]} if name else {}


def prompt_rule(language: str) -> str:
    """One paragraph for the generation prompt, rendered from the registry (not hand-written per prompt)."""
    d = _doc()
    loans = ", ".join(d.get("loanwords_native", {}).get(language, []))
    lines = []
    for layer, label in (("reference_speech", "customer reference_text"), ("stt", "stt_final text"), ("agent_raw", "agent raw_text")):
        p = policy(language, layer)
        lines.append(f"- {label}: vernacular words in the native script; English words used as English in Latin script; "
                     f"brands, models, registration numbers and IDs exactly as in the records ({p['profile']}).")
    return ("Script conventions (the same word must keep its script from what was said to what the agent received; "
            "a script change is NOT a recognition error and must not be used to create one):\n" + "\n".join(lines)
            + (f"\n- Established loanwords written natively: {loans}." if loans else ""))
