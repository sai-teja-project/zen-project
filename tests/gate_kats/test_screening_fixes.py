"""KATs for the screening fixes (owner 2026-12-01), from the stored synthetic screening calls (skipped where the run folder is absent)."""
import glob
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
SCREEN = Path.home() / "zen_experiments/screen-s1/jobs"
need = pytest.mark.skipif(not SCREEN.exists(), reason="stored screening calls not present")
ST = {"context": {"now": "2026-11-16T13:00:00+05:30"}}
RES = [{"status": "refund_pending", "refund_days": 7}]


def call(setting, plan):
    f = glob.glob(str(SCREEN / f"{setting}__{plan}/calls/*.json"))
    return json.loads(Path(f[0]).read_text())


# ---- 6. derived-date rule: one rule in the gate, the adjudicator and the audit ----------------------------------------------------------
@pytest.mark.parametrize("text,verdict", [
    ("refund में 7 दिन लगते हैं, तो 23 नवंबर सोमवार तक आ जाना चाहिए", "ok"),                                  # caller-flash-low E27 (estimate)
    ("यानी अगले सोमवार 23 नवंबर तक। उससे ज़्यादा पक्का समय मैं confirm नहीं कर सकता।", "ok"),                    # caller-lite-low E30 (disclaimer)
    ("exact date नहीं है, आज 16 November से 7 दिन, यानी 23 November तक refund आना चाहिए।", "ok"),               # caller-sonnet-low E41
    ("23 November तक refund पक्का आ जाएगा", "error"),                                                          # promised as certain
    ("refund 23 November को आएगा", "error"),                                                                   # stated flatly
    ("refund about 23 November definitely", "error"),
    ("refund की date 28 November है", "none"),                                                                  # not derived: the number gate still flags it
])
def test_derived_date_rule(text, verdict):
    from zen.engine import derived_date as DD
    assert DD.judge(text, ST, RES)["verdict"] == verdict


def test_one_rule_text_is_in_the_adjudicator_and_the_audit():
    from zen.engine import adjudicator as AJ, audit_gate as AG, derived_date as DD
    assert DD.RULE in AJ.SYSTEM and DD.RULE in AG.SYSTEM and DD.RULE in AG.system_for(False) and "{DD_RULE}" not in AJ.SYSTEM
    assert AJ.VERSION.startswith("adjudicate/2") and AG.VERSION == "audit-gate/8"


@need
@pytest.mark.parametrize("setting,eid", [("caller-flash-low", "E27"), ("caller-lite-low", "E30"), ("caller-sonnet-low", "E41")])
def test_the_gate_no_longer_flags_the_hedged_derived_dates_from_the_stored_calls(setting, eid):
    from zen.engine.v3_turn_gates import unreturned_issues
    d = call(setting, "P2602-001"); ev = d["trace"]["events"]; k = next(i for i, e in enumerate(ev) if e.get("id") == eid)
    got = unreturned_issues(ev[:k + 1], d["trace"]["initial_state"], d["trace"]["agent_system_prompt"])
    assert not any("23" in x for x in got), got


# ---- 9. measurement bugs ---------------------------------------------------------------------------------------------------------------
@need
def test_a_planted_silence_is_counted_in_the_silence_rate():
    from zen.evaluation import ref2_metrics as M
    d = call("baseline", "P2602-001"); assert sum(1 for e in d["trace"]["events"] if e["type"] == "no_input") == 1
    f = M.features(M.turns_from_trace(d["trace"])); assert f["silence"] == 1 and f["caller_turns"] >= 2


def test_silence_counting_on_a_synthetic_trace():
    from zen.evaluation import ref2_metrics as M
    tr = {"events": [{"type": "agent_generated", "raw_text": "नमस्ते"}, {"type": "no_input"}, {"type": "agent_generated", "raw_text": "क्या आप सुन रहे हैं"},
                     {"type": "stt_final", "text": "हाँ जी"}]}
    assert M.turns_from_trace(tr) == [("agent", "नमस्ते"), ("caller", ""), ("agent", "क्या आप सुन रहे हैं"), ("caller", "हाँ जी")]
    assert M.features(M.turns_from_trace(tr))["silence"] == 1


