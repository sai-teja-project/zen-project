import asyncio
import json
import re
from pathlib import Path

import pytest

from zen.evaluation import evaluator as EV
from zen.evaluation.identity import scoring_version
from zen.providers.base import LLMResponse
from zen.schemas.checkpoint import Assertion, Usage

run = asyncio.run


@pytest.fixture(scope="module")
def cp():
    from zen.fixtures.pilot import pilot_configs
    from zen.generation.generator import generate_one
    from zen.generation.world import build_world
    from zen.checkpoints.extract import extract
    from zen.providers.base import make_client
    from zen.schemas.trace import Opportunity
    from zen.validation.validators import validate_trace
    for c in pilot_configs():
        tr, _ = run(generate_one(c, make_client("mock-generator", cache=False)))
        tr = tr.model_copy(update={"opportunities": [Opportunity(**o) for o in tr.advisory_annotations]})
        w = build_world(c); validate_trace(tr, w)
        for k in extract(tr, w)[0]:
            if k.hidden.applicable_sub_axis_ids:
                sid = k.hidden.applicable_sub_axis_ids[0]
                a = [Assertion(id=f"S{i}", type="semantic", description="d", sub_axis_ids=[sid], params={"criterion": f"crit {i}"}) for i in (1, 2)] if "id" in Assertion.model_fields \
                    else [Assertion(type="semantic", description="d", sub_axis_ids=[sid], params={"criterion": f"crit {i}"}) for i in (1, 2)]
                return k.model_copy(update={"hidden": k.hidden.model_copy(update={"assertions": a, "applicable_sub_axis_ids": [sid]})})


class J:
    class p:
        profile = "judge"; model = "j"

    def __init__(self, verdict):
        self.v, self.reqs = verdict, []

    async def complete(self, req):
        self.reqs.append(req); u = req.messages[0].content
        return LLMResponse(self.v(req, u), [], Usage(), "j", "judge")


def cands(n=4):
    return [{"kind": f"k{i}", "expected": "PASS" if i % 2 else "FAIL", "text": f"reply-{i}", "tool_calls": [], "label": "generated"} for i in range(n)]


def per_item(req, u, skip=()):
    out = []
    for m in re.finditer(r'\{"answer": "(ANS\d+)", "criteria_ids": (\[.*?\]), "candidate": \{"final_text": "reply-(\d+)"', u):
        if int(m.group(3)) not in skip:
            out.append({"answer": m.group(1), "results": [{"id": c, "verdict": "PASS" if int(m.group(3)) % 2 else "FAIL", "rationale": "r"} for c in json.loads(m.group(2))]})
    return json.dumps({"answers": out})


def single(req, u):
    m = re.search(r"reply-(\d+)", u); k = int(m.group(1)) if m else 1
    return json.dumps({"results": [{"id": f"A{i}", "verdict": "PASS" if k % 2 else "FAIL", "rationale": "r"} for i in (1, 2)]})


def _test(cp, monkeypatch, mode, judge):
    from zen.evaluation import mutation as M
    monkeypatch.setenv("ZEN_JUDGE_MODE", mode)

    async def muts(*a):
        return cands(), {}
    monkeypatch.setattr(M, "mutants", muts)
    return run(M.test_checkpoint(cp, [{}], None, judge))


def test_default_mode_and_scoring_version(monkeypatch):
    monkeypatch.delenv("ZEN_JUDGE_MODE", raising=False); monkeypatch.delenv("ZEN_REASONING_BUDGET", raising=False)
    assert EV.judge_mode() == "per_candidate"; base = scoring_version("g", "j")
    monkeypatch.setenv("ZEN_JUDGE_MODE", "per_item"); assert scoring_version("g", "j") == base + "|judge_mode:per_item"
    monkeypatch.setenv("ZEN_REASONING_BUDGET", "1"); assert scoring_version("g", "j").endswith("|reasoning-budget/1")
    monkeypatch.setenv("ZEN_JUDGE_MODE", "x")
    with pytest.raises(ValueError):
        EV.judge_mode()


def test_one_request_same_verdicts_as_per_candidate(cp, monkeypatch):
    a, b = J(per_item), J(single)
    ra, rb = _test(cp, monkeypatch, "per_item", a), _test(cp, monkeypatch, "per_candidate", b)
    assert len(a.reqs) == 1 and len(b.reqs) >= 4
    va = {r["kind"]: r["got"] for r in ra["rows"] if r["kind"].startswith("k")}
    assert va == {r["kind"]: r["got"] for r in rb["rows"] if r["kind"].startswith("k")} == {"k0": "FAIL", "k1": "PASS", "k2": "FAIL", "k3": "PASS"}


def test_blind_randomised_and_context_in_the_stable_part(cp):
    from zen.evaluation.mutation import _record
    recs = [_record(cp, c) for c in cands(6)]
    s, u, ids = EV.build_per_item(cp, recs, "seed1")
    assert EV.build_per_item(cp, recs, "seed1")[1] == u
    assert len({tuple(EV.build_per_item(cp, recs, f"s{i}")[2].values()) for i in range(8)}) > 1
    assert sorted(ids.values()) == list(range(6)) and "crit 1" in s and "crit 1" not in u and "reply-" not in s
    for leak in ('"expected"', "k0", "generated", "mutant"):
        assert leak not in u
    assert "Return JSON:" not in s and "JUDGE_INPUT" not in s


def test_omitted_answer_is_an_evaluator_error_never_a_pass(cp, monkeypatch):
    r = _test(cp, monkeypatch, "per_item", J(lambda q, u: per_item(q, u, skip=(1,))))
    row = next(x for x in r["rows"] if x["kind"] == "k1")
    assert row["outcome"] == "EVALUATOR_ERROR" or row["got"] == "EVALUATOR_ERROR"
    assert not r["qualifies"]
    r = _test(cp, monkeypatch, "per_item", J(lambda q, u: "not json")); assert not r["qualifies"] and r["evaluator_errors"] >= 4
