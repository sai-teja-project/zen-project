import asyncio

import pytest

from zen.checkpoints.extract import extract
from zen.fixtures.pilot import pilot_configs
from zen.generation.generator import generate_one
from zen.generation.world import build_world
from zen.providers.base import make_client
from zen.schemas.trace import Opportunity
from zen.validation.validators import validate_trace

run = asyncio.run


@pytest.fixture(scope="session")
def pilot():
    import sys; sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1]))
    from _fixture_cache import cached
    return cached("pilot", _build_pilot)


def _build_pilot():
    client = make_client("mock-generator", cache=False)
    out = []
    for c in pilot_configs():
        tr, att = run(generate_one(c, client))
        assert tr is not None, att
        assert not tr.opportunities          # author output never creates authoritative opportunities
        # Test fixture only: the mock generator's hand-specified opportunities stand in for VERIFIED discovery, so the
        # downstream checkpoint/scoring layers can be tested. Production attaches opportunities only via discovery.
        tr = tr.model_copy(update={"opportunities": [Opportunity(**o) for o in tr.advisory_annotations],
                                   "metadata_log": tr.metadata_log + [{"action": "test_fixture_opportunities_attached"}]})
        w = build_world(c)
        rep = validate_trace(tr, w)
        cps, log = extract(tr, w)
        out.append({"cfg": c, "trace": tr, "world": w, "report": rep, "cps": cps, "log": log})
    return out


