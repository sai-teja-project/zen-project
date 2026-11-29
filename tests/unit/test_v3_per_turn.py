"""per-turn-gates/1 (V3-T2): reference caps, new-issue attribution, caller drift."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from zen.engine import v3_turn_gates as PT


def test_reference_caps():
    r = PT.reference(); assert r["word_cap"] == 38 and 0.2 < r["q_rate"] < 0.35


def test_rate_issues():
    assert PT.rate_issues(["एक " * 40]) and not PT.rate_issues(["जी, मैं देखती हूँ।"])
    assert PT.rate_issues(["क्या?", "हाँ?", "ठीक?", "बताइए?"])                       # 4/4 end in a question


def test_new_issues_only():
    assert PT.new_issues({"eta": ["E3: x"]}, {"eta": ["E3: x", "E9: y"]}) == {"eta": ["E9: y"]}
    assert PT.new_issues({"eta": ["E3: x"]}, {"eta": ["E3: x"]}) == {}


def test_caller_drift():
    view = '{"vehicle": "Creta SX", "booking_id": "BK-6055"}'
    assert not PT.caller_drift("मेरी Creta की booking BK-6055 है", view, ["Creta", "Nexon"])
    assert PT.caller_drift("मेरी Nexon की booking", view, ["Creta", "Nexon"])
    assert PT.caller_drift("booking BK-1042", view, ["Creta"])
