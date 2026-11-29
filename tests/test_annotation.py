from zen.qa.annotation import agreement, discovery_metrics


def X(who, j): return [{"call": "C", "annotator": who, "answers": {"E1": {"done": True, "j": {s: {"v": v} for s, v in j.items()}}}}]


def test_agreement_separates_positive_negative_and_uncertain():
    r = agreement(X("a", {"s1": "applicable", "s2": "uncertain"}), X("b", {"s1": "applicable", "s3": "applicable"}), ["s1", "s2", "s3", "s4"])
    assert (r["pairs"], r["uncertain"], r["disagreements"]) == (3, 1, 1) and r["positive_agreement"] == 2 / 3 and r["negative_agreement"] == 2 / 3


def test_wrong_anchor_is_found_but_not_exact():
    t = {("C", "E2", "s")}; f = {("C", "E1", "s"), ("C", "E9", "x")}
    r = discovery_metrics(t, f, {("C", "E1", "s"): ("C", "E2", "s")})
    assert r["recall_exact"] == 0 and r["recall_any_anchor"] == 1 and r["precision_any_anchor"] == .5 and r["anchor_accuracy"] == 0


def test_ai_exports_are_refused_as_human_labels():
    import pytest
    with pytest.raises(ValueError):
        agreement([{**X("a", {})[0], "annotator": "Model - NOT a human annotator"}], X("b", {}), ["s1"])