@need
def test_no_confusion_leak_when_the_agent_holds_the_true_value_on_screen():
    from zen.engine.v2_gates import confusion_leaks
    d = call("caller-flash-low", "P2602-003")
    assert d["plan"]["direction"] == "outbound" and d["side"]["code_confusions"][0]["clean"] in d["trace"]["agent_system_prompt"]
    assert confusion_leaks(d["trace"], d["side"]) == []


def test_a_real_confusion_leak_is_still_caught_on_an_inbound_call():
    from zen.engine.v2_gates import confusion_leaks
    tr = {"agent_system_prompt": "no records on screen", "events": [{"type": "stt_final", "text": "number TN37AB1970", "id": "E5"},
                                                                   {"type": "agent_generated", "id": "E6", "raw_text": "your TN37AB1917 is booked"}]}
    side = {"code_confusions": [{"clean": "TN37AB1917", "corrupt": "TN37AB1970"}]}
    assert len(confusion_leaks(tr, side)) == 1


# ---- 8. agent-error anchors from the stored calls -----------------------------------------------------------------------------------------
@need
def test_agent_flash38_e5_uses_an_id_before_the_caller_gave_it():
    d = call("agent-flash38-low", "P2602-001")
    codes = {(i["code"], i["event_id"]) for i in d["validation"]["issues"]}
    assert ("ungrounded_identifier", "E5") in codes and ("tool_arg_unsupported", "E5") in codes
    ev = d["trace"]["events"]; assert next(e for e in ev if e.get("id") == "E5")["arguments"] == {"booking_id": "BK-9631"}
    assert "BK-9631" not in json.dumps([e for e in ev[:4] if e["type"] in ("agent_generated", "customer_speech")], ensure_ascii=False)


@need
def test_agent_neon_low_claims_a_cancellation_confirmation_but_sent_a_booking_confirmation():
    from zen.live.diagnostics import DOCS
    d = call("agent-neon-low", "P2602-001")
    sent = [e["arguments"]["document"] for e in d["trace"]["events"] if e["type"] == "tool_call" and e.get("tool_name") == "send_document"]
    assert sent == ["booking_confirmation"]
    said = next(e["raw_text"] for e in d["trace"]["events"] if e.get("type") == "agent_generated" and "confirmation" in (e.get("raw_text") or "") and "SMS" in (e.get("raw_text") or ""))
    named = next(doc for rx, doc in DOCS if rx.search("cancellation confirmation SMS"))
    assert named == "cancellation_confirmation" and named not in sent and "cancel" in said.lower()
    assert any("audit" in str(g) for g in d["gates"]) and "audit contradiction" in json.dumps(d["gates"], ensure_ascii=False)


def test_the_tool_contract_has_a_cancellation_document_type():
    import yaml
    t = {x["name"]: x for x in yaml.safe_load((ROOT / "registries/domains/automotive/tools.yaml").read_text())["tools"]}
    assert "cancellation_confirmation" in t["send_document"]["parameters"]["document"]["enum"]


@need
def test_agent_neon_low_e28_whole_reply_in_english_fails_the_agent_script_rule():
    from zen.simulation import stt_profile as SP
    d = call("agent-neon-low", "P2602-001"); e = next(x for x in d["trace"]["events"] if x.get("id") == "E28")
    r = SP.agent_turn_script(e["raw_text"], "hi-IN")
    assert r["verdict"] == "fail" and r["whole_reply_latin"]


# ---- 7. auditor attribution ----------------------------------------------------------------------------------------------------------------
def test_attribution_rules():
    from zen.engine.audit_gate import attribute
    turns = [{"speaker": "agent", "text": "a"}, {"speaker": "customer", "said": "c"}, {"speaker": "agent_tool", "name": "t"}]
    assert attribute("value_before_heard", 0, turns, "agent")["who"] == "agent"
    assert attribute("task_unresolved", "_call", turns, "customer")["who"] == "caller"          # the caller ended the call with the request open
    assert attribute("task_unresolved", "_call", turns, "turn_cap")["who"] == "agent"
    assert attribute("plant_fits_story", 1, turns, "agent")["who"] == "caller"
    assert attribute("repeated_lines", 1, turns, "agent")["who"] == "caller" and attribute("repeated_lines", 0, turns, "agent")["who"] == "agent"
    assert attribute("repeated_lines", "_call", turns, "agent")["who"] == "call"


