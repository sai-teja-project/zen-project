"""live-view/2 diagnostics + amendment 6 (style-tightener/2, question-kinds/1). Tests on the GOLD-T1b calls read the stored run
(~/zen_experiments/gold-t1b) at test time; no conversation text is copied into the repo. Skipped where the run is absent."""
import json, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
RUN = Path.home() / "zen_experiments/gold-t1b"
need = pytest.mark.skipif(not (RUN / "calls").exists(), reason="GOLD-T1b run not on this machine")
CITED = {"P2001-004": {0: {"identity"}}, "P2001-009": {0: {"identity"}, 1: {"identity"}, 3: {"consent"}, 4: {"consent"}, 6: {"consent"}},
         "P2001-011": {1: {"safety"}}}


def _orig(pid, k):
    d = json.load(open(RUN / f"calls/{pid}.json"))
    return next(a["text"] for a in d["side"]["turn_attempts"] if "tightener" in a and a["turn"] == k)


@pytest.fixture(scope="module")
def bundle():
    from zen.live.diagnostics import build
    sys.path.insert(0, str(ROOT / "tests")); from _fixture_cache import cached
    return cached("live_diag_bundle", lambda: build(RUN, write=False), (RUN / "calls",))


@need
def test_question_kinds_on_cited_gold_turns():
    from zen.engine.question_kinds import kinds
    for pid, ts in CITED.items():
        for k, want in ts.items():
            assert want <= set(kinds(_orig(pid, k))), (pid, k)


@need
def test_style_tightener_v2_never_rewrites_cited_turns():
    from zen.engine.v3_turn_gates import tighten_reason
    for pid, ts in CITED.items():
        for k in ts:
            t = _orig(pid, k)
            assert tighten_reason(t, ["x?"] * 5, False, False) is None                       # question share no longer a trigger
            assert tighten_reason(t + " " + "शब्द " * 80, [], False, False) is None             # protected even when too long


def test_style_tightener_v2_unit():
    from zen.engine.question_kinds import kinds, protected
    from zen.engine.v3_turn_gates import TIGHTENER_VERSION, tighten_reason
    assert TIGHTENER_VERSION == "style-tightener/2"
    assert tighten_reason("आपकी गाड़ी तैयार है, कब आएंगे?", ["a?", "b?", "c?"], False, False) is None
    long = "जी " * 80
    assert tighten_reason(long, [], False, False).startswith("length")
    assert kinds("Am I speaking with Mr Rao?") == ["identity"] and kinds("Are you in a safe place?") == ["safety"]
    assert kinds("Shall I send the estimate on WhatsApp?") == ["consent"] and "choice" in kinds("Tuesday or Wednesday?")
    assert not protected("The car is ready.") and not protected("कब आएंगे?")


@need
def test_workflow_step_parser_on_gold_calls(bundle):
    st = lambda pid: {s["kind"] for s in bundle["calls"][pid]["workflow"]["steps"]}
    for pid in ("P2001-007", "P2001-011"):                        # RSA: safety, identity, consent, read-back
        assert {"safety_check", "identity_confirmation", "consent_before_chargeable_action", "read_back_before_action"} <= st(pid)
    for pid in ("P2001-003", "P2001-010"):                        # identity required by audit-context/1
        assert "identity_confirmation" in st(pid)
    assert st("P2001-001") == set()
    s9 = {s["kind"]: s for s in bundle["calls"]["P2001-009"]["workflow"]["steps"]}
    assert any(a["by"] == "tightener" and a["original_has_step"] and not a["final_has_step"] for a in s9["consent_before_chargeable_action"]["altered_by_rewrite"])


