"""fault-bank/1: injects real-call-derived error patterns, only for faults a batch under-produces. Tagged source=fault_bank and
never mixed with real_component or designed. The shipped bank is empty (see registries/faults/fault_bank_v1.yaml)."""
from __future__ import annotations

import re
from pathlib import Path

import yaml

BANK = Path(__file__).resolve().parents[3] / "registries/faults/fault_bank_v1.yaml"


def load(path: Path = BANK) -> list[dict]:
    es = yaml.safe_load(path.read_text())["entries"]
    for e in es:
        if e.get("provenance") != "real_call" or not e.get("evidence"):
            raise ValueError(f"fault bank entry {e.get('id')}: only real-call-derived patterns with evidence are allowed")
    return es


def under_produced(counts: dict[str, int], wanted: dict[str, int]) -> set[str]:
    return {f for f, n in wanted.items() if counts.get(f, 0) < n}


def inject(text: str, needed: set[str], entries: list[dict]) -> tuple[str, dict | None]:
    for e in entries:
        if e["fault"] in needed and re.search(e["pattern"]["find"], text):
            return (re.sub(e["pattern"]["find"], e["pattern"]["replace"], text, count=1),
                    {"fault": e["fault"], "entry": e["id"], "source": "fault_bank", "said": text})
    return text, None
