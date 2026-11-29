"""author-contracts/2: v1 contracts unchanged; new deterministic checks for A07.S05 / A07.S06 and structural checks."""
from zen.simulation import author_contracts as AC


def _chk(sid, turns, d, rests):
    return AC.check_decision({"sub_axis": sid, "turn": d, "rests_on": rests}, turns, {}, [])


T = [{"speaker": "customer", "said": "EMI 18000 aa raha hai aur 22000 bhi bola tha", "mode": "reply"},
     {"speaker": "agent", "text": "ji, 18000 aur 22000 do option hain"},
     {"speaker": "customer", "said": "thoda kam ho sakta hai kya", "mode": "reply"},
     {"speaker": "agent", "text": "tenure badhane se kam hoga"}]


def test_relative_quantity_realised_and_not():
    assert _chk("A07.S05", T, 3, [2])["realised"]
    t2 = [dict(x) for x in T]; t2[2]["said"] = "theek hai"
    assert not _chk("A07.S05", t2, 3, [2])["realised"]


def test_reference_needs_referring_expression_and_candidates():
    t = [dict(x) for x in T]; t[2]["said"] = "pehle wala theek hai"
    assert _chk("A07.S06", t, 3, [2])["realised"]
    t[0]["said"] = "EMI bata dijiye"; t[1]["text"] = "ji"
    assert not _chk("A07.S06", t, 3, [2])["checks"]["several_candidate_values_visible"]


def test_intervening_customer_turn_breaks_immediacy():
    t = T + [{"speaker": "customer", "said": "aur kuch nahi", "mode": "reply"}, {"speaker": "agent", "text": "ji"}]
    assert not _chk("A08.S01", t, 5, [2])["checks"]["decision_immediately_after_cited_turn"]


def test_v1_contracts_unchanged():
    import yaml
    v1 = yaml.safe_load(open(AC.REG.parent / "author_contracts_v1.yaml"))["contracts"]
    c = AC.contracts()
    assert all(c[k] == v for k, v in v1.items())
