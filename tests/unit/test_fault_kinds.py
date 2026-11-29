"""fault-kinds/1 (call-spec amendment 1.7): 4xx with a reason, empty, partial and malformed tool results as planted faults."""
import asyncio
import collections


def test_planner_draws_fault_kinds_per_tool_type():
    from zen.engine.planner import FAULT_KINDS, fault_kind, plan_v2
    from zen.registries.domain import load_tools
    tl = load_tools("automotive")
    ks = collections.Counter()
    for seed in (31, 32, 33, 34):
        for p in plan_v2({"items": {}}, {}, 40, seed, exclude=["AUT-ARCH-SALES-EMI"]):
            for c in p["conditions"]:
                if c["condition"].startswith("tool_fault:"):
                    t = tl[c["condition"][11:]]
                    assert c["fault_type"] in FAULT_KINDS["mutating" if t.mutating else "read"]
                    ks[c["fault_type"]] += 1
    assert {"empty_result", "partial_result", "schema_mismatch", "http_4xx_reason"} & set(ks)


def test_degraded_result_is_annotated_located_and_counted_as_evidence(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2-single")
    from zen.engine.v2_gates import planted_issues
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    from zen.simulation.runtime import Runtime
    from zen.environment.sandbox import ToolOutcome
    rt = Runtime("hi-IN", {}, 1, None, stochastic=False); rt.start()
    rt.agent_speech("नमस्ते, बताइए?", None)
    rt.tool_call("get_booking", {"booking_id": "BK-1"}, "tc1")
    o = ToolOutcome("get_booking", {"booking_id": "BK-1"}, fault="partial_result", latency_ms=300); o.result = {"status": "booked"}
    ev = rt.tool_outcome("get_booking", "tc1", o)
    assert (ev.annotations or {}).get("fault") == "partial_result"
    rt.agent_speech("जी, booking मिली है पर पूरी details नहीं आ रहीं, मैं दोबारा देखती हूँ।", None); rt.end()
    events = [e.model_dump() for e in rt.events]
    plan = {"conditions": [{"condition": "tool_fault:get_booking", "sub_axis": "A04.S03", "locator": "tool_error_answered", "caller_turn": 2}]}
    trace = {"events": events}
    located = [("tool_error_answered", ev.id, {})]
    assert not [x for x in planted_issues(plan, trace, {}, located) if "not realised" in x]