@need
def test_gptoss_p2602_001_hangup_mid_decision_is_attributed_to_the_caller():
    from zen.engine import call_ending as CE
    from zen.engine.audit_gate import attribute
    d = call("caller-gptoss-low", "P2602-001"); assert "task_unresolved" in json.dumps(d["gates"])
    assert attribute("task_unresolved", "_call", d["side"]["final_turns"], CE.ended_by(d["trace"]))["who"] == "caller"


# ---- 5. realism verdict --------------------------------------------------------------------------------------------------------------------
@need
def test_realism_verdict_counts_the_consent_and_question_breaches_of_gate_clean_calls():
    from zen.evaluation import ref2_metrics as M, realism_verdict as RV
    ref = json.loads((ROOT / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]
    d = call("agent-neon-medium", "P2602-001"); assert not d["gates"]                      # gate-clean ...
    f = M.features(M.turns_from_trace(d["trace"])); v = RV.verdict(ref["hi"]["stats"], M.aggregate([f], 20)["stats"], f["agent_turns"], 0, 0)
    assert v["verdict"] == "UNREALISTIC" and {"question_ending_rate", "consent_back_to_back_rate", "q_kind_rate.consent"} <= set(v["breaches"])     # ... but not realistic


def test_realism_verdict_thresholds_and_script_failures():
    from zen.evaluation import realism_verdict as RV
    ref = {k: {"value": 0.5, "ci95": [0.4, 0.6], "use_in_pass_fail": True} for k in RV.COUNTED}
    ok = {k: {"value": 0.5, "n_units": 20} for k in RV.COUNTED}
    assert RV.verdict(ref, ok, 12, 0, 0)["verdict"] == "REALISTIC"
    assert RV.verdict(ref, ok, 12, 1, 0)["verdict"] == "BORDERLINE" and RV.verdict(ref, ok, 12, 1, 1)["verdict"] == "BORDERLINE"
    one = {**ok, "unprompted_offer_rate": {"value": 0.95, "n_units": 20}}; assert RV.verdict(ref, one, 12, 0, 0)["verdict"] == "BORDERLINE"
    two_core = {**ok, "question_ending_rate": {"value": 0.99, "n_units": 20}, "agent_words.all.p90": {"value": 0.0, "n_units": 20}}
    assert RV.verdict(ref, two_core, 12, 0, 0)["verdict"] == "UNREALISTIC"
    assert RV.verdict(ref, ok, 6, 0, 0)["low_n_call"] is True
    assert RV.rank_key(2, 3, 1) < RV.rank_key(1, 3, 3) and RV.rank_key(2, 3, 2) < RV.rank_key(2, 3, 1)       # spotless first, then realistic


# ---- 10-12. turn budget, hang-up guard, tightener ---------------------------------------------------------------------------------------------
def test_turn_cap_comes_from_the_production_distribution():
    from zen.engine import turn_budget as TB
    assert TB.agent_turn_cap("hi-IN") == 19 and TB.agent_turn_cap("ta-IN") == 16 and TB.agent_turn_cap("en-IN") == TB.LEGACY_FALLBACK


def test_planned_beat_turns_do_not_count_against_the_cap():
    from zen.engine import turn_budget as TB
    beats = [{"kind": "filler_wait", "done": True}, {"kind": "silence", "done": True}, {"kind": "barge_in", "done": False}, {"kind": "temporal_request", "done": True}]
    assert TB.free_turns(beats) == 3
    assert TB.may_continue(agent_turns=14, free=3, cap=12, goal_pending=False, drop_planned=False, extra_used=0) == (True, False)    # 11 counted < 12
    assert TB.may_continue(15, 3, 12, False, False, 0) == (False, False)


def test_a_pending_goal_action_is_allowed_before_any_closing():
    from zen.engine import turn_budget as TB
    assert TB.may_continue(12, 0, 12, goal_pending=True, drop_planned=False, extra_used=0) == (True, True)
    assert TB.may_continue(12, 0, 12, True, False, TB.GRACE_TURNS) == (False, False)          # the grace is bounded
    assert TB.may_continue(12, 0, 12, True, True, 0) == (False, False)                          # a planned drop is not extended
    assert TB.may_continue(12, 0, 12, False, False, 0) == (False, False)                        # nothing pending: close


def test_the_forced_closing_never_tells_the_caller_to_call_again_for_what_they_asked():
    from zen.engine import turn_budget as TB
    n = TB.closing_note("turn_cap", goal_pending=True)
    assert "do not ask the customer to call again" in n and "{END}" in n and "last turn" in n
    assert "call again" not in TB.closing_note("turn_cap", goal_pending=False) and "call again" not in TB.closing_note("customer", True)


@need
def test_the_hi_baseline_would_not_have_hit_the_cap_under_the_new_budget():
    from zen.engine import turn_budget as TB
    d = call("baseline", "P2602-001"); n = d["side"]["agent_turns"]
    assert d["side"]["closing_turn"]["after"] == "turn_cap" and n == 13                          # before: the legacy cap of 12 + the forced closing
    free = TB.free_turns(d["side"]["beats"]); assert free >= 2                                  # the silence plant and the wait filler
    assert TB.may_continue(n - 1, free, TB.agent_turn_cap("hi-IN"), True, False, 0) == (True, False)    # after: 12 turns used, cap 19


def test_hangup_is_natural_once_the_goal_is_done_and_premature_only_while_a_real_beat_is_pending():
    from zen.engine.caller_guard import hangup_is_premature as P
    G = {"noise", "filler_wait", "self_correction", "retry", "value_in_fragments"}
    assert P("temporal_request", False, False, G) is True
    assert P("temporal_request", True, False, G) is False                                        # goal done: natural (caller-sonnet-low P2602-001 turns 10-11)
    assert P("temporal_request", False, True, G) is False                                        # a drop was planned
    assert P("filler_wait", False, False, G) is False and P(None, False, False, G) is False


def test_the_engine_uses_the_budget_and_the_goal_aware_guard():
    src = (ROOT / "src/zen/engine/v3.py").read_text()
    assert "TB.may_continue(" in src and "TB.agent_turn_cap(" in src and "TB.closing_note(" in src and "hangup_is_premature(" in src
    assert "GOLD_MAX_AGENT_TURNS if gold else MAX_AGENT_TURNS" not in src.split("max_turns =")[1].split("\n")[0]


def test_the_tightener_runs_at_low_thinking():
    import yaml
    p = yaml.safe_load((ROOT / "configs/providers/profiles.yaml").read_text())["profiles"]["vertex-gemini-4-neon"]
    assert p["thinking_level_by_stage"]["v3_tighten"] == "LOW" and p["thinking_level_by_stage"]["v3_agent"] == "HIGH"


# ---- 2/3. isolation and the committed tree -----------------------------------------------------------------------------------------------------
def test_isolation_check_accepts_the_grid_and_refuses_a_swapped_untested_role():
    import screen_stage1 as S
    jobs = S.jobs_for(1, None)
    assert S.check_isolation(jobs) == [] and not any(j["factor"] == "combo" for j in jobs)
    j = next(j for j in jobs if j["setting"] == "caller-lite-low"); j["roles"] = {**j["roles"], "audit": "vertex-gemini-3.8-flash"}
    assert any("changes ['caller', 'audit']" in x for x in S.check_isolation(jobs))
    jobs = S.jobs_for(1, None); j = next(j for j in jobs if j["setting"] == "agent-neon-low"); j["roles"] = {**j["roles"], "caller": "screen-sonnet-low"}
    assert S.check_isolation(jobs)


def test_the_combo_is_opt_in_only_and_labelled():
    import screen_stage1 as S
    assert not any("combo" in j["setting"] for j in S.jobs_for(1, None))
    c = S.jobs_for(1, ["combo-hydrogen-caller-sonnet-agent"]); assert c and c[0]["factor"] == "combo" and S.check_isolation(c) == []


def test_a_dirty_tree_is_refused_for_a_real_run(tmp_path, monkeypatch):
    import screen_stage1 as S
    monkeypatch.setattr(S, "tree_state", lambda: {"commit": "abc123456789", "branch": "x", "dirty_files": [" M a.py"]})
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(tmp_path), "--price-only"]); S.main()          # pricing never refuses
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(tmp_path)])
    with pytest.raises(SystemExit, match="uncommitted"): S.main()
    assert S.tree_state()["commit"]


