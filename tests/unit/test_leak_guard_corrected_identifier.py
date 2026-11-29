"""leak-guard/2: a short identifier the agent legitimately assembled from a later correction is not hidden content; an
identifier the agent never heard still raises; long prose is never exempted (offline)."""
import asyncio

import pytest

from zen.checkpoints.extract import LeakageError, _assembled_from_visible, extract


def _trace(correction: str | None):
    from tests.unit.test_author_mode import SIT, Scripted, _call
    from zen.schemas.trace import Trace
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import build, load
    sit = load(SIT); call = _call()
    call["turns"][4] = {"speaker": "customer", "said": correction or "हाँ, सही", "mode": "reply"}
    rec, _ = asyncio.run(run_author(sit, Scripted(call), ["A04.S01"]))
    return Trace.model_validate(rec.trace), build(sit)


def test_corrected_identifier_is_not_a_leak():
    t, w = _trace("नहीं, 2210")                       # recognised UP32EF2810, corrected by the caller to 2210
    extract(t, w, make_twins=False)                    # previously raised LeakageError on 'UP32EF2210'


def test_corrected_identifier_spoken_digit_by_digit():
    t, w = _trace("नहीं, दो दो एक ज़ीरो")
    extract(t, w, make_twins=False)


def test_unheard_identifier_still_raises():
    t, w = _trace(None)                                # no correction: the agent never heard 2210, yet uses UP32EF2210
    with pytest.raises(LeakageError):
        extract(t, w, make_twins=False)


def test_prose_never_exempted():
    t, _ = _trace("नहीं, 2210")
    assert not _assembled_from_visible("मेरी गाड़ी हाईवे पर बंद हो गई है 2210", t, len(t.events) - 1)
