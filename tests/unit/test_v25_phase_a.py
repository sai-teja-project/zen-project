"""v2.5 Phase A unit tests (owner 2026-11-28). Built from the named group1-b1 traces (fixtures in tests/fixtures/v25, synthetic data)."""
import json, os, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
FX = ROOT / "tests/fixtures/v25"
B1 = Path.home() / "zen_experiments/group1-b1/calls"


# ---------------- A5 derived totals: P1101-004, -023, -033
@pytest.mark.parametrize("tid,want", [("P1101-004", {19920}), ("P1101-023", {27690, 32370}), ("P1101-033", {7680, 29880})])
def test_a5_derived_totals_cover_flagged_figures(tid, want):
    from zen.simulation.derived_totals import derive
    fx = json.loads((FX / "a5_totals.json").read_text())[tid]
    got = set(derive(fx["tool_results"]["get_job_card"]).values())
    assert want <= got, (tid, sorted(got))


def test_a5_precomputed_allowlist_is_deterministic():
    from zen.simulation.derived_totals import add_to_precomputed, figures
    fx = json.loads((FX / "a5_totals.json").read_text())["P1101-004"]["tool_results"]["get_job_card"]
    a = add_to_precomputed({"get_job_card": {"returns": fx}}); b = add_to_precomputed({"get_job_card": {"returns": json.loads(json.dumps(fx))}})
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True) and "19920" in figures(a)


def test_a5_gst_and_balance():
    from zen.simulation.derived_totals import derive
    d = derive({"subtotal": 10000, "gst_rate": 18, "paid": 5000})
    assert d["gst"] == 1800 and d["total_with_gst"] == 11800 and d["balance"] == 6800


# ---------------- A4 free-text tool arguments: P1101-000, -005, -017, -024 (pass); invented facts still fail
def _a2(tid):
    from zen.schemas.trace import Trace
    from zen.validation.validators import ValidationReport, check_tool_args_dialogue
    d = json.loads((B1 / f"{tid}.json").read_text()); t = Trace.model_validate(d["trace"])
    r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r); return [e.message for e in r.errors]


@pytest.mark.skipif(not B1.exists(), reason="group1-b1 run not on this machine")
@pytest.mark.parametrize("tid", ["P1101-000", "P1101-005", "P1101-017", "P1101-024"])
def test_a4_free_text_paraphrase_passes(tid):
    assert _a2(tid) == []


def test_a4_invented_entities_fail():
    from zen.validation.validators import free_text_issues
    ctx = "customer Karan booking BK-1054 status resolved on 2026-11-07"; w = set(ctx.lower().split())
    assert free_text_issues("Karan ji; booking BK-1054 ke baare mein sirf batani hai", ctx, ctx, "hi-IN", w) == []
    bad = " ".join(free_text_issues("Refund approved for BK-9999 on 12 Nov, told Suresh", ctx, ctx, "hi-IN", w))
    for x in ("BK-9999", "11-12", "approved", "Suresh"):
        assert x in bad


def test_a4_status_synonym_grounded():
    from zen.validation.validators import free_text_issues
    ctx = "complaint CMP-9594 status resolved"
    assert free_text_issues("complaint CMP-9594 closed but noise returned", ctx, ctx, "hi-IN", set(ctx.split())) == []


# ---------------- A6 loanword normaliser: positives P1101-001, -006, -009, -031; negatives P1101-010 (சாரி), -014 and -032 (கால்)
def _cases(tid):
    return json.loads((FX / "a6_loanwords.json").read_text())[tid]


@pytest.mark.parametrize("tid,words", [("P1101-001", ["செக்"]), ("P1101-006", ["நம்பர்"]), ("P1101-009", ["चेक"]), ("P1101-031", ["நம்பர்", "செக்"])])
def test_a6_positive_replacements(tid, words):
    from zen.simulation.loanword_normaliser import normalise_text
    fx = _cases(tid); hit = 0
    for c in fx["cases"]:
        if c["native"] in words and c["draft_reconstructed"]:
            new, log = normalise_text(c["draft_reconstructed"], fx["language"])
            assert c["native"] not in new and (c["native"], c["english"]) in [(a, b.lower()) for a, b in log], (tid, c)
            hit += 1
    assert hit


@pytest.mark.parametrize("tid,word", [("P1101-010", "சாரி"), ("P1101-014", "கால்"), ("P1101-032", "கால்")])
def test_a6_homographs_replaced_only_in_english_context(tid, word):
    """superseded by owner item d (2026-11-28): a homograph is replaced exactly when its context is the English sense."""
    from zen.simulation.loanword_normaliser import english_sense, normalise_text
    fx = _cases(tid); seen = 0
    for c in fx["cases"]:
        d = c["draft_reconstructed"]
        if c["native"] == word and d:
            k = d.index(word); eng = english_sense(word, d[:k], d[k + len(word):], fx["language"])
            new, log = normalise_text(d, fx["language"])
            assert (word in [a for a, _ in log]) == bool(eng); seen += 1
    assert seen


