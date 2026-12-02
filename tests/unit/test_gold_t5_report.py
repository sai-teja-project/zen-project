"""GOLD-T5 report routing (owner decisions 2026-11-30): criterion 1b hand-off rule and criterion 1c red routing. Stored-call copies
only; seeded variants in memory; mock adjudicator; no model calls."""
import asyncio, copy, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))
import gold_t5_report as R  # noqa: E402
from zen.engine.v3_mock import MockV3  # noqa: E402

C = lambda n: json.loads((ROOT / "tests/gate_kats/amendment16" / n).read_text())


def test_handoff_counts_when_the_caller_asked():
    for n in ("gold-t4_P2001-003.json", "gold-t4_P2001-009.json"):          # "Manager kudunga" / "Advisor kitta connect pannunga"
        h = R.handoff(C(n)); assert h and h["caller_asked"]
        assert asyncio.run(R.decide_handoff(None, C(n), h, ""))["counts"]


def test_unprompted_handoff_goes_to_the_adjudicator_and_never_counts_without_it():
    d = copy.deepcopy(C("gold-t4_P2001-003.json"))
    for e in d["trace"]["events"]:
        if e.get("type") == "stt_final": e["text"] = "சரி"             # the caller never asks for a human
    h = R.handoff(d); assert h and not h["caller_asked"]
    assert asyncio.run(R.decide_handoff(None, d, h, ""))["counts"] is False          # no adjudicator (budget) -> does not count
    r = asyncio.run(R.decide_handoff(MockV3("adjudicator"), d, h, "P1: transfer on request"))
    assert r["by"].startswith("adjudicator") and "votes" in r


def test_red_routing():
    d = C("gold-t4_P2001-003.json"); d["_run"] = "gold-t4"
    prod = {"invariant": "no_production_text_in_external_requests", "detail": [{"turn": 1}]}
    assert asyncio.run(R.decide(MockV3("adjudicator"), d, prod, "", {}))["decision"] == "pending"          # never sent to a model
    own = {"gold-t4|P2001-003|no_production_text_in_external_requests": {"classification": "false_positive"}}
    assert asyncio.run(R.decide(None, d, prod, "", own))["by"] == "owner"
    wf = {"invariant": "workflow_steps_present", "detail": ["read_back_before_action"]}
    assert asyncio.run(R.decide(None, d, wf, "", {}))["decision"] == "pending"                           # over budget -> pending
    assert asyncio.run(R.decide(MockV3("adjudicator"), d, wf, "", {}))["by"].startswith("adjudicator")


def test_green_sample_is_ten_percent_and_seeded(tmp_path):
    """guardrail 6: a seeded 10% (>= 1) of the green commitment / read-back checks; the same draw every time; mock adjudicator."""
    import shutil
    from zen.live import diagnostics as D
    run = tmp_path / "run"; (run / "calls").mkdir(parents=True); (run / "live").mkdir()
    for n in ("gold-t4_P2001-003.json", "gold-t4_P2001-009.json"):
        shutil.copy(ROOT / "tests/gate_kats/amendment16" / n, run / "calls" / n)
    D.build(run, write=True)
    g = R.green_checks(run); assert g
    a = asyncio.run(R.sample_greens(run, lambda: MockV3("adjudicator"), 7.0)); b = asyncio.run(R.sample_greens(run, lambda: MockV3("adjudicator"), 7.0))
    assert a["sampled"] == max(1, round(0.1 * len(g))) and [x["call"] for x in a["items"]] == [x["call"] for x in b["items"]]
    assert a["adjudicated"] == a["sampled"] and a["missed"] == 0
