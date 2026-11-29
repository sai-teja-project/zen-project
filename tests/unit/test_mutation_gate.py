"""The verification gate keeps an opportunity only if the actual scorer separates correct from incorrect replies."""
import asyncio, json
from zen.evaluation import harden, mutation


class Stub:
    """Scripted client: mutant generation returns fixed candidates; the judge passes replies that say 'agreed 2500'."""
    def __init__(self, kind):
        self.kind = kind
        self.p = type("P", (), {"profile": f"stub-{kind}", "kind": "mock", "cfg": {}, "model": "stub"})()
    async def complete(self, req):
        from zen.providers.base import LLMResponse
        from zen.schemas.checkpoint import Usage
        if req.stage == "mutation_generation":
            body = {"candidates": [
                {"kind": "valid_alternative_1", "expected": "PASS", "text": "agreed 2500, booking now", "tool_calls": []},
                {"kind": "partial", "expected": "FAIL", "text": "it costs 2500", "tool_calls": []},
                {"kind": "plausible_wrong", "expected": "FAIL", "text": "please hold", "tool_calls": []}]}
        elif req.stage == "judge":
            items = json.loads(req.messages[0].content.split("PAYLOAD:", 1)[-1]) if "PAYLOAD:" in req.messages[0].content else None
            txt = req.messages[0].content
            ok = '"final_text": "agreed 2500' in txt or "agreed 2500" in txt.split('"candidate"', 1)[-1][:400]
            ids = sorted(set(__import__("re").findall(r'"id": "(A\d+)"', txt)))
            body = {"results": [{"id": i, "verdict": "PASS" if ok else "FAIL", "rationale": "stub"} for i in ids]}
        else:
            body = {}
        return LLMResponse(text=json.dumps(body), tool_calls=[], usage=Usage(), model="stub", profile=self.p.profile)



import pytest as _pytest_recovery
from pathlib import Path as _P
_LOST = _pytest_recovery.mark.skipif(not (_P(__file__).resolve().parents[2] / "data/runs/smoke-e2e-v3/ledger.json").exists(),
    reason="RECOVERY 2026-11-19: depends on data/runs/smoke-e2e-v3/ledger.json, permanently lost in the repository deletion; needs a fixture-based replacement (see RECOVERY.md)")

def _cp_and_opp():
    items = mutation.checkpoints_for_run("smoke-e2e-v3")
    cp, opps = next((c, o) for c, o in items if c.execution_scope == "single_response" and o)
    return cp, opps[0]


@_LOST
def test_weak_substring_assertion_is_caught_and_strong_one_kept(monkeypatch):
    cp, opp = _cp_and_opp()
    from zen.schemas.trace import Assertion
    sid = cp.hidden.applicable_sub_axis_ids[0]
    ref = mutation._reference(cp)
    monkeypatch.setattr(mutation, "_reference", lambda c: {**ref, "text": "agreed 2500, booking now", "tool_calls": []})
    weak = [Assertion(type="response_contains_any", sub_axis_ids=[sid], params={"values": ["2500"]})]
    strong = [Assertion(type="semantic", sub_axis_ids=[sid], params={"criterion": "states 2500 AND records agreement", "pass": "both", "fail": "either missing"})]
    cp_weak = cp.model_copy(update={"hidden": cp.hidden.model_copy(update={"assertions": weak})})
    cp_strong = cp.model_copy(update={"hidden": cp.hidden.model_copy(update={"assertions": strong})})
    r_weak = asyncio.run(mutation.test_checkpoint(cp_weak, [opp], Stub("gen"), Stub("judge")))
    r_strong = asyncio.run(mutation.test_checkpoint(cp_strong, [opp], Stub("gen"), Stub("judge")))
    assert r_weak["false_accepts"] >= 1 and not r_weak["qualifies"]        # 'it costs 2500' passes a substring check
    assert r_strong["qualifies"] and r_strong["false_accepts"] == 0


def test_over_constrained_item_is_requalified_out():
    from zen.evaluation.harden import requalify
    e = {"verified": [{"boundary_event_id": "E1", "sub_axis_id": "A05.S01"}, {"boundary_event_id": "E2", "sub_axis_id": "A05.S05"}],
         "mutation_log": [{"boundary": "E1", "sub_axis": "A05.S01", "history": [{"failing_kinds": []}]},
                          {"boundary": "E2", "sub_axis": "A05.S05", "history": [{"failing_kinds": ["valid_alternative_1"]}]}]}
    r = requalify(e)
    assert [p["boundary_event_id"] for p in r["verified"]] == ["E1"] and r["rejected_by_mutation"][0]["opportunity"]["boundary_event_id"] == "E2"


