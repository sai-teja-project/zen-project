"""v2-tiers/1: headline = validated only; provisional separate with KAT pass rate; out never scored."""
from zen.evaluation import scoring
from zen.evaluation.tiers import kat, tier_of, tiers


def test_tier_lists_match_owner_decision():
    t = tiers()
    assert set(t["validated"]) == {"A07.S03", "A05.S05", "A06.S01", "A01.S01", "A02.S03", "A05.S03", "A05.S04"}   # v2-tiers/4 (owner condition 1)
    assert set(t["provisional"]) == {"A06.S02", "A05.S02", "A04.S03", "A04.S01", "A04.S02", "A02.S01"}                                  # call-spec Group 1 (amendment 1.7)
    assert set(t["out"]) == {"A03.S04", "A03.S02"}
    assert not set(t["validated"]) & set(t["provisional"])
    assert tier_of("A08.S01") == "out"                            # unlisted -> out
    for sid in t["provisional"]:
        if sid in ("A04.S02", "A02.S01"): continue                                        # new in Group 1: no KAT yet (tier note)
        assert kat(sid)["kat_pass"] is not None


def _rows(sid, item, ok):
    return [{"item": item, "sub_axis": sid, "trial": k, "task": ok, "conversation": ok} for k in range(3)]


def test_headline_uses_validated_only():
    rows = _rows("A05.S05", "i1", True) + _rows("A04.S01", "i2", False) + _rows("A03.S04", "i3", False)
    s = scoring.score_tiers(rows)
    assert s["headline"]["task"]["macro_pass_rate"] == 1.0 and set(s["headline"]["task"]["per_sub_axis"]) == {"A05.S05"}
    p = s["provisional"]["conversation"]["per_sub_axis"]["A04.S01"]
    assert p["pass_rate"] == 0.0 and p["kat_pass"] == kat("A04.S01")["kat_pass"]
    assert "macro_pass_rate" not in s["provisional"]["task"]          # no pooled provisional number
    assert s["out_rows_dropped"] == 3


def test_report_headline_excludes_provisional_and_out():
    from zen.reporting import report as R
    st = {"A05.S05": {"accuracy": 1.0, "effective_n_traces": 3}, "A04.S01": {"accuracy": 0.0, "effective_n_traces": 3},
          "A03.S04": {"accuracy": 0.0, "effective_n_traces": 3}}
    h = R.hierarchy(R._validated(st))
    assert h["overall_macro"] == 1.0 and set(h["sub_axes"]) == {"A05.S05"}


def test_validated_rule_holds_without_exception():
    for sid, v in tiers()["validated"].items():
        assert v["kat_pass"] >= 0.85 and v["accepted_defects"] <= 1, sid
