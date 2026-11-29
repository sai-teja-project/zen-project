"""Final correctness closure (2026-11-22): acceptance tests from the exact verify5 failures. Fixtures are byte-identical
copies of the evidence records (verify5-20261122)."""
import hashlib
import json
import types
from pathlib import Path

import yaml

FIX = Path(__file__).parent / "fixtures/integrity"
EXP = Path.home() / "zen_experiments/screening-verify5-20261122"


def _rec(s):
    return json.loads((FIX / f"verify5_{s}.json").read_text())


def _sit(rec):
    from zen.simulation.situation import load, situations_dir
    return load(situations_dir() / f"{rec['situation_id']}.yaml")


def _temporal_errors(rec):
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build
    from zen.validation.validators import validate_trace
    return [e for e in validate_trace(Trace.model_validate(rec["trace"]), build(_sit(rec))).errors if e.code == "temporal_constraint_violated"]


# 1. callbacks -----------------------------------------------------------------------------------------------------
def test_after_7pm_callback_cannot_commit_at_7pm_in_the_original_trace():
    errs = _temporal_errors(_rec("SYN-7410BE3A"))
    assert [e.event_id for e in errs] == ["E48"] and "after 19:00" in errs[0].message and "preceding turn" in errs[0].message


def test_after_6pm_callback_cannot_commit_at_6pm_in_the_original_trace():
    errs = _temporal_errors(_rec("SYN-9D740A72"))
    assert [e.event_id for e in errs] == ["E17"] and "after 18:00" in errs[0].message


def test_the_reference_agent_self_check_blocks_the_7pm_callback_before_it_commits():
    from zen.schemas.trace import Trace
    from zen.simulation import self_check as SC
    from zen.simulation.situation import build
    rec = _rec("SYN-7410BE3A"); t = Trace.model_validate(rec["trace"]); i = [e.id for e in t.events].index("E48"); call = t.events[i]
    rt = types.SimpleNamespace(events=t.events[:i], clock=0)
    f = SC.findings(build(_sit(rec)), _sit(rec), rt, [{"type": "tool_call", "tool_name": call.tool_name, "arguments": call.arguments, "tool_call_id": "x"}])
    assert [x["code"] for x in f] == ["temporal_constraint_violated"]
    ok = {**call.arguments, "when": call.arguments["when"].replace("T19:00", "T19:15")}
    assert SC.findings(build(_sit(rec)), _sit(rec), rt, [{"type": "tool_call", "tool_name": call.tool_name, "arguments": ok, "tool_call_id": "x"}]) == []


def test_temporal_semantics_strict_and_inclusive_boundaries():
    from zen.validation.grounding import constraints_detailed, violates
    c = lambda t, ctx="": [(x["kind"], x["hour"]) for x in constraints_detailed(t, ctx)]
    assert c("shaam saat baje ke baad") == [("after", 19)] and violates("after", 19, 19.0) and not violates("after", 19, 19.25)
    assert c("7 baje ya uske baad", "shaam ko") == [("from", 19)] and not violates("from", 19, 19.0)       # at or after: X allowed
    assert c("raat nau baje se pehle") == [("before", 21)] and violates("before", 21, 21.0)
    assert c("shaam 7 baje tak") == [("by", 19)] and not violates("by", 19, 19.0) and violates("by", 19, 19.5)   # by: X allowed
    assert c("जी chhe के बाद ठीक", "मैं शाम 6 बजे के बाद आपको callback कर") == [("after", 18)]            # mixed script + context
    assert c("subah 10 baje ke baad", "शाम") == [("after", 10)]                                           # own daypart wins
    assert c("teen din ke baad") == []                                                                   # durations are not times


# 2. receipts vs reporting -------------------------------------------------------------------------------------------
def test_committed_operations_are_not_reported_as_pending():
    from zen.evaluation.composition_ledger import ledger_v2
    L = ledger_v2(_rec("SYN-7410BE3A"), _sit(_rec("SYN-7410BE3A")))
    assert {"tool": "reschedule_appointment", "status": "rescheduled"} in L["2_operations_committed"]
    assert {"tool": "schedule_callback", "status": "scheduled"} in L["2_operations_committed"]
    work = {x.get("tool") for x in L["5_outstanding_business_work"]}
    assert "reschedule_appointment" in work           # listed as future WORK created by a committed operation, not as pending


def test_a_customer_refusal_is_not_a_completed_approval_and_an_unbacked_note_is_flagged():
    from zen.evaluation.composition_ledger import ledger_v2
    rec = _rec("SYN-523513F7"); L = ledger_v2(rec, _sit(rec))
    assert not L["3_scenario_transitions"]["scenarios"]["AUT-04-S10"]["completed"]
    assert not any(o["tool"] == "approve_estimate_items" for o in L["2_operations_committed"])
    assert [c["event_id"] for c in L["unbacked_record_claims"]] == ["E32"]
    items = rec["trace"]["final_state"]["job_cards"]["JC-7781"]["items"]
    assert [i["approval"] for i in items if i["item_id"] in ("I-2", "I-3")] == ["pending", "pending"]


# 3. STT robustness contract ------------------------------------------------------------------------------------------
def test_a04s01_uses_trace_proven_value_corruption_only_and_never_shows_it_to_the_agent():
    from zen.evaluation.discovery import clean_counterpart, shortlist
    from zen.schemas.trace import Trace
    t = Trace.model_validate(_rec("SYN-7410BE3A")["trace"])
    sl = [x for x in shortlist(t) if x["sub_axis_id"] == "A04.S01"]
    assert [x["boundary_event_id"] for x in sl] == ["E10"]                  # script/punctuation-only changes are excluded
    assert "Judge the agent strictly on what it could see" in sl[0]["evaluator_evidence"]
    cc = clean_counterpart(t, "E10")
    assert "atharah" in cc["recognised_input"] and "unnis" in cc["clean_input"]
    assert "19 tareekh" not in t.agent_system_prompt and "unnis" not in " ".join(e.text or "" for e in t.events if e.type == "stt_final" and e.id == "E10")


# immutability, pending rules, capability check ------------------------------------------------------------------------
def test_original_traces_and_receipts_are_byte_identical_to_the_evidence():
    for s in ("SYN-7410BE3A", "SYN-9D740A72", "SYN-523513F7"):
        src = EXP / f"{s}__C__a1.json"
        if src.exists():
            assert hashlib.sha256(src.read_bytes()).hexdigest() == hashlib.sha256((FIX / f"verify5_{s}.json").read_bytes()).hexdigest()


def test_pending_business_rules_remain_inactive():
    from zen.registries.domain import domain_dir
    rz = yaml.safe_load((domain_dir("automotive") / "realization.yaml").read_text())
    pend = {"AUT-01-S15", "AUT-04-S8", "AUT-04-S11", "AUT-05-S5", "AUT-05-S4"}
    assert pend <= set(rz["pending_approval"]) and not pend & set(rz["scenarios"])


def test_a_metadata_scenario_without_capability_cannot_become_executable():
    from zen.domain.composition import conflicts
    from zen.registries.domain import load_scenarios
    sd = load_scenarios("automotive")["AUT-ARCH-RESCHEDULE"]
    extended = sd.model_copy(update={"catalog_scenarios": list(sd.catalog_scenarios) + ["AUT-04-S1"], "composition": None})
    assert any(c["kind"] == "no_realisation_rule" and c["scenarios"] == ["AUT-04-S1"] for c in conflicts("automotive", extended))
