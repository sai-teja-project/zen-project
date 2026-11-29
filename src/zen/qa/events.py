"""Realised faults and dynamics of one call record, with their source. Text channel: real_component never occurs."""
from __future__ import annotations

from typing import Any

from zen.qa import CHANNEL


def realised(rec: dict[str, Any]) -> dict[str, list[dict]]:
    ev = (rec.get("trace") or {}).get("events") or []
    said = {e["id"]: e.get("reference_text") for e in ev if e["type"] == "customer_speech"}
    faults, dyn, noise = [], [], []
    for e in ev:
        src = "designed"
        if e["type"] == "stt_final":
            for x in e.get("stt_errors") or []:
                f = {"numeric": "F1", "phonetic": "F3", "premature_endpoint": "F8"}.get(x["type"], "F3")
                faults.append({"event": e["id"], "id": f, "kind": x.get("mechanism") or x["type"], "said": said.get(e.get("source_event_id")), "received": e.get("text"),
                               "source": x.get("source", src), "calibrated": bool(x.get("calibrated", False))})
        elif e["type"] == "tts_interrupted":
            faults.append({"event": e["id"], "id": "F11", "kind": "agent_reply_interrupted", "source": src, "calibrated": False})
        elif e["type"] == "no_input":
            lost = (e.get("annotations") or {}).get("cause") == "line_dropout"
            (faults if lost else dyn).append({"event": e["id"], "id": "F13" if lost else "D3", "kind": "line_dropout" if lost else "no_input", "source": src, "calibrated": False,
                                              **({"said": said.get(e["annotations"]["lost_event"]), "received": ""} if lost else {})})
        elif e["type"] == "tool_error":
            faults.append({"event": e["id"], "id": "F16", "kind": "tool_error", "source": src, "calibrated": False})
    for d in rec.get("runtime_decisions") or []:
        if d.get("kind") == "backchannel_no_cut":
            faults.append({"event": d.get("event"), "id": "F12", "kind": "backchannel_not_cut", "source": "designed", "calibrated": False})
    acts = {}
    for q in rec.get("requests") or []:
        if q.get("role") == "customer":
            a = q.get("chosen_act"); acts[a] = acts.get(a, 0) + 1
            d = {"self_correct": "D2", "hold": "D3", "ask_repeat": "D6", "several_details": "D7", "correct": "D1" if q.get("cut_in") else None}.get(a)
            if d:
                dyn.append({"turn": q["turn"], "id": d, "kind": a, "source": "designed" if (q.get("draws") or {}).get("offer") == a else "caller", "calibrated": False})
    return {"faults": faults, "dynamics": dyn, "background_noise": noise, "caller_acts": acts, "channel": CHANNEL}