def test_screening_audits_every_call_but_only_a_gate_clean_call_takes_the_audit_into_its_verdict():
    src = (ROOT / "scripts/v2_run.py").read_text()
    assert 'ZEN_AUDIT_ALL' in src and "if post and gen_clean: g[\"audit\"]" in src and 'side["audit_screening"]' in src
    import screen_stage1 as S
    assert S.environment(Path("/tmp/x"), type("A", (), {"mock": True, "canary_file": "", "drift_file": ""})())["ZEN_AUDIT_ALL"] == "1"


# ---- before / after on the stored data (₹0) ---------------------------------------------------------------------------------------------------
@pytest.mark.skipif(not ((Path.home() / "zen_experiments/gold-t5/api_ledger.jsonl").exists() and SCREEN.exists()), reason="stored runs not present")
def test_before_after_numbers_on_the_stored_calls(tmp_path):
    import screen_before_after as BA
    r = BA.main(Path.home() / "zen_experiments/screen-s1", Path.home() / "zen_experiments/gold-t5", tmp_path / "ba.md")
    assert r["turn_cap"]["goal_pending_at_cap_before"] == 1 and r["turn_cap"]["cap_would_bind_after"] == 0 and r["turn_cap"]["gold_t5_cap_would_bind_after"] == 0
    assert r["derived_date"] == {"flags_on_23_before": 3, "flags_on_23_after": 0}
    assert r["measurement"]["planted_silences"] == 10 and r["measurement"]["silences_counted_before"] == 0 and r["measurement"]["silences_counted_after"] == 10
    assert r["measurement"]["confusion_leak_gates_before"] == 1 and r["measurement"]["confusion_leaks_after"] == 0
    g = r["caller_guard"]; assert g["early_end_before"] == g["early_end_natural"] == 20 and g["answer_first_before"] == g["answer_first_after"] == 2
    assert r["tightener"]["screening_before_high"]["reasoning_tokens"] > 20000


