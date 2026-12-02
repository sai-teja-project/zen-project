"""REF-2 rules and metrics on synthetic calls only."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.evaluation import ref2_metrics as M  # noqa: E402
from zen.evaluation.ref2_rules import evaluate  # noqa: E402

GOOD = [("agent", "Namaste, main Zen Motors se bol rahi hoon."), ("caller", "haan ji"),
        ("agent", "Aapki gaadi ki service kab karwayi thi?"), ("caller", "pichhle mahine"),
        ("agent", "Kya main Saturday ka slot book kar doon?"), ("caller", "haan kar do"),
        ("agent", "Slot book ho gaya hai."), ("caller", "theek hai"),
        ("agent", "Dhanyavaad, aapka din shubh ho."), ("caller", "thank you")]


def test_rules_good_and_each_failure():
    assert evaluate(GOOD, 120)["good"]
    assert not evaluate(GOOD, 20)["R1_connected_plausible_length"]
    assert not evaluate(GOOD[:-2], 120)["R2_natural_end"]
    loop = GOOD[:2] + [("agent", "Aapka number bataiye?"), ("caller", "")] * 3 + GOOD[-2:]
    assert not evaluate(loop, 120)["R3_no_excessive_loop"]
    bad = GOOD[:3] + [("caller", "aap robot ho kya")] + GOOD[4:]
    assert not evaluate(bad, 120)["R4_no_complaint_about_agent"]
    assert evaluate(GOOD, 120)["R5_outcome_not_failed_or_angry"] is None
    assert not evaluate(GOOD, 120, outcome="failed")["good"]


def test_features_and_aggregate():
    f = M.features(GOOD)
    assert f["agent_turns"] == 5 and f["q_end"] == 2 and f["kinds"]["consent"] == 1 and f["kinds"]["missing_value"] == 1
    assert f["offers"] == 0 and f["consent_b2b"] == 0
    a = M.aggregate([f, f], B=50)
    assert a["n_calls"] == 2 and a["stats"]["question_ending_rate"]["value"] == 0.4
    assert a["stats"]["question_ending_rate"]["ci95"] == [0.4, 0.4]


def test_unprompted_offer_and_back_to_back():
    call = [("agent", "Kya main aapko WhatsApp par quotation bhej doon?"), ("caller", "hmm"),
            ("agent", "Kya main callback schedule kar doon?"), ("caller", "WhatsApp pe bhejo")]
    f = M.features(call)
    assert f["offers"] == 2 and f["offers_unprompted"] == 2 and f["consent_b2b"] == 1


def test_overlap():
    assert M.overlap({"ci95": [0.1, 0.3]}, {"ci95": [0.25, 0.5]}) and not M.overlap({"ci95": [0.1, 0.2]}, {"ci95": [0.3, 0.4]})


def test_small_slices_get_conservative_intervals():
    f = M.features(GOOD); a = M.aggregate([f, f], B=50)
    q = a["stats"]["question_ending_rate"]
    assert q["ci95"] == [0.4, 0.4] and q["ci95_conservative"][0] < 0.1 and q["ci95_conservative"][1] > 0.85
    assert M.band(q) == q["ci95_conservative"] and "understates" in q["ci_note"]