@need
def test_invariants_on_gold_calls(bundle):
    inv = lambda pid: {i["id"]: i["ok"] for i in bundle["calls"][pid]["invariants"]}
    assert all(inv(p)["caller_view_eq_sandbox"] for p in bundle["calls"])
    assert inv("P2001-009")["no_rewrite_removed_protected_question"] is False
    assert inv("P2001-011")["no_rewrite_removed_protected_question"] is False
    assert inv("P2001-010")["no_rewrite_removed_protected_question"] is True
    assert inv("P2001-002")["audit_received_workflow_and_policies"] is False      # generation audit predates audit-context/1
    run = {i["id"]: i for i in bundle["invariants"]}
    assert run["no_rewrite_removed_protected_question"]["ok"] is False
    assert {"P2001-009", "P2001-011"} <= {x["call"] for x in run["no_rewrite_removed_protected_question"]["failing_calls"]}
    t9 = bundle["calls"]["P2001-009"]["tightener_impact"]
    assert any(f["finding"] == "promise_without_action" and f["touches_rewrite"] and f["original_would_avoid"].startswith("possibly") for f in t9["findings"])
    assert bundle["calls"]["P2001-009"]["provenance"]["mapping"]["mismatched"] == 0


@need
def test_bundle_marks_not_recorded_for_replay(bundle):
    assert bundle["not_recorded"] and any(x.startswith("9 audit") for x in bundle["not_recorded"])
    c = bundle["calls"]["P2001-004"]
    assert c["audits"]["raw_outputs"] == "not recorded" and c["context"]["caller"]["view"] == "not recorded"


def test_word_diff_and_sections():
    from zen.live.diagnostics import sections, word_diff
    assert word_diff("a b c", "a x c") == [["=", "a"], ["-", "b"], ["+", "x"], ["=", "c"]]
    s = sections("intro\n## Workflow\n1. do\n## Business policies\nno")
    assert [x["title"] for x in s] == ["preamble", "Workflow", "Business policies"]


def test_diagnose_live_mock_run(tmp_path):
    """a live mock run: panels come from recorded events (caller view, raw output, gate evaluations)."""
    import os, subprocess
    env = {**os.environ, "ZEN_SIM_RUN_ID": "fixed", "ZEN_PROFILE": "zen-v3", "ZEN_V3_GOLD": "1"}; env.pop("ZEN_LIVE_DIR", None)
    subprocess.run([sys.executable, str(ROOT / "scripts/v2_run.py"), str(tmp_path), "--mock", "--calls", "1", "--profile", "zen-v3",
                    "--no-world-register", "--live"], env=env, cwd=ROOT, check=True, capture_output=True, timeout=600)
    from zen.live.diagnostics import build
    b = build(tmp_path); P = list(b["calls"].values())[0]
    assert b["not_recorded"] == [] and isinstance(P["context"]["caller"]["view"], dict)
    assert isinstance(P["world"]["field_by_field"], list) and P["gate_evidence"]["per_turn_evaluations"] != "not recorded"
    assert any(v["stage"] == "model raw output" and v["source"] == "recorded (live)" for t in P["provenance"]["turns"] for v in t["versions"])
    ev = [json.loads(l) for l in (tmp_path / "live/events.jsonl").read_text().splitlines()]
    refs = [((e["payload"] or {}).get("request") or {}).get("ref") for e in ev if e["type"] == "request" and e["role"] == "agent"]
    pid = list(b["calls"])[0]
    assert refs and all(r.startswith(pid) for r in refs)     # call-id-refs/1: agent requests carry the call id


def test_watch_page_small_and_complete(tmp_path):
    """/watch: plain HTML, auto-refresh, newest first, under 200 KB even for a long current call."""
    from zen.live.replay import convert
    from zen.live.watch_page import MAX_BYTES, render
    run = tmp_path / "r"; (run / "live").mkdir(parents=True)
    ev = [{"seq": 1, "call_id": "C1", "type": "plan", "role": "planner", "payload": {"archetype": "A", "language": "hi-IN", "conditions": [{"condition": "tool_fault:x"}]}},
          {"seq": 2, "call_id": "C1", "type": "storyline", "role": "planner", "payload": {"beats": [{"k": 1, "kind": "tool_fault", "line": "b"}]}}]
    for i in range(3000):
        ev.append({"seq": 3 + i, "call_id": "C1", "turn": i, "type": "agent_said" if i % 2 else "caller_said", "role": "agent", "payload": {"text": "word " * 40}})
    ev.append({"seq": 9999, "call_id": "C0", "type": "verdict", "role": "gate", "payload": {"status": "rejected"}})
    ev.append({"seq": 9998, "call_id": "C0", "type": "gate_result", "role": "gate", "payload": {"stored_gates": {"audit": ["audit x"]}}})
    (run / "live/events.jsonl").write_text("".join(json.dumps(e) + "\n" for e in ev))
    h = render(run)
    assert len(h.encode()) < 200_000 and "http-equiv=refresh" in h and "<script" not in h
    assert "Current call C1" in h and "earlier lines hidden" in h and "Finished calls" in h and "audit" in h


