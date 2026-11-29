"""GOLD-T1b re-score (c) KATs, amendment 5 (unedited copies of stored calls; LISTS.yaml untouched).
audit-context/1: the audit receives the scenario workflow + business policies verbatim; identity_before_disclosure only when they
require identity confirmation. blind-report-only/1: losing the blind check no longer rejects. promise/5: a callback OFFER is not a
promise."""
import asyncio, json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_c"
L = lambda n: json.loads((K / f"P2001-{n}.json").read_text())


class FakeAuditor:
    def __init__(self, failures): self.failures = failures; self.req = None
    async def complete(self, req):
        self.req = req
        class R: pass
        r = R(); r.text = json.dumps({"failures": self.failures}); return r


def _audit(d, failures):
    from zen.engine.audit_gate import audit, mark_tool_outcomes, policy_context, screen_view
    cl = FakeAuditor(failures); p = d["trace"]["agent_system_prompt"]
    out = asyncio.run(audit(mark_tool_outcomes(d["side"]["final_turns"], d["trace"]["events"]), d["plan"], d["plan"]["language"], cl,
                            screen=screen_view(p), policies=policy_context(p)))
    return out, cl.req


def test_007_policies_reach_the_audit():
    d = L("007"); _, req = _audit(d, [])
    msg = req.messages[0].content
    assert "SCENARIO WORKFLOW AND BUSINESS POLICIES" in msg and "48 hours" in msg
    assert "is not unreturned_outcome" in req.system


def test_identity_item_only_when_required():
    from zen.engine.audit_gate import requires_identity, policy_context
    for n in ("005", "007"):
        d = L(n); assert not requires_identity(policy_context(d["trace"]["agent_system_prompt"]))
        out, req = _audit(d, [{"item": "identity_before_disclosure", "turn": 3, "reason": "x"}])
        assert out == {} and "identity_before_disclosure" not in req.system
    d = L("003"); assert requires_identity(policy_context(d["trace"]["agent_system_prompt"]))   # outbound: P-REC requires it
    out, req = _audit(d, [{"item": "identity_before_disclosure", "turn": 3, "reason": "x"}])
    assert out and "identity_before_disclosure" in req.system


def test_blind_is_report_only(tmp_path):
    (tmp_path / "calls").mkdir(); (tmp_path / "blind").mkdir()
    d = L("003"); json.dump({**d, "gates": {}}, open(tmp_path / "calls/P2001-003.json", "w"), ensure_ascii=False)
    (tmp_path / "RESCORE_FINAL.json").write_text(json.dumps({"P2001-003": {"status": "spotless"}}))
    (tmp_path / "blind/rows.json").write_text(json.dumps([{"new": "P2001-003", "old": "P1201-004", "winner": "old", "stable": True}]))
    subprocess.run([sys.executable, str(ROOT / "scripts/gold_t1_post.py"), str(tmp_path)], check=True, capture_output=True)
    s = json.loads((tmp_path / "SPOTLESS.json").read_text())
    assert s["spotless_ids"] == ["P2001-003"] and s["blind"]["old"] == 1


def test_008_callback_offer_is_not_a_promise():
    from zen.engine.v2_gates import promise_issues
    assert L("008")["gates"].get("promise")
    assert promise_issues(L("008")["trace"]) == []
    ev = lambda a: {"events": [{"id": "E1", "type": "agent_generated", "raw_text": a}]}
    for t in ("मैं आपको कल callback करूँगी।", "I will call you back tomorrow.", "நாளைக்கு call பண்றேன் சார்."):
        assert promise_issues(ev(t)), t
    for t in ("Callback schedule करूँ या sales team से बात कराऊँ?", "Shall I schedule a callback?", "callback schedule பண்ணலாமா சார்?"):
        assert promise_issues(ev(t)) == [], t
