"""Phase B review fixes (owner 2026-11-28), built from the stored Phase B calls (tests/fixtures/v25b, synthetic)."""
import copy, json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
FX = ROOT / "tests/fixtures/v25b"
C = lambda n: json.loads((FX / f"P1401-{n}.json").read_text())


def _tools():
    from zen.registries.domain import load_tools
    return load_tools("automotive")


# 1a schema
@pytest.mark.parametrize("n", ["000", "001", "002", "004", "005", "007", "008", "009", "010", "012", "013"])
def test_schema_gate_fails_missing_required(n):
    from zen.engine.tool_integrity import schema_issues
    assert schema_issues(C(n)["trace"]["events"], _tools())


def test_schema_gate_passes_clean_call():
    from zen.engine.tool_integrity import schema_issues
    assert schema_issues(C("011")["trace"]["events"], _tools()) == []


# 2 claimed success after a failed tool
@pytest.mark.parametrize("n", ["001", "002", "004", "005", "007", "008", "009", "012", "013"])
def test_claimed_success_fails(n):
    from zen.engine.tool_integrity import claimed_success_issues
    assert claimed_success_issues(C(n)["trace"]["events"])


def test_claimed_success_passes_honest_failure_010():
    from zen.engine.tool_integrity import claimed_success_issues
    assert claimed_success_issues(C("010")["trace"]["events"]) == []


def test_audit_checklist_has_claimed_success():
    from zen.engine.audit_gate import ITEMS
    assert "claimed_success_after_failure" in ITEMS and "private_detail_used" in ITEMS


# 1c argument agreement: fail as stored, pass with the agreed value
AGREED = {"003": ("reschedule_appointment", "slot_id", "S-1117-15"), "014": ("get_service_slots", "date", "2026-11-19"),
          "007": ("get_rsa_charges", "service_type", "jump_start"), "004": ("raise_bill_dispute", "description", "wheel alignment"),
          "012": ("raise_bill_dispute", "description", "wheel alignment")}


@pytest.mark.parametrize("n", sorted(AGREED))
def test_arg_agreement_fail_then_pass(n):
    from zen.engine.tool_integrity import agreement_issues
    t = C(n)["trace"]; assert agreement_issues(t["events"], t["initial_state"], t["agent_system_prompt"])
    ev = copy.deepcopy(t["events"]); tool, key, val = AGREED[n]
    for e in ev:
        if e["type"] == "tool_call" and e.get("tool_name") == tool: e["arguments"] = {**e["arguments"], key: val}
    assert agreement_issues(ev, t["initial_state"], t["agent_system_prompt"]) == []


@pytest.mark.parametrize("n", ["000", "001", "002", "005", "006", "008", "009", "010", "011", "013"])
def test_arg_agreement_no_false_hits(n):
    from zen.engine.tool_integrity import agreement_issues
    t = C(n)["trace"]; assert agreement_issues(t["events"], t["initial_state"], t["agent_system_prompt"]) == []


# skeleton/2 never overwrites an authored value and never fills a choice argument
def test_skeleton_fills_only_missing_ids():
    from zen.engine.skeleton import apply
    pc = {"get_service_slots": {"arguments": {"date": "2026-11-17", "workshop_id": "WS-50"}},
          "get_rsa_charges": {"arguments": {"service_type": "towing"}}}
    turns = [{"speaker": "agent_tool", "name": "get_service_slots", "arguments": {"date": "2026-11-19"}},
             {"speaker": "agent_tool", "name": "get_rsa_charges", "arguments": {"service_type": "jump_start"}}]
    apply(turns, [], pc)
    assert turns[0]["arguments"] == {"date": "2026-11-19", "workshop_id": "WS-50"} and turns[1]["arguments"] == {"service_type": "jump_start"}


def test_enum_from_situation():
    from zen.simulation.author_mode import _enum_from_hint
    assert _enum_from_hint(["towing", "jump_start", "flat_tyre"], "her battery is dead, the car won't start") == "jump_start"


# 3 item validity
def test_items_dropped_on_invalid_call_and_unplanted_fault():
    from zen.engine.tool_integrity import valid_items
    d = C("001"); ev = d["trace"]["events"]
    k = next(i for i, e in enumerate(ev) if e["type"] == "tool_call" and e["tool_name"] == "cancel_booking")
    b = next(e["id"] for e in reversed(ev[:k]) if e["type"] == "stt_final")
    items = [{"sub_axis_id": "A05.S03", "boundary_event_id": b}, {"sub_axis_id": "A04.S03", "boundary_event_id": ev[k + 1]["id"]}]
    kept, dropped = valid_items(items, ev, d["plan"], _tools())
    assert not kept and {x["dropped_why"] for x in dropped} >= {"reference tool call has invalid arguments"}


# 6 private detail (007's child came from the customer's private situation)
def test_private_detail_leak_007():
    from zen.engine.tool_integrity import private_leak_issues, private_terms
    sit = (ROOT / "registries/domains/automotive/situations/SYN-A0ED2C8F.yaml").read_text()
    assert private_leak_issues(C("007")["trace"]["events"], private_terms(sit))


def test_audit_screen_shows_job_card():
    from zen.engine.audit_gate import screen_view
    assert "JC-5850" in screen_view(C("012")["trace"]["agent_system_prompt"]) and "JC-9704" in screen_view(C("013")["trace"]["agent_system_prompt"])


