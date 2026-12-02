"""script-convention/1: the agent output-script rule per locale (registries/meta/script_convention.yaml)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[3] / "registries/meta/script_convention.yaml"


@lru_cache(maxsize=1)
def registry() -> dict:
    return yaml.safe_load(PATH.read_text())["locales"]


def approved_loanwords(locale: str) -> set[str]:
    return set(((registry().get(locale) or {}).get("nativised_loanwords") or {}).get("approved") or [])


def convention_text(locale: str) -> str:
    """the exact block both prompts must contain."""
    c = registry()[locale]; ex = " ; ".join(f'"{e}"' for e in c["examples"])
    words = sorted(approved_loanwords(locale))
    extra = f" These loanwords may be written in native script: {', '.join(words)}." if words else ""
    return f"{c['rule']} Examples: {ex}.{extra}"