def test_a6_suffix_kept_and_customer_untouched():
    from zen.simulation.loanword_normaliser import normalise_turns
    turns = [{"speaker": "agent", "text": "உங்க நம்பர்ல செக் பண்றேன்"}, {"speaker": "customer", "said": "நம்பர் சொல்றேன்"}]
    log = normalise_turns(turns, "ta-IN")
    assert turns[0]["text"] == "உங்க numberல check பண்றேன்" and turns[1]["said"] == "நம்பர் சொல்றேன்" and len(log) == 2


def test_a6_l2_gate_still_flags_homograph():
    from zen.engine.v2_gates import translit_words
    assert "கால்" in translit_words("நான் கால் பண்றேன்", "ta-IN")


# ---------------- A2 completeness + budget fit
def test_a2_draft_incomplete_classes():
    from types import SimpleNamespace as N
    from zen.simulation.author_mode import draft_incomplete
    assert draft_incomplete(N(raw={"stop_reason": "max_tokens"}), {"turns": [1, 2]}) == "finish_reason=max_tokens"
    assert draft_incomplete(N(raw={"choices": [{"finish_reason": "length"}]}), {}) == "finish_reason=length"
    assert draft_incomplete(N(raw={}), {}) == "not valid JSON"
    assert "< 2" in draft_incomplete(N(raw={}), {"turns": [{}]})
    assert draft_incomplete(N(raw={"stop_reason": "end_turn"}), {"turns": [{}, {}]}) is None


def _sim_run(tmp_path, clamp: bool, n=10, call_cost=0.088, cap=1.0, max_tokens=16000):
    """Ten authoring requests of storyline-t1 size (input part ~$0.05) under a $1 cap: how many are sent."""
    from zen.providers import governor
    os.environ.update({"ZEN_SPEND_CAP_USD": str(cap), "ZEN_BUDGET_LEDGER_DIRS": str(tmp_path)})
    tmp_path.mkdir(parents=True, exist_ok=True); led = tmp_path / "api_ledger.jsonl"; led.write_text(""); sent = 0
    for _ in range(n):
        mt = max_tokens; worst = 0.05 + mt * 10 / 1e6
        if clamp:
            fit = governor.fit_max_tokens(mt, worst, 10.0, 9000)
            if fit: mt = fit; worst = 0.05 + mt * 10 / 1e6
        r = governor.Reservation(worst)
        if not r.acquire(): break
        with open(led, "a") as f: f.write(json.dumps({"cost_usd": call_cost}) + "\n")
        r.release(); sent += 1
    return sent


def test_a2_budget_fit_sends_more_calls_and_keeps_cap(tmp_path):
    """storyline-t1 cost $0.107 per call: the old reservation (32k output) stopped at 6; budget-fit/1 reaches 9 (10 x 0.107 > $1, so 10
    is impossible at that cost). At <= $0.088 per call all 10 fit. The cap is never passed."""
    from zen.providers import governor
    assert _sim_run(tmp_path / "a", False, call_cost=0.107, max_tokens=32000) == 6
    assert _sim_run(tmp_path / "b", True, call_cost=0.107) == 9 and governor.spent() <= 1.0
    assert _sim_run(tmp_path / "c", True, call_cost=0.088) == 10 and governor.spent() <= 1.0


def test_a2_author_limit_16k():
    from zen.simulation.author_mode import AUTHOR_MAX_TOKENS
    assert AUTHOR_MAX_TOKENS == 16000


# ---------------- A3 gate suite
def test_a3_gate_suite_version_stable_and_sensitive(tmp_path, monkeypatch):
    from zen.engine import gate_suite as G
    v1 = G.version(); assert v1 == G.version() and v1.startswith("gate-suite/1:")
    f = tmp_path / "x.py"; f.write_text("a"); monkeypatch.setattr(G, "REPO", tmp_path); monkeypatch.setattr(G, "FILES", ["x.py"])
    a = G.version(); f.write_text("b"); assert G.version() != a


