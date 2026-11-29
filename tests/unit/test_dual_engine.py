"""engines/1: one platform, two engines (W primary, C supported). Identity on every trace, item and manifest item; the
candidate-facing input carries no engine identity; old traces are read without editing them."""
import asyncio, json
from dataclasses import asdict

from zen.simulation import engines as ENG


def _w_rec():
    from tests.unit.test_author_mode import SIT, Scripted, _call
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load
    rec, _ = asyncio.run(run_author(load(SIT), Scripted(_call()), ["A04.S01"]))
    return json.loads(json.dumps(asdict(rec), default=str))


def test_engine_w_identity_on_trace():
    r = _w_rec()
    eg = r["trace"]["provenance"]["effective_generation"]["generator_engine"]
    assert eg["engine"] == "W" and eg["role"] == "primary" and eg["engine_version"] == "author-mode/1"
    assert ENG.of_trace(r["trace"]) == eg


def test_engine_c_identity_and_legacy_inference():
    assert ENG.identity("C")["role"] == "supported" and ENG.identity("C")["engine_name"] == "independent-simulation"
    old = {"provenance": {"generator": "simulation/2:C:litellm-sonnet", "notes": []}}
    got = ENG.of_trace(old)
    assert got["engine"] == "C" and got["inferred"] is True
    oldw = {"provenance": {"generator": "simulation/2:W:litellm-sonnet", "notes": ["author-mode/1: one author wrote both sides"]}}
    assert ENG.of_trace(oldw)["engine_version"] == "author-mode/1"


def test_candidate_input_has_no_engine_identity():
    from zen.checkpoints.extract import extract
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build, load
    from tests.unit.test_author_mode import SIT
    r = _w_rec(); t = Trace.model_validate(r["trace"]); w = build(load(SIT))
    cps = extract(t, w)[0]
    assert cps
    for cp in cps:
        blob = cp.candidate_input.model_dump_json()
        for s in ("author-mode", "generator_engine", "engines/1", '"W"'):
            assert s not in blob


def test_shared_pipeline_is_engine_agnostic():
    # both engines go through the same discovery entry point, gate, harden and manifest code (no per-engine copies)
    import inspect
    from zen import orchestrator as O
    from zen.evaluation import harden
    src = inspect.getsource(O._discover) + inspect.getsource(harden.harden_entry)
    assert "author" not in src.lower().replace("authoritative", "")
