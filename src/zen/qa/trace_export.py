"""trace-format/2: one call record -> trace.json + trace.md in the reference layout. Pure function of stored evidence."""
from __future__ import annotations

import json
from typing import Any

from zen.qa import CHANNEL
from zen.qa.events import realised
from zen.qa.tts_profile import VERSION as TTS_V, check as tts_check

VERSION = "trace-format/2"


def build(rec: dict[str, Any], sit: dict[str, Any] | None, meta: dict[str, Any], checkpoints: list[dict] | None = None,
          qualification: dict[str, dict] | None = None, ledger: list[dict] | None = None) -> dict[str, Any]:
    t = rec.get("trace") or {}; ev = t.get("events") or []; sit = sit or {}
    by = {e["id"]: e for e in ev}
    cut = {e["source_event_id"]: e for e in ev if e["type"] == "tts_interrupted"}
    receipts = [r for r in rec.get("receipts") or [] if "tool" in r and r["tool"] != "__world_event__"]
    turns, k, ri = [], 0, 0
    back = [d for d in rec.get("runtime_decisions") or [] if d.get("kind") == "backchannel_no_cut"]
    res = {e.get("tool_call_id"): e for e in ev if e["type"] in ("tool_result", "tool_error")}
    stt: dict[str, list] = {}
    for e in ev:
        if e["type"] == "stt_final":
            stt.setdefault(e.get("source_event_id"), []).append(e)
    for e in ev:
        if e["type"] == "agent_generated":
            k += 1; c = cut.get(e["id"])
            turns.append({"turn": k, "event": e["id"], "who": "agent", "say": e["raw_text"], "played": c["delivered_text"] if c else e["raw_text"],
                          "played_full": c is None, "tts_findings": tts_check(e["raw_text"], t.get("language", "hi-IN")),
                          **({"cut": {"at_word": len(c["delivered_text"].split()), "unspoken": c["undelivered_text"],
                                      "marker": "agent_reply_interrupted"}} if c else {})})
        elif e["type"] == "customer_speech":
            k += 1
            turns.append({"turn": k, "event": e["id"], "who": "customer", "clean": e.get("reference_text"), "llm_in": [s["text"] for s in stt.get(e["id"], [])],
                          "llm_in_events": [s["id"] for s in stt.get(e["id"], [])], "channel": CHANNEL})
        elif e["type"] == "tool_call":
            o = res.get(e.get("tool_call_id")); r = receipts[ri] if ri < len(receipts) else None; ri += 1
            ok = bool(r and r["tool"] == e["tool_name"] and r["arguments"] == e["arguments"])
            turns.append({"event": e["id"], "who": "tool", "tool": e["tool_name"], "arguments": e["arguments"], "result": (o or {}).get("result"), "error": (o or {}).get("error"),
                          "receipt_id": f"R{r['n']}-{r['hmac'][:8]}" if ok else None, "committed": r.get("committed") if ok else None,
                          **({"marker": "tool_error"} if o and o["type"] == "tool_error" else {})})
        elif e["type"] == "no_input":
            turns.append({"event": e["id"], "who": "marker", "marker": "no_input", "duration_ms": e.get("duration_ms"), "cause": (e.get("annotations") or {}).get("cause", "customer_silent")})
    cust = sit.get("customer") or {}
    hdr = {"G1_use_case": {"scenario": t.get("scenario_id"), **(sit.get("catalog_provenance") or {})}, "G2_direction": sit.get("direction"),
           "G3_recipient": sit.get("recipient") or {"answered_by": "intended"}, "G4_world_state": t.get("initial_state"), "G5_language": t.get("language"),
           "G6_channel": {"kind": CHANNEL, **(sit.get("channel") or {})}, "G7_dynamics": {"caller_acts": "caller-acts/1", "barge_in": "customer-single seeded draws"},
           "G8_release": {"tts_profile": TTS_V, "transcript_format": "2", "observation_profile": "llm-interface/v1", "format": VERSION},
           "G9_customer_brief": {"reason": sit.get("customer_reason_for_call"), "persona": cust.get("persona"), "intentions": [i.get("what") for i in cust.get("intentions") or []]},
           "G10_opportunities": [{"sub_axis": d.get("sub_axis"), "mechanism": d.get("mechanism")} for d in sit.get("opportunity_designs") or []]}
    cps = []
    for c in checkpoints or []:
        h = c["hidden"]; q = (qualification or {}).get(c["checkpoint_id"], {})
        cps.append({"id": c["checkpoint_id"], "boundary": c["boundary_event_id"], "sub_axes": h["applicable_sub_axis_ids"],
                    "acceptable": q.get("acceptable"), "forbidden": q.get("forbidden"), "required": q.get("required"), "oracle_source": "discovery/2 assertions (policy prose); no executable policy graph",
                    "assertions": [{"type": a["type"], "params": a["params"], "description": a.get("description")} for a in h["assertions"]],
                    "qualification": {k2: (h.get("qualification") or {}).get(k2) for k2 in ("status", "attempt", "scoring_version", "item_key")}, "twin": c.get("twin_of"),
                    "reference": [e.get("raw_text") or {"tool": e.get("tool_name"), "arguments": e.get("arguments")} for e in h.get("reference_continuation", [])
                                  if e.get("type") in ("agent_generated", "tool_call")]})
    return {"version": VERSION, "trace_id": t.get("trace_id"), "family_id": t.get("family_id"), "seed": sit.get("seed"), "header": hdr, "models": meta, "channel": CHANNEL,
            "status": rec.get("status"), "ended_by": rec.get("ended_by"), "turns": turns, "backchannels": back, "realised": realised(rec), "checkpoints": cps, "ledger": ledger or []}


def render(tr: dict[str, Any], *, reveal: bool = True) -> str:
    """Markdown. reveal=False drops models, ids and evaluator material (blind review)."""
    o = []
    if reveal:
        o += [f"# {tr['trace_id']} ({tr['family_id']})", "", "```json", json.dumps({"header": tr["header"], "models": tr["models"], "channel": tr["channel"], "seed": tr["seed"]}, ensure_ascii=False, indent=1), "```", ""]
    o.append("```text")
    for x in tr["turns"]:
        if x["who"] == "agent":
            o.append(f"T{x['turn']}  SAY     {x['say']}")
            o.append(f"    PLAYED  (full)" if x["played_full"] else f"    PLAYED  {x['played']}  [agent_reply_interrupted at_word={x['cut']['at_word']} unspoken=\"{x['cut']['unspoken']}\"]")
        elif x["who"] == "customer":
            o.append(f"T{x['turn']}  CLEAN   {x['clean']}")
            o += [f"    LLM_IN  {s}" for s in x["llm_in"]] or ["    LLM_IN  (nothing received)"]
        elif x["who"] == "tool":
            o.append(f"    ⟶ {x['tool']}({json.dumps(x['arguments'], ensure_ascii=False)})  receipt={x['receipt_id']}")
            o.append(f"      ← {json.dumps(x['result'] if x['error'] is None else {'error': x['error']}, ensure_ascii=False)}")
        else:
            o.append(f"    LLM_IN  [{x['marker']} {x.get('duration_ms')}ms]")
    o += ["```", ""]
    if reveal:
        o += ["## Realised faults and dynamics", "", "```json", json.dumps(tr["realised"], ensure_ascii=False, indent=1), "```", "## Checkpoints", "", "```json",
              json.dumps(tr["checkpoints"], ensure_ascii=False, indent=1), "```", "## Ledger", "", "```json", json.dumps(tr["ledger"], ensure_ascii=False, indent=1), "```"]
    return "\n".join(o)
