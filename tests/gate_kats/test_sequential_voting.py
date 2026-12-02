"""owner 2026-12-02: sequential majority voting keeps the exact 2-of-3 verdict semantics (incl. UNPARSEABLE) and skips a third vote only when it cannot matter."""
import asyncio, itertools, json
import pytest
from zen.engine import adjudicator as AJ

R, F, U = "REAL_ERROR", "FALSE_POSITIVE", "UNPARSEABLE"


class FakeClient:
    def __init__(self, verdicts): self.v = verdicts; self.calls = []
    async def complete(self, req):
        ref = req.metadata["ref"]; i = int(ref.rsplit("-v", 1)[1]); self.calls.append(i)
        class Rsp: pass
        r = Rsp(); r.text = "not json" if self.v[i] == U else json.dumps({"verdict": self.v[i], "reason": "x"}); return r


def run(vs, seq): c = FakeClient(vs); out = asyncio.run(AJ.adjudicate(c, "evidence", "t", sequential=seq)); return out, c.calls


@pytest.mark.parametrize("vs", list(itertools.product((R, F, U), repeat=3)))
def test_every_vote_pattern_gives_the_same_majority_and_decision(vs):
    full, _ = run(vs, False); seq, calls = run(vs, True)
    assert seq["majority"] == full["majority"] and seq["decision"] == full["decision"]
    skippable = vs[0] == vs[1] and vs[0] in (R, F)
    assert (2 in calls) is (not skippable) and seq.get("skipped_votes", 0) == (1 if skippable else 0)


def test_default_is_unchanged_three_parallel_votes():
    out, calls = run((R, R, R), False); assert sorted(calls) == [0, 1, 2] and "skipped_votes" not in out and len(out["votes"]) == 3


def test_unparseable_among_first_two_always_runs_the_third():
    for vs in ((U, U, R), (R, U, R), (U, F, F)):
        _, calls = run(vs, True); assert 2 in calls
