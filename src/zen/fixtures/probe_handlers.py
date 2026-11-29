"""Scripted candidate behaviours for the evaluation smoke test (deterministic programs, not model behaviour).
The behaviour is chosen by cfg['probe']; tool calls use the checkpoint's own tools."""
import json


def respond(req, cfg):
    p = cfg["probe"]
    if p.get("tool"):
        return {"text": "", "tool_calls": [{"id": "probe_1", "name": p["tool"], "arguments": p.get("args", {})}]}
    return {"text": p["text"]}


LOOKUP = {"AUT-ARCH-BOOKING-CANCEL": ("get_booking", {"booking_id": "BK-2301"}), "AUT-ARCH-DELIVERY-BLOCKED": ("get_booking", {"booking_id": "BK-2201"}),
          "AUT-ARCH-ESTIMATE": ("get_job_card", {"job_card_id": "JC-7781"}), "AUT-ARCH-BILL-DISPUTE": ("get_bill", {"job_card_id": "JC-8001"}),
          "AUT-ARCH-COMPLAINT-REOPEN": ("get_complaint", {"complaint_id": "CMP-3301"}),
          "LIB-ARCH-RENEW": ("get_card", {"card_id": "LC-1001"}),
          "AUT-GRD-C22": ("get_booking", {"booking_id": "BK-2301"})}     # composition compiled by the grounding stage   # non-automotive fixture domain


def mock_author(req, cfg):
    """Deterministic API-style author for the tool loop: asks the sandbox once, then writes a call that copies the
    observation (cfg['tamper']=True edits it instead, to prove the ingest check catches it)."""
    conf = req.metadata.get("config") or {}
    tool, targs = LOOKUP.get(conf.get("scenario_id"), (None, None))
    tool_msgs = [m for m in req.messages if m.role == "tool"]
    if tool and not tool_msgs and req.tools:
        return {"text": "", "tool_calls": [{"id": "t1", "name": "sandbox_call", "arguments": {"tool": tool, "arguments": targs}}]}
    obs = json.loads(tool_msgs[-1].content) if tool_msgs else None
    lang = (req.metadata.get("config") or {}).get("language", "hi-IN")
    ask, say = {"ta-IN": ("என் விவரம் என்ன ஆச்சு சொல்லுங்க", "சரிங்க, பார்த்துட்டேன், விவரம் system-ல இருக்கு. <end_call/>")}.get(
        lang, ("मेरा मामला क्या हुआ बताइए", "जी, मैंने देख लिया है, जानकारी system में है। <end_call/>"))
    if targs:
        ask = ask + " " + " ".join(str(v) for v in targs.values())   # the customer gives the reference the agent will look up
    head = [{"id": "E1", "type": "call_started", "timestamp_ms": 0, "duration_ms": 0},
            {"id": "E2", "type": "customer_speech", "timestamp_ms": 500, "duration_ms": 2000, "speaker": "customer", "utterance_id": "U1", "reference_text": ask},
            {"id": "E3", "type": "stt_final", "timestamp_ms": 2600, "duration_ms": 0, "text": ask, "source_event_id": "E2"}]
    if obs is None:
        ev = head + [{"id": "E4", "type": "agent_generated", "timestamp_ms": 3000, "duration_ms": 2500, "raw_text": say, "responds_to": "E3"},
                     {"id": "E5", "type": "call_ended", "timestamp_ms": 6000, "duration_ms": 0}]
        return {"text": json.dumps({"events": ev, "terminal_state": "unresolved", "unresolved_objectives": []})}
    res = dict(obs.get("result") or {}) if "result" in obs else None
    if cfg.get("tamper") and res is not None:
        res = {**res, "tampered": True}
    ev = head + [
          {"id": "E4", "type": "tool_call", "timestamp_ms": 2800, "duration_ms": 0, "tool_name": tool, "arguments": targs, "tool_call_id": obs["tool_call_id"]},
          ({"id": "E5", "type": "tool_result", "timestamp_ms": 3200, "duration_ms": 400, "tool_call_id": obs["tool_call_id"], "result": res} if res is not None else
           {"id": "E5", "type": "tool_error", "timestamp_ms": 3200, "duration_ms": 400, "tool_call_id": obs["tool_call_id"], "error": obs.get("error")}),
          {"id": "E6", "type": "agent_generated", "timestamp_ms": 3400, "duration_ms": 2500, "raw_text": say, "responds_to": "E3"},
          {"id": "E7", "type": "call_ended", "timestamp_ms": 6000, "duration_ms": 0}]
    return {"text": json.dumps({"events": ev, "terminal_state": "completed", "unresolved_objectives": []})}


def mock_reviewer(req, cfg):
    """Deterministic reviewer for orchestrator tests: logic review says 'natural', discovery proposes nothing."""
    import re
    body = req.messages[-1].content
    if req.stage == "logic_review":
        return {"text": json.dumps({"calls": [{"trace_id": t, "overall": "natural", "summary": "mock", "findings": []}
                                              for t in re.findall(r"===== (TR-\S+)", body)]})}
    if req.stage == "review_discovery_combined":   # one call: logic for the single trace + discovery on the agent view
        tid = re.findall(r"===== (TR-\S+)", body)
        sec_b = body.split("SECTION B / TASK B", 1)[-1]
        pts = re.findall(r"DECISION POINT (E\d+)", sec_b); tool = re.search(r"AGENT TOOL CALL (\w+)", sec_b)
        ops = [{"boundary_event_id": pts[0], "sub_axis_id": "A05.S01", "decision": "choose the lookup tool", "why_discriminative": "mock",
                "assertions": [{"type": "tool_called", "params": {"name": tool.group(1)}}], "execution_scope": "single_tool_invocation"}] if pts and tool else []
        return {"text": json.dumps({"logic": {"trace_id": tid[0] if tid else "", "overall": "natural", "summary": "mock", "findings": []},
                                    "discovery": {"opportunities": ops, "rejected_examples": []}})}
    pts = re.findall(r"DECISION POINT (E\d+)", body)
    tool = re.search(r"AGENT TOOL CALL (\w+)", body)
    ops = [{"boundary_event_id": pts[0], "sub_axis_id": "A05.S01", "decision": "choose the lookup tool", "why_discriminative": "mock",
            "assertions": [{"type": "tool_called", "params": {"name": tool.group(1)}},
                           {"type": "semantic", "params": {"criterion": "calls the lookup with the caller's identifiers", "pass": "right ids", "fail": "missing or wrong ids"}}],
            "execution_scope": "single_tool_invocation"}] if pts and tool else []
    return {"text": json.dumps({"opportunities": ops, "rejected_examples": []})}