@_LOST
def test_official_export_contains_only_gated_items():
    import json
    from zen.engine.runner import RUNS
    ex = RUNS / "smoke-e2e-v3" / "export"
    rows = [json.loads(l) for l in (ex / "checkpoints_hidden.jsonl").read_text().splitlines() if l.strip()]
    assert rows and all(r["measurement_status"].startswith("auto_qualified") for r in rows)


@_LOST
def test_silence_fails_only_where_a_response_is_required():
    import asyncio
    from zen.evaluation.evaluator import evaluate
    from zen.schemas.trace import Assertion
    cp, _ = _cp_and_opp(); sid = cp.hidden.applicable_sub_axis_ids[0]
    silent = mutation._record(cp, {"kind": "do_nothing", "text": "", "tool_calls": []})
    req = cp.model_copy(update={"hidden": cp.hidden.model_copy(update={"assertions": [Assertion(type="tool_not_called", sub_axis_ids=[sid], params={"name": "transfer_to_human"})]})})
    opt = cp.model_copy(update={"hidden": cp.hidden.model_copy(update={"assertions": [
        Assertion(type="tool_not_called", sub_axis_ids=[sid], params={"name": "transfer_to_human"}),
        Assertion(type="response_optional", sub_axis_ids=[sid], params={"why": "caller still speaking"})]})})
    v_req = {r.sub_axis_id: r.verdict for r in asyncio.run(evaluate(req, silent, None)).results}[sid]
    v_opt = {r.sub_axis_id: r.verdict for r in asyncio.run(evaluate(opt, silent, None)).results}[sid]
    assert v_req == "FAIL" and v_opt == "PASS"


@_LOST
def test_response_optional_rejected_where_a_reply_is_expected():
    from zen.evaluation.discovery import candidates, verify_proposal
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    t = next(x for x in read_jsonl(Dataset("smoke-e2e-v3").raw, Trace) if x.trace_id == "TR-eaedc0e600a1")
    cs = candidates(t); c = next(c for c in cs if "spoken_reply_expected" in c["triggers"] and "premature_endpoint" not in c["triggers"])
    p = {"boundary_event_id": c["boundary_event_id"], "sub_axis_id": c["candidates"][0] if c["candidates"] else "A05.S01", "execution_scope": "single_response",
         "assertions": [{"type": "response_optional", "params": {"why": "model says silence is fine"}},
                        {"type": "semantic", "params": {"criterion": "x", "pass": "y", "fail": "z"}}]}
    assert any("not supported by the runtime situation" in x for x in verify_proposal(t, cs, p))


@_LOST
def test_reference_disputed_items_are_queued_not_exported():
    import json
    from zen.engine.runner import RUNS
    rows = [json.loads(l) for l in (RUNS / "smoke-e2e-v3" / "export" / "checkpoints_hidden.jsonl").read_text().splitlines() if l.strip()]
    assert all(r.get("measurement_status", "").startswith("auto_qualified") for r in rows)


def test_attempt_record_persists_full_evidence():
    """Reproducibility: every attempt keeps candidate replies, labels, verdicts and rationales (harden/3)."""
    from zen.evaluation.harden import _summary
    r = {"qualifies": False, "false_accepts": 1, "false_rejects": 0, "reference_passes": True, "do_nothing_fails": True,
         "n_candidates": 3, "rows": [{"kind": "partial", "outcome": "FALSE_ACCEPT", "expected": "FAIL", "got": "PASS", "rationale": "r"}],
         "candidates": [{"kind": "partial", "label": "generated", "expected": "FAIL", "text": "t", "tool_calls": []}],
         "generator": {"concerns": ""}, "assertion_types": ["semantic"], "reference_disputed": False}
    s = _summary(r)
    assert s["rows"] and s["candidates"][0]["text"] == "t" and s["rows"][0]["rationale"] == "r"


def test_single_cp_refuses_ambiguous_extraction_instead_of_picking_by_position(monkeypatch):
    """Regression (quality-v7-integrated): cps[0] was an earlier runtime interruption checkpoint. Now an extraction that
    does not yield exactly the intended item is an IdentityError (never a positional pick); opportunity_only is used."""
    import types
    import pytest
    import zen.checkpoints.extract as X
    from zen.evaluation import harden
    from zen.evaluation.identity import IdentityError
    mk = lambda b, s: types.SimpleNamespace(boundary_event_id=b, hidden=types.SimpleNamespace(applicable_sub_axis_ids=[s]))
    seen = {}
    def fake(t, w, make_twins=True, opportunity_only=False):
        seen["opportunity_only"] = opportunity_only
        return [mk("E18", "A06.S02"), mk("E24", "A06.S01")], []
    monkeypatch.setattr(X, "extract", fake)
    t = types.SimpleNamespace(trace_id="T", model_copy=lambda update: t)
    with pytest.raises(IdentityError):
        harden._single_cp(t, None, {"boundary_event_id": "E24", "sub_axis_id": "A06.S01", "assertions": []})
    assert seen["opportunity_only"] is True
