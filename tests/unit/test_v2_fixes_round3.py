"""Known answers for the three owner fixes (2026-11-26): realism 20/26 + repair targeting, temporal intent lines, one gives_* per lookup."""
from statistics import median

from zen.engine import planted_lines as PL
from zen.simulation.realism_gate import MEDIAN_MAX, P90_MAX, _p90, to_shorten


def test_realism_limits_call_spec_s2():
    # call-spec amendment 2.11: per-call gate p90 <= 30; median <= 20 is a batch metric
    assert (MEDIAN_MAX, P90_MAX) == (20, 30)


def test_to_shorten_fixes_whole_call():
    w = [40, 38, 36, 34, 22, 21, 21, 20, 10]          # p90 over 30: the longest turns go first
    ks = to_shorten(w)
    v = [12 if i in ks else x for i, x in enumerate(w)]
    assert _p90(v) <= P90_MAX and ks == sorted(ks, key=lambda i: -w[i])
    k2 = ks[:-1]; v2 = [12 if i in k2 else x for i, x in enumerate(w)]
    assert not (_p90(v2) <= P90_MAX)                 # minimal


def test_to_shorten_none_when_fits():
    assert to_shorten([10, 15, 22, 26]) == []          # median 18.5 / p90 under 30: fits the per-call gate
    assert to_shorten([31, 5]) == [0]


def test_batch_measures_median_and_questions():
    from zen.simulation.realism_gate import batch_measures
    ag = lambda t: {"type": "agent_generated", "raw_text": t}
    m = batch_measures([[ag("a b c?"), ag(" ".join(["w"] * 30))], [ag("x? y?")]])
    assert m["median_words"] == 3 and m["median_ok"] and m["turns_with_more_than_one_question"] == 1


def _temporal(tool, lang):
    plan = {"conditions": [{"condition": "caller_act:temporal_expression", "caller_turn": 3, "tool": tool}]}
    return PL.lines(plan, lang, {}, {})[3]


def test_temporal_matches_tool_and_intent():
    cb = _temporal("schedule_callback", "hi-IN"); sl = _temporal("get_service_slots", "hi-IN")
    assert cb["critical"] == ["कल शाम 5 बजे", "call"] and sl["critical"] == ["कल शाम 5 बजे", "slot"]
    assert all(c in sl["said"] for c in sl["critical"]) and all(c in cb["said"] for c in cb["critical"])
    ta = _temporal("get_service_slots", "ta-IN"); assert "slot" in ta["critical"] and all(c in ta["said"] for c in ta["critical"])
    turns = [{"speaker": "customer", "said": "x"}, {"speaker": "customer", "said": "y"},
             {"speaker": "customer", "said": "मुझे गाड़ी कल शाम 5 बजे तक चाहिए"}]
    assert PL.issues(turns, {3: sl})                   # time without the intent word is rejected (P505-010 shape)
    turns[2]["said"] = "भैया, कल शाम 5 बजे का slot है?"
    assert not PL.issues(turns, {3: sl})


def test_planner_never_both_gives_on_one_lookup():
    from zen.engine.planner import GIVES, plan_v2
    cov = {"items": {}}
    for seed in (505, 506, 507):
        for p in plan_v2(cov, {}, 40, seed):
            tools = [c["tool"] for c in p["conditions"] if c["condition"] in GIVES]
            assert len(tools) == len(set(tools)), (p["plan_id"], p["conditions"])