@need
def test_watch_page_on_gold_t1b():
    from zen.live.watch_page import render
    h = render(RUN)
    assert len(h.encode()) < 200_000 and h.count("<tr>") - 1 == 12


def test_beat_verify_v2_event_plants_whole_call():
    """beat-verify/2: a planted tool fault that fired in the agent turn BEFORE the caller turn's window still verifies."""
    from types import SimpleNamespace as N
    from zen.engine.v3 import verify
    ev = [N(type="tool_call", tool_name="get_bill"), N(type="tool_error", tool_name="get_bill"), N(type="stt_final", tool_name=None)]
    assert verify({"kind": "tool_fault", "tool": "get_bill"}, "", ev, 2)          # k0 after the error: v1 missed this
    assert not verify({"kind": "tool_fault", "tool": "get_job_card"}, "", ev, 0)
    assert verify({"kind": "barge_in"}, "", [N(type="barge_in", tool_name=None)], 1)


@need
def test_plant_audit_on_gold_calls():
    from zen.live.diagnostics import Call, plant_audit
    res = {}
    for f in sorted((RUN / "calls").glob("*.json")):
        c = Call(json.load(open(f)), RUN, [], {}, [])
        for x in plant_audit(c): res[(c.pid, x["plant"])] = x
    for pid in ("P2001-000", "P2001-004", "P2001-008"):                     # fired, recorded as dropped by beat-verify/1
        x = next(v for (p, pl), v in res.items() if p == pid and pl.startswith("tool_fault:"))
        assert x["verdict"] == "verifier miss" and x["recheck"] is True and x["recorded_done"] is False
    assert res[("P2001-008", "caller_act:temporal_expression")]["verdict"].startswith("not planted")
    assert all(v["verdict"] in ("performed", "verifier miss") or v["verdict"].startswith("not planted") or v["verdict"].startswith("recorded done but the corruption was never applied")
               for v in res.values())      # amendment 26: a recorded-done stt_confusion without an applied corruption is its own verdict


@need
def test_commitments_v2_on_flagged_gold_turns():
    from zen.live.diagnostics import Call, _commit_kinds
    turn = lambda pid, k: (lambda c: c.turns[c.ft_index(k)].get("text") or "")(Call(json.load(open(RUN / f"calls/{pid}.json")), RUN, [], {}, []))
    for pid, k, kind in (("P2001-003", 3, "transfer"), ("P2001-003", 9, "transfer"), ("P2001-004", 3, "approval"), ("P2001-008", 6, "approval")):
        assert kind not in {d["kind"] for d in _commit_kinds(turn(pid, k))}, (pid, k)


def test_commitments_v2_unit():
    from zen.live.diagnostics import _commit_kinds
    k = lambda t: {(d["kind"], d["form"]) for d in _commit_kinds(t)}
    assert ("transfer", "commitment") in k("I'll transfer you to our service advisor now.")
    assert not any(x[0] == "transfer" for x in k("தேதியை மாத்திட்டோம்."))                  # "we changed the date"
    assert not any(x[0] == "approval" for x in k("Loan approval pending है।"))
    assert ("approval", "offer") in k("Shall I approve these two items?")
    assert ("approval", "commitment") in k("मैंने items approve कर दिए हैं।") or ("approval", "commitment") in k("I have approved the items.")