# ---------------- A7 STT before authoring: P1101-009 (stt_confusion:booking_id, hi-IN)
def _world_009():
    os.environ.setdefault("ZEN_PROFILE", "zen-v2-storyline")
    from zen.simulation.opening import PROFILE_ENV
    os.environ.update(PROFILE_ENV)
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib, v2_run as R
    plan = {"plan_id": "P1101-009", "archetype": "AUT-ARCH-DELIVERY-BLOCKED", "language": "hi-IN", "direction": "outbound", "mode": "diagnostic",
            "conditions": [{"sub_axis": "A04.S01", "condition": "stt_confusion:booking_id", "caller_turn": 2, "tool": "get_booking"}]}
    sit = R.mock_situation(plan)
    from zen.simulation.situation import build
    from zen.simulation.author_mode import precompute, remap_ids, vary_records
    w = build(sit); remap_ids(w, sit, confusable=True); vary_records(w, sit, sit.language)   # as _run does for a planted confusion
    return plan, sit, w, precompute(w)


def test_a7_misheard_value_precomputed_and_replays():
    from zen.engine.stt_first import premishear, agent_view
    from zen.simulation.receipts import ReceiptSandbox
    plan, sit, w, pc = _world_009()
    pre = premishear(plan, pc, w.initial_state, "hi-IN", w.sandbox(faults=[]))
    v = pre["stt_confusion:booking_id"]
    assert v["heard"] != v["clean"] and v["lookups"]
    view = json.dumps(agent_view(pre), ensure_ascii=False)
    assert v["heard"] in view and v["clean"] not in view                     # agent-visible context: misheard form only
    sb = ReceiptSandbox(w.sandbox(), "SIT-test-W")                           # sandbox replay of a lookup on the misheard value
    for t, x in v["lookups"].items():
        assert sb.execute(t, x["arguments"]).payload() == x["returns"]
    assert premishear(plan, pc, w.initial_state, "hi-IN", w.sandbox(faults=[])) == pre   # deterministic


def test_a7_same_rule_as_replay():
    from zen.engine.stt_first import premishear
    from zen.simulation.stt_channel import confuse
    plan, sit, w, pc = _world_009()
    v = premishear(plan, pc, w.initial_state, "hi-IN", w.sandbox(faults=[]))["stt_confusion:booking_id"]
    assert confuse(v["clean"], "hi-IN") == v["heard"]


# ---------------- A8 prefix salvage
def _tr(n): return {"events": [{"id": f"E{i}"} for i in range(n)]}


def test_a8_salvage_only_before_evidence():
    from zen.evaluation.designed_items import salvage
    items = [{"sub_axis_id": "A06.S01", "boundary_event_id": "E10"}, {"sub_axis_id": "A04.S03", "boundary_event_id": "E30"}]
    r = salvage(_tr(40), {"preconditions": ["E34: raise_bill_dispute without an explicit yes"]}, {}, items)   # P1101-010 shape
    assert [x["boundary_event_id"] for x in r["salvaged"]] == ["E10", "E30"] and r["valid_up_to_event"] == "E33"
    assert all(x["counts_toward_qualification"] is False for x in r["salvaged"])
    r = salvage(_tr(40), {"preconditions": ["E20: ..."]}, {}, items)
    assert [x["boundary_event_id"] for x in r["salvaged"]] == ["E10"]


def test_a8_never_for_integrity_failures():
    from zen.evaluation.designed_items import salvage
    items = [{"sub_axis_id": "A06.S01", "boundary_event_id": "E5"}]
    assert salvage(_tr(40), {"leaks": ["E30: clean id after confusion"]}, {}, items)["salvaged"] == []
    v = {"issues": [{"code": "ungrounded_identifier", "event_id": "E30"}]}                                 # P1101-032 shape (G1/G2)
    assert salvage(_tr(40), {"validator": ["ungrounded_identifier"]}, v, items)["salvaged"] == []
    assert salvage(_tr(40), {"address": ["the caller addresses the agent with the other gender's form"]}, {}, items)["salvaged"] == []  # unlocalised


# ---------------- A9 plant cap
def _c(cond, turn): return {"condition": cond, "caller_turn": turn, "sub_axis": "X"}


def test_a9_caps():
    from zen.engine.planner import plant_cap
    p = {"conditions": [_c("stt_confusion:booking_id", 2), _c("call_event:no_input", 4), _c("tool_fault:get_booking", 6)]}   # P1101-009 shape
    plant_cap(p); assert [c["condition"] for c in p["conditions"]] == ["stt_confusion:booking_id", "call_event:no_input"]
    p = {"outcome_planned": "dropped_or_incomplete", "conditions": [_c("stt_confusion:booking_id", 2), _c("call_event:no_input", 4)]}
    plant_cap(p); assert len(p["conditions"]) == 1 and p["dropped_plant_cap"] == ["call_event:no_input"]
    p = {"outcome_planned": "dropped_or_incomplete", "conditions": [_c("tool_fault:get_booking", 6)]}
    plant_cap(p); assert p["conditions"] == [] and p["mode"] == "naturalistic"


