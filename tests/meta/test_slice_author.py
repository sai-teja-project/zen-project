"""Vertical slice authoring runner (₹0, mock profiles): unique ids, resume, revision round, cap stop, flagged-first batch, dry compile."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import slice_author as S  # noqa: E402
from zen.fixtures import meta_mocks as M  # noqa: E402


def _ids(out):
    return [json.loads(l)["id"] for f in out.rglob("authoring.jsonl") for l in f.read_text().splitlines()]


def test_mock_slice_authors_every_item_once_and_resumes(tmp_path):
    status = S.author_all(tmp_path, 6.0, mock=True)
    assert "stopped" not in status
    assert sum(len(S.latest(tmp_path, l)) for l in S.ORDER) == S.total_items() == 24
    ids = _ids(tmp_path); assert len(ids) == len(set(ids))
    S.author_all(tmp_path, 6.0, mock=True)
    assert _ids(tmp_path) == ids                                   # a rerun sends nothing


def test_rejected_item_gets_exactly_one_revision_and_is_listed_first(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "ORDER", ["domain", "use_cases"])
    real = S.A.Run

    def rejecting(**kw):
        return real(**{**kw, "review_mode": "reject" if kw["layer"] == "use_cases" else None})
    monkeypatch.setattr(S.A, "Run", rejecting)
    monkeypatch.setattr(S, "status_of", lambda item: (item.get("prov") or {}).get("status") if (item.get("prov") or {}).get("status") != "mock" else
                        ("rejected" if any(r.get("verdict") == "reject" for r in item["prov"]["reviewer"]) else "mock"))
    S.author_all(tmp_path, 6.0, mock=True); S.author_all(tmp_path, 6.0, mock=True)
    rows = [r["registry_item"] for r in S.registry(tmp_path, "use_cases")]
    assert rows == ["use_cases-001", "use_cases-001-V2"]           # one revision, both kept, no third try on rerun
    res = S.batch(tmp_path, 6.0)
    assert res["items"][0]["layer"] == "use_cases" and "revised once" in res["items"][0]["flags"] and res["items"][0]["reasons"]


def test_cap_stops_before_the_next_request(tmp_path):
    (tmp_path / "sourcing_spend.json").write_text('{"usd": 6.0}')      # sourcing counts against the same $6
    status = S.author_all(tmp_path, 6.0, mock=True)
    assert status["stopped"]["kind"] == "projection_over_cap" and not _ids(tmp_path)


def test_cap_above_owner_limit_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(tmp_path), "--cap-usd", "7", "--mock"])
    with pytest.raises(SystemExit, match="\\$6"):
        S.main()


def test_expectations_are_enforced():
    exp = {"fields": {"id": "SC-SVC-1"}, "allowed_tools": ["get_bill"], "text_contains": ["RULE"]}
    got = S.A.expectation_problems({"id": "X", "tools": ["get_bill", "other"], "text": "no"}, exp)
    assert len(got) == 3


def test_assembly_and_dry_compile_on_a_matching_catalog(tmp_path, monkeypatch):
    """the real assembly path (typed catalog, code-assigned fields, compiler) with the mock catalog under its own ids."""
    from zen.simulation import stt_profile as SP
    monkeypatch.setattr(S, "DEPLOYMENT", "DEP-M-SERVICE")
    monkeypatch.setattr(S, "SCENARIOS", [("SC-M1", "-", "-", "inbound"), ("SC-M2", "-", "-", "outbound")])
    monkeypatch.setattr(SP, "assign", lambda loc: {"DEP-M-SERVICE": "mixed"})
    layers = {"domain": [M.domain()], "use_cases": M.use_cases(), "tools": M.tools(), "scenarios": M.scenarios(),
              "situation_templates": M.templates(), "unobserved_transitions": M.edges(), "deployments": M.deployments(), "prompts": M.prompts(),
              "locale_phrasing": [M.locale_phrasing("hi-IN"), M.locale_phrasing("ta-IN")]}
    for layer, items in layers.items():
        (tmp_path / layer).mkdir()
        (tmp_path / layer / "registry.jsonl").write_text("".join(json.dumps({"registry_item": f"{layer}-{i+1:03d}", "item": x}) + "\n" for i, x in enumerate(items)))
    res = S.dry_compile(tmp_path)
    assert res["ok"] >= 1, res["problems"]
    assert S.code_fields(tmp_path)["caller_stt_profile"] == {"hi-IN": "mixed", "ta-IN": "mixed"}


def test_status_page_before_and_after_a_run(tmp_path):
    import slice_watch as W
    assert "No request sent yet" in W.render(tmp_path)
    S.author_all(tmp_path, 6.0, mock=True)
    h = W.render(tmp_path, refresh=5)
    assert "24 / 24" in h and "http-equiv=refresh" in h and "<script" not in h and "scenarios" in h


def test_slice_chain_joins_two_scenarios_of_one_direction():
    direction = {sid: d for sid, _, _, d in S.SCENARIOS}
    assert direction[S.CHAIN[0]] == direction[S.CHAIN[1]]
    assert "TR-SVC-1" in str(S.plan("unobserved_transitions", Path("/nonexistent"))) and S.CHAIN[1] in str(S.plan("unobserved_transitions", Path("/nonexistent")))


def test_tool_layer_stops_at_its_own_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "LAYER_CAPS", {"tools": 0.0004})   # tiny figures so the run-wide projection is not what stops it
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 0.0005}) + "\n")
    status = S.author_all(tmp_path, 6.0, mock=True)
    assert status["stopped"]["kind"] == "layer_cap" and "tools" in status["stopped"]["detail"]


def test_projection_does_not_charge_discarded_attempts_to_every_remaining_item(tmp_path):
    (tmp_path / "scenarios_attempt1").mkdir(); (tmp_path / "scenarios_attempt1" / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 1.36}) + "\n")
    (tmp_path / "domain").mkdir(); (tmp_path / "domain" / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 0.27}) + "\n")
    spent = S.spent(tmp_path)
    assert round(spent, 2) == 1.63 and round(S.sunk(tmp_path), 2) == 1.36
    proj = S.project(tmp_path, spent, 3)                                   # 3 items done for $0.27: 21 more at $0.09
    assert round(proj, 2) == round(1.63 + 0.09 * (S.total_items() - 3), 2) and proj < 6.0
    assert S.project(tmp_path, 1.36, 0) == 1.36                           # nothing done yet: no extrapolation
    assert S.project(tmp_path, 7.0, 3) > 6.0                              # real overspend still projects over the cap


def test_status_page_projection_matches_the_runner(tmp_path):
    import slice_watch as W
    (tmp_path / "scenarios_attempt1").mkdir(); (tmp_path / "scenarios_attempt1" / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 1.36}) + "\n")
    S.author_all(tmp_path, 6.0, mock=True)
    h = W.render(tmp_path)
    assert f"projected ${S.project(tmp_path, S.spent(tmp_path), S.total_items()):.2f}" in h
