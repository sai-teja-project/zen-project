"""Blind review export for the methodology screening (2026-11-19).

For each situation: the calls of all methods, shuffled under neutral codes (CALL-1..n), method identifiers removed,
with the situation file for reference. Writes:
  review_packet.json   calls by situation (code, readable projection), the rating form, anchors to be filled in
  review_key.json      code -> method (kept separate; never shown to raters)
The projection shows what was said, what STT delivered, what the agent said with the delivered / cut parts, tool calls
and results, runtime events. Ratings are 1-5 with a written reason per criterion, plus a per-situation ranking."""
from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

CRITERIA = ["customer_independence", "spontaneous_native_language", "contextual_depth", "objective_evolution",
            "meaningful_ambiguity", "business_dependencies", "causal_voice_phenomena", "decision_independence",
            "logical_integrity", "outcome_legitimacy"]
LAYERS = {"validity": ["logical_integrity"], "naturalness": ["customer_independence", "spontaneous_native_language",
          "objective_evolution", "causal_voice_phenomena", "decision_independence", "outcome_legitimacy"],
          "benchmark_value": ["contextual_depth", "meaningful_ambiguity", "business_dependencies"]}


def spoken(trace: dict[str, Any]) -> list[str]:
    """Spoken conversation only: what each person said; where the agent was cut off, only what the customer heard,
    marked with an em dash. No STT, tools, runtime events or annotations."""
    ev = trace["events"]; cut = {e.get("source_event_id"): e for e in ev if e["type"] == "tts_interrupted"}
    out = []
    for e in ev:
        if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip():
            c = cut.get(e["id"])
            out.append("Agent: " + ((c["delivered_text"] + " —") if c else e["raw_text"].replace("<end_call/>", "").strip()))
        elif e["type"] == "customer_speech" and (e.get("reference_text") or "").strip():
            out.append("Customer: " + e["reference_text"])
        elif e["type"] == "no_input":
            out.append("Customer: (silence)")
    return out


def blind_trace(rec: dict[str, Any]) -> dict[str, Any]:
    """Complete canonical evidence with method identifiers removed."""
    t = {k: v for k, v in rec["trace"].items() if k != "provenance"}
    return {"trace": t, "receipts": [{k: v for k, v in r.items() if k != "hmac"} | {"signed": True} for r in rec.get("receipts", [])],
            "replay_verification": rec.get("replay", {}), "validation": rec.get("validation", {}), "status": rec.get("status")}


def projection(trace: dict[str, Any]) -> list[str]:
    out = []
    for e in trace["events"]:
        t = e["type"]
        if t == "customer_speech":
            out.append(f"CUSTOMER said: {e.get('reference_text', '')}")
        elif t == "stt_final":
            out.append(f"   agent received (STT): {e.get('text', '')}")
        elif t == "agent_generated":
            out.append(f"AGENT: {e.get('raw_text', '')}")
        elif t == "tts_interrupted":
            out.append(f"   [cut off] customer heard: «{e.get('delivered_text', '')}» / not heard: «{e.get('undelivered_text', '')}»")
        elif t == "tool_call":
            out.append(f"   tool → {e.get('tool_name')}({json.dumps(e.get('arguments'), ensure_ascii=False)})")
        elif t in ("tool_result", "tool_error"):
            out.append(f"   tool ← {json.dumps(e.get('result') if t == 'tool_result' else e.get('error'), ensure_ascii=False)[:300]}")
        elif t in ("no_input", "barge_in", "silence", "business_state_update", "customer_state_update"):
            out.append(f"   [{t}]")
    return out


def export(records: list[dict[str, Any]], situations: dict[str, dict[str, Any]], out_dir: str | Path, seed: int = 7) -> dict[str, str]:
    rng = random.Random(seed); out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    packet, key = {"instructions": "Rate each call on every criterion 1-5 with a written reason; then rank the calls of each "
                                   "situation. Method names are hidden. Naturalness does not require complexity.",
                   "criteria": CRITERIA, "layers": LAYERS,
                   "anchors": {c: {"1": "TO FILL before rating (typical V7 behaviour)", "3": "TO FILL", "5": "TO FILL (reference collection)"} for c in CRITERIA},
                   "situations": []}, {}
    by_sit: dict[str, list] = {}
    for r in records:
        by_sit.setdefault(r["situation_id"], []).append(r)
    n = 0
    for sid, rs in sorted(by_sit.items()):
        rs = rs[:]; rng.shuffle(rs); calls = []
        for r in rs:
            n += 1; code = f"CALL-{n}"; key[code] = {"method": r["method"], "situation": sid, "trace_id": r["trace"].get("trace_id")}
            calls.append({"code": code, "spoken_conversation": spoken(r["trace"]), "readable_trace": projection(r["trace"]),
                          "rating": {c: {"score": None, "reason": ""} for c in CRITERIA}})
            (out / "full_traces").mkdir(exist_ok=True)
            (out / "full_traces" / f"{code}.json").write_text(json.dumps(blind_trace(r), ensure_ascii=False, indent=1, default=str))
        sit = {k: v for k, v in situations[sid].items() if k not in ("world_events",)}
        packet["situations"].append({"situation": sit, "calls": calls, "ranking": {"order": [], "reason": ""}})
    packet["blinding_limits"] = ("Method names, provenance and notes are removed. Structural traces may still hint at the "
                                 "method (e.g. how interruptions are segmented); raters are asked not to guess.")
    (out / "review_packet.json").write_text(json.dumps(packet, ensure_ascii=False, indent=1))
    (out / "review_key.json").write_text(json.dumps(key, indent=1))
    return {"packet": str(out / "review_packet.json"), "key": str(out / "review_key.json")}
