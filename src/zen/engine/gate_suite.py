"""gate-suite/1 (v2.5 A3, owner 2026-11-28): one hash over every active gate rule, recorded in every run manifest and every re-score.
Two results are comparable only when their gate_suite_version is equal. The hash covers the gate, validator, realism, draft-check and
deterministic-pass code and the registries they read (sorted paths; file bytes). No model call."""
from __future__ import annotations

import hashlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FILES = [
    "src/zen/engine/v2_gates.py", "src/zen/engine/audit_gate.py", "src/zen/engine/planted_lines.py", "src/zen/engine/storyline.py",
    "src/zen/validation/validators.py", "src/zen/validation/grounding.py", "src/zen/validation/spoken_numbers.py",
    "src/zen/simulation/realism_gate.py", "src/zen/simulation/author_mode.py", "src/zen/simulation/stt_channel.py",
    "src/zen/simulation/loanword_normaliser.py", "src/zen/simulation/derived_totals.py", "src/zen/simulation/world_check.py",
    "src/zen/evaluation/designed_items.py", "scripts/v2_run.py",
    "src/zen/engine/tool_integrity.py", "src/zen/engine/v3_turn_gates.py", "src/zen/engine/question_kinds.py",   # amendment 8
    "src/zen/engine/adjudicator.py", "tests/gate_kats/adjudication_drift/labels.json",                          # amendment 12
    "registries/linguistic/l2_loanword_map.yaml", "registries/linguistic/stopwords_and_consent.yaml",
    "registries/evaluation/v2_tiers.yaml", "registries/evaluation/check_templates.yaml", "registries/engine_profiles.yaml",
]


def components() -> dict[str, str]:
    out = {}
    for f in sorted(FILES):
        p = REPO / f
        out[f] = hashlib.sha256(p.read_bytes()).hexdigest()[:12] if p.exists() else "missing"
    return out


def version() -> str:
    h = hashlib.sha256("\n".join(f"{k}={v}" for k, v in components().items()).encode()).hexdigest()[:16]
    return f"gate-suite/1:{h}"
