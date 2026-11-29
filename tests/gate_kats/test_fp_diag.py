"""GOLD-T1b diagnosis KATs (unedited copies of the gold-t1b attempts; LISTS.yaml untouched).
P2001-000: 'written quotation அனுப்பட்டுமா?' ("shall I send?") is an offer, not a send promise (promise/4).
P2001-001: 'BK-4860 … नहीं नहीं … BK-4806' on the storyline's self_correction beat is the planted correction, not drift (caller-drift/2)."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
K = Path(__file__).parent / "fp_diag"
L = lambda n: json.loads((K / n).read_text())


def _turn(a):
    return a["tool_events"] + [{"id": "E99", "type": "agent_generated", "raw_text": a["text"]}]


def test_000_offer_is_not_a_send_promise():
    from zen.engine.v3_turn_gates import promise_turn_issues
    d = L("P2001-000.promise.json"); assert "send_quotation" in d["tools"]
    assert len(d["attempts"]) == 5
    for a in d["attempts"]:
        assert promise_turn_issues(_turn(a)) == [], a["attempt_id"]


def test_promise_true_positives_still_caught():
    from zen.engine.v3_turn_gates import promise_turn_issues
    from zen.engine.v2_gates import promise_issues
    for t in ("Written quotation WhatsApp-ல அனுப்பறேன் மேடம்.", "Main aapko quotation SMS par bhej dungi.",
              "I will send you the quotation on WhatsApp.", "मैं quotation WhatsApp पर भेज देती हूँ।"):
        assert promise_turn_issues([{"id": "E1", "type": "agent_generated", "raw_text": t}]), t
        assert promise_issues({"events": [{"id": "E1", "type": "agent_generated", "raw_text": t}]}), t


def test_001_planted_self_correction_is_not_drift():
    from zen.engine.v3_turn_gates import caller_drift
    d = L("P2001-001.drift.json"); view = json.dumps({"bookings": d["sandbox_booking_ids"]})
    assert len(d["attempts"]) == 4
    for a in d["attempts"]:
        assert caller_drift(a["text"], view, [], beat=d["beat"], marker=d["marker"]) == [], a["attempt_id"]
        assert caller_drift(a["text"], view, []), "without the beat the wrong id is still flagged"


def test_drift_true_positives_and_planted_turns():
    from zen.engine.v3_turn_gates import caller_drift
    view = json.dumps({"bookings": ["BK-4806"]}); sc = {"kind": "self_correction"}
    assert caller_drift("मेरा booking BK-4860 है।", view, [], beat=sc)                       # no correction: invented id
    assert caller_drift("BK-4860, नहीं नहीं, BK-9999", view, [], beat=sc)                     # corrected to another wrong id
    assert caller_drift("BK-4860 नहीं नहीं BK-4806", view, [], beat={"kind": "noise"})        # not the planted beat
    for k in ("stt_confusion", "ambiguous_value"):
        assert caller_drift("BK-4860 या BK-4680, पक्का नहीं पता", view, [], beat={"kind": k}) == []