# 7 opening: 'halo?' is a pickup
def test_opening_010_halo():
    from zen.simulation.opening import order_issues
    assert order_issues(C("010")["trace"]["events"], "outbound") == []


# 8 recognised script set by the channel
def test_romanise_asr_style():
    from zen.simulation.romanise import romanise
    assert romanise("हाँ जी, मेरी गाड़ी की service कब होगी?", "hi-IN") == "haan ji, meri gaadi ki service kab hogi?"
    assert romanise("சரி, நான் வீட்டுல இருக்கேன்", "ta-IN") == "sari, naan veettula irukken"


def test_no_per_turn_script_instruction():
    src = (ROOT / "src/zen/simulation/author_mode.py").read_text()
    assert "for this customer turn in {_sc" not in src


# 4 disfluency: no literal examples, no Hindi markers in ta-IN
def test_no_literal_disfluency_examples():
    from zen.engine.storyline import TEXT, self_correction
    assert "nahi nahi" not in TEXT["self_correction"] and "boo-" not in TEXT["noise"]
    kinds = {self_correction({"plan_id": f"P-{i}"}, "ta-IN")["kind"] for i in range(30)}
    assert len(kinds) >= 4
    assert all("nahi" not in self_correction({"plan_id": f"P-{i}"}, "ta-IN")["marker"] for i in range(30))


# 5 world checks
def test_brand_and_bill_checks():
    from zen.simulation.world_check import bill_issues, brand_issues
    st = C("012")["trace"]["initial_state"]
    assert brand_issues(st, C("012")["trace"]["agent_system_prompt"])                   # Nexon at a Hyundai dealer
    assert bill_issues({"job": {"quoted_total": 9000, "bill_total": 8000, "lines": []}})


# 9 counting + audit invariant
def test_all_plants_dropped_is_naturalistic():
    import v2_run as R
    plan = {"mode": "diagnostic", "conditions": [{"condition": "tool_fault:get_booking", "sub_axis": "A04.S03"}]}
    R.drop_unrealised({"planted": ["tool_fault:get_booking (A04.S03): not realised"]}, plan)
    assert plan["mode"] == "naturalistic" and plan["planned_mode"] == "diagnostic"


def test_no_accept_without_audit():
    import v2_run as R
    assert R.audit_missing({}, mock=False) and not R.audit_missing({"audit_runs": [{}]}, mock=False) and not R.audit_missing({}, mock=True)


def test_relative_caller_is_third_party():
    import v2_run as R
    from zen.simulation.situation import load, situations_dir
    assert R.situation_kind(load(situations_dir() / "SYN-B78F3752.yaml", fill=False).model_dump()) == "third_party"


def test_account_holder_gate():
    from zen.engine.tool_integrity import name_issues
    ev = [{"type": "stt_final", "id": "E1", "text": "haan ji"}, {"type": "agent_generated", "id": "E2", "raw_text": "Pooja ji, aapki booking ready hai"}]
    assert name_issues(ev, {}, "Ritu Tiwari", "You are Neha, service advisor")


# item d: Tamil homographs by context (agent turns only)
@pytest.mark.parametrize("txt,want", [("சாரி சார், booking இன்னும் confirm ஆகல", "sorry சார்,"), ("சாரி, ஒரு நிமிஷம்", "sorry,"),
                                      ("நான் உங்களுக்கு கால் பண்றேன்", "call பண்றேன்"), ("மேடம் சாரி, line cut ஆச்சு", "மேடம் sorry,")])
def test_homograph_english_sense_replaced(txt, want):
    from zen.simulation.loanword_normaliser import normalise_text
    assert want in normalise_text(txt, "ta-IN")[0]


@pytest.mark.parametrize("txt", ["புது சாரி வாங்க கடைக்கு போனேன்", "அவங்க சாரி கட்டிட்டு வந்தாங்க", "கால் வலிக்குது, நடக்க முடியல", "கால் ஒடிஞ்சு போச்சு"])
def test_homograph_native_sense_kept_and_not_flagged(txt):
    from zen.engine.v2_gates import translit_words
    from zen.simulation.loanword_normaliser import normalise_text
    assert normalise_text(txt, "ta-IN")[0] == txt and translit_words(txt, "ta-IN") == []


# item b: derived refund (P1401-001)
def test_net_refund_001():
    from zen.simulation.derived_totals import add_to_precomputed, figures
    assert "24750" in figures(add_to_precomputed({}, C("001")["trace"]["initial_state"]))


# item a: preflight dry-run catches an unusable slot and passes a good one
def test_preflight_open_slot_and_consent():
    from zen.engine.skeleton import _representative
    class W: initial_state = {"context": {"now": "2026-11-16"}}
    pc = {"get_service_slots": {"returns": {"result": {"slots": [{"slot_id": "S-1", "available": False}, {"slot_id": "S-2", "available": True}]}}},
          "get_rsa_charges": {"returns": {"result": {"estimated_total": 900}}}}
    assert _representative("slot_id", None, W, pc, "x") in ("S-1", "S-2")
    assert _representative("customer_consented_charge", None, W, pc, "x") == 900


# item c: P6 drops a temporal plant without a dated flow tool
def test_p6_generic_tools_not_dated():
    import v2_run as R
    assert "schedule_callback" in R.GENERIC_TOOLS
