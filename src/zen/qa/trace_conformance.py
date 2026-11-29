"""Conformance gate (trace-conformance/1) on an exported trace. stage="pre" runs before discovery (no checkpoints or downstream
ledger exist yet); stage="final" also needs checkpoints to be well formed and a per-stage ledger. Deterministic."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "trace-conformance/1"
HEADER = [f"G{i}_" for i in range(1, 11)]
VERSIONS = ("tts_profile", "transcript_format", "observation_profile")
SOURCES = {"real_component", "fault_bank", "designed"}
CANARY = re.compile(r"\b(sub_axis|OD-A\d|A0\d\.S0\d|legitimate_outcomes|AGENT DEPLOYER|opportunity_design|generation_intent|chosen_act|disclosed_slots)", re.I)


def check(tr: dict[str, Any], validator_errors: list[str], hidden: list[str] | None = None, stage: str = "pre") -> list[str]:
    """validator_errors: codes from the CURRENT validators (number/date/amount grounding lives there). hidden: canary strings."""
    p = []
    h = tr.get("header") or {}
    p += [f"header_missing:{g.rstrip('_')}" for g in HEADER if not any(k.startswith(g) for k in h)]
    p += [f"header_version_missing:{v}" for v in VERSIONS if not (h.get("G8_release") or {}).get(v)]
    for k in ("models", "family_id", "channel"):
        if not tr.get(k):
            p.append(f"missing:{k}")
    if tr.get("seed") is None:
        p.append("missing:seed")
    if not tr.get("turns"):
        return p + ["no_turns"]
    for x in tr["turns"]:
        w, e = x.get("who"), x.get("event")
        if w == "customer":
            if not x.get("clean"):
                p.append(f"customer_clean_missing@{e}")
            if "llm_in" not in x:
                p.append(f"customer_llm_in_missing@{e}")
        elif w == "agent":
            if not x.get("say") or "played" not in x:
                p.append(f"agent_say_or_played_missing@{e}")
            if x.get("played_full") is False and not (x.get("cut") or {}).get("unspoken"):
                p.append(f"cut_without_unspoken@{e}")
            p += [f"{f['code']}@{e}" for f in x.get("tts_findings") or []]
        elif w == "tool" and not x.get("receipt_id"):
            p.append(f"tool_without_receipt@{e}")
        elif w == "marker" and not x.get("marker"):
            p.append(f"marker_missing@{e}")
        vis = " ".join(x.get("llm_in") or [])
        if CANARY.search(vis) or any(c and c in vis for c in hidden or []):
            p.append(f"hidden_material_in_llm_in@{e}")
    p += [f"ungrounded:{c}" for c in validator_errors if c.startswith(("ungrounded", "hidden_reference_leak", "unbacked_record_claim"))]
    r = tr.get("realised")
    if not isinstance(r, dict) or "faults" not in r or "background_noise" not in r:
        p.append("fault_log_missing")
    else:
        for f in r["faults"]:
            if f.get("source") not in SOURCES:
                p.append(f"fault_source_bad@{f.get('event')}")
            if f.get("source") == "real_component" and tr.get("channel") == "text":
                p.append(f"fault_claims_real_component_on_text@{f.get('event')}")
            if f["id"] in ("F1", "F3", "F8") and ("said" not in f or "received" not in f):
                p.append(f"fault_without_said_received@{f.get('event')}")
    if stage == "final":
        if not tr.get("ledger") or any("inr" not in x for x in tr["ledger"]):
            p.append("ledger_missing")
        for c in tr.get("checkpoints") or []:
            p += [f"checkpoint_{k}_missing@{c.get('id')}" for k in ("acceptable", "forbidden", "sub_axes", "oracle_source", "assertions") if not c.get(k)]
            p += [f"checkpoint_{k}_missing@{c.get('id')}" for k in ("qualification", "twin") if k not in c]
    return p


def hidden_strings(sit: dict[str, Any]) -> list[str]:
    out = [o.get("when") for o in sit.get("legitimate_outcomes") or []] + [d.get("id") for d in sit.get("opportunity_designs") or []]
    return [x for x in out if x and len(x) >= 8]