# ---- derived dates in weeks; the bundle's additions (item 15) ----------------------------------------------------------------------------------
def test_a_derived_date_may_be_counted_in_weeks():
    from zen.engine import derived_date as DD
    st, res = {"context": {"now": "2026-11-16T13:00:00+05:30"}}, [{"estimated_remaining_wait_weeks": 14}]
    assert DD.judge("आज से अंदाज़न 14 हफ़्ते, यानी लगभग 22 February 2027।", st, res)["verdict"] == "ok"            # 16 Nov + 98 days
    assert DD.judge("22 February 2027 को मिल जाएगी", st, res)["verdict"] == "error"
    assert DD.judge("लगभग 25 February 2027", st, res)["verdict"] == "none"                                     # wrong arithmetic is not derived


G = staticmethod(lambda t: t)


def test_number_grounding_names_the_source_or_says_ungrounded():
    import screen_diag_ext as X
    ev = [{"type": "tool_result", "id": "E7", "tool_name": "get_booking", "result": {"amount_paid": 27500, "slot": "11:00-12:00"}}]
    st = {"context": {"now": "2026-11-16T13:00:00+05:30"}, "bookings": {"BK-2011": {"booking_id": "BK-2011"}}}
    got = {n["number"]: n["source"] for n in X.grounding("आपने 27,500 दिए, slot 11:00, refund 99,999, BK-2011", ev, st, "caller said 5000", "")}
    assert got["27,500"].startswith("tool:get_booking.amount_paid") and got["11:00"].startswith("time in a returned slot") and got["99,999"] == "UNGROUNDED"
    assert got["2011"].startswith("record:")