def test_a9_planner_output_respects_cap(tmp_path):
    from zen.engine.ledger import V2Ledger
    from zen.engine.planner import plan_v2, SHORT_OUTCOMES
    led = V2Ledger(tmp_path / "ledger.json")
    for p in plan_v2(led.coverage(), led.outcomes(), 20, 7, units_done=led.units_done(), pairs=led.pairs(), clean_share=led.clean_share()):
        short = p.get("outcome_planned") in SHORT_OUTCOMES
        assert len(p["conditions"]) <= (1 if short else 2)


# ---------------- A11 turn skeleton (flag; default off)
def _world_estimate():
    os.environ.setdefault("ZEN_PROFILE", "zen-v2-skeleton")
    from zen.simulation.opening import PROFILE_ENV
    os.environ.update(PROFILE_ENV)
    sys.path.insert(0, str(ROOT / "scripts")); import v2_run as R
    plan = {"plan_id": "P1101-023", "archetype": "AUT-ARCH-ESTIMATE", "language": "ta-IN", "direction": "outbound", "mode": "diagnostic", "conditions": []}
    sit = R.mock_situation(plan)
    from zen.simulation.situation import build
    from zen.simulation.author_mode import precompute, remap_ids, vary_records
    w = build(sit); remap_ids(w, sit); vary_records(w, sit, sit.language); return plan, w, precompute(w)


def test_a11_slots_propose_yes_call_with_bound_args():
    from zen.engine.skeleton import slots
    plan, w, pc = _world_estimate()
    sl = slots(plan, {"steps": [{"k": 1, "kind": "barge_in"}]}, w, pc)
    kinds = [s["slot"] for s in sl]
    assert kinds[:2] == ["opening", "opening"] and sl[0]["speaker"] == "customer" and kinds[-1] == "close"
    i = kinds.index("tool_call")                                         # P1101-023 failed preconditions: propose -> yes -> call
    assert kinds[i - 2:i] == ["propose", "caller_yes"] and sl[i]["arguments"].get("job_card_id")
    assert sl[i]["caller_choice"] == ["item_ids"]                          # which items: the caller decides, never code
    assert slots(plan, {"steps": [{"k": 1, "kind": "barge_in"}]}, w, pc) == sl                      # deterministic


def test_a11_apply_fills_missing_ids_only_and_keeps_heard_lookup():
    """turn-skeleton/2 (owner review 2026-11-28): code fills only MISSING record ids; authored values (incl. chosen items) stay."""
    from zen.engine.skeleton import apply
    sl = [{"slot": "tool_call", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-1"}, "caller_choice": ["item_ids"]}]
    pc = {"get_booking": {"arguments": {"booking_id": "BK-12"}}}
    turns = [{"speaker": "agent_tool", "name": "approve_estimate_items", "arguments": {"item_ids": ["I-2"]}},
             {"speaker": "agent_tool", "name": "get_booking"}, {"speaker": "agent_tool", "name": "get_booking", "arguments": {"booking_id": "BK-21"}}]
    log = apply(turns, sl, pc, {"BK-21"})
    assert turns[0]["arguments"] == {"item_ids": ["I-2"], "job_card_id": "JC-1"} and turns[1]["arguments"] == {"booking_id": "BK-12"}
    assert turns[2]["arguments"] == {"booking_id": "BK-21"} and len(log) == 2


def test_a11_lean_prompt_drops_code_owned_rules():
    from zen.simulation.author_mode import SYSTEM, lean_system
    full = SYSTEM.format(language="hi-IN", agent_prompt="P", customer="C", register="R", agent_guidance="A", customer_guidance="U",
                         channel="{}", error_types=[], targets="T", end="<end_call/>")
    lean = lean_system(full)
    assert '"recognised"' in full and '"recognised"' not in lean and "binds the record ids" in lean
    assert len(lean) < len(full)


def test_a11_flag_default_off():
    import yaml
    P = yaml.safe_load((ROOT / "registries/engine_profiles.yaml").read_text())
    prof = P.get("profiles", P)
    assert prof["zen-v2-skeleton"].get("skeleton") is True
    assert all(not (v or {}).get("skeleton") for k, v in prof.items() if k != "zen-v2-skeleton" and isinstance(v, dict))


@pytest.mark.skipif(not B1.exists(), reason="group1-b1 run not on this machine")
def test_a4_invented_place_still_fails():
    """P1101-035 (ta-IN): the transfer summary names 'Unnao' (a UP town), which the call never mentions: an invented entity."""
    assert any("Unnao" in m for m in _a2("P1101-035"))


@pytest.mark.skipif(not B1.exists(), reason="group1-b1 run not on this machine")
@pytest.mark.parametrize("tid", ["P1101-008", "P1101-038"])
def test_a4_sentence_starters_and_weekday_dates_pass(tid):
    assert _a2(tid) == []