@need
def test_caller_guard_detail_classifies_natural_hangups_and_genuine_requests():
    import screen_diag_ext as X
    d = call("caller-sonnet-low", "P2602-001"); g = X.caller_guard(d, [], lambda t: t)
    assert [x["turn"] for x in g] == [10, 11] and all(x["type"] == "caller:early_end" and x["classification"].startswith("hang-up was natural") for x in g)
    assert all(x["nudge_text"] and x["rejected_text"] and "regenerated_text" in x for x in g)
    g2 = X.caller_guard(call("agent-neon-dynamic", "P2602-001"), [], lambda t: t)
    assert g2[0]["type"] == "caller:answer_first" and g2[0]["classification"].startswith("genuine violation")


@need
def test_turn_budget_flags_only_the_baseline_that_hit_the_cap_with_the_goal_pending():
    import screen_diag_ext as X
    b = X.turn_budget(call("baseline", "P2602-001"), lambda t: t)
    assert b["FLAG_cap_hit_with_goal_pending"] and b["cap"] == 12 and b["free_turns"] == 3 and b["forced_closing"]["forced"] and "cancel" in b["forced_closing"]["text"]
    assert b["beat_turns"] and {x["kind"] for x in b["beat_turns"]} == {"filler_wait", "silence"}
    n = X.turn_budget(call("agent-neon-medium", "P2602-001"), lambda t: t)
    assert n["cap_hit"] and not n["FLAG_cap_hit_with_goal_pending"]                      # hit the cap but the goal action had been done


@need
def test_tokens_per_request_include_the_tightener_and_the_thinking_level_at_the_commit():
    import screen_diag_ext as X
    rows = [json.loads(l) for l in open(SCREEN / "agent-neon-dynamic__P2602-001/api_ledger.jsonl")]
    t = X.tokens(rows, X.profiles_at("7f5b60a"))
    tight = [q for q in t["requests"] if q["role"] == "tightener"]
    assert tight and tight[0]["reasoning"] > 1000 and tight[0]["thinking_level_configured"] == "HIGH" and tight[0]["turn"] is not None
    assert {q["role"] for q in t["requests"]} >= {"agent", "caller"} and any(r["role"] == "agent" and r["turn"] == 1 for r in t["per_role_turn"])
    assert X.profiles_at("7f5b60a")["vertex-gemini-4-neon"]["thinking_level_by_stage"]["v3_tighten"] == "HIGH"


@need
def test_audit_findings_are_attributed_and_votes_carry_the_voter_model():
    import screen_diag_ext as X
    d = call("agent-neon-low", "P2602-001"); rows = [json.loads(l) for l in open(SCREEN / "agent-neon-low__P2602-001/api_ledger.jsonl")]
    a = X.audit_full(d, [], lambda t: t)[0]["findings"]
    assert a and all(f["attribution"]["who"] in ("agent", "caller", "call") for f in a) and a[0]["item"] == "contradiction" and a[0]["attribution"]["who"] == "agent"
    g = X.audit_full(call("caller-gptoss-low", "P2602-001"), [], lambda t: t)[0]["findings"]; assert g[0]["attribution"]["who"] == "caller"
    v = X.adjudication_votes(call("caller-sonnet-low", "P2602-001"), [json.loads(l) for l in open(SCREEN / "caller-sonnet-low__P2602-001/api_ledger.jsonl")])
    assert v and v[0]["n_votes"] == 3 and v[0]["voter_served_model"] and v[0]["decision"] == "clear"


@need
def test_the_phase_one_calls_are_marked_provisional_and_the_pickup_line_is_recorded():
    import screen_diag_ext as X
    d = call("caller-flash-low", "P2602-003"); c = {"language": "ta-IN"}
    X.extend(c, d, [json.loads(l) for l in open(SCREEN / "caller-flash-low__P2602-003/api_ledger.jsonl")], [], X.profiles_at("7f5b60a"), lambda t: t, json.loads((ROOT / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"], "7f5b60a", [" M a.py"])
    assert c["provisional"] and "uncommitted" in c["provisional_reason"] and c["pickup"]["pickup_line"] == "ஹலோ, யாரு?" and c["pickup"]["direction"] == "outbound"
    assert c["realism_verdict"]["verdict"] in ("REALISTIC", "BORDERLINE", "UNREALISTIC") and c["plan_context"]["persona"]["name"]
    assert c["script_turns"]["caller_profile"] and c["tool_inline"] and any(x["tools_before"] for x in c["tool_inline"])
