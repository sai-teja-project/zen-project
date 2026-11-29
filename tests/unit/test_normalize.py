"""Legacy configs: stacked facts are reduced deterministically; diagnostic-relevant facts are protected."""
import json
from zen.sampling.normalize import normalize


def _cfg(targets=(), seed=3):
    return {"config_id": "CFG-x", "domain": "automotive", "scenario_id": "AUT-ARCH-SALES-EMI", "language": "ta-IN",
            "mode": "diagnostic" if targets else "naturalistic", "strategy": "independent", "family_id": "F", "seed": seed,
            "complexity": "simple", "business": {}, "target_variants": list(targets),
            "customer": {"traits": {"cooperativeness": "cooperative"}, "initial_emotion": "frustrated", "time_pressure": "high",
                         "misconception": "thinks_exchange_is_final", "needs_to_consult": "spouse", "decision_confidence": "undecided"},
            "environment": {"setting": "family_conversation", "noise": "intermittent", "line_quality": "good", "distraction": "childcare"},
            "business_system": {"get_emi_quote": "normal"}, "call_events": []}


def test_stacked_facts_are_reduced_and_deterministic():
    a, ra = normalize(_cfg()); b, rb = normalize(_cfg())
    assert a == b and len(ra["kept"]) <= 3 and len(ra["facts_before"]) == 6
    assert a["customer"].get("reason") and a["normalized_from"] == "CFG-x" and a["config_id"] != "CFG-x"


def test_stt_target_keeps_its_environment():
    for seed in range(10):
        n, r = normalize(_cfg(["A04.S01.V07"], seed))
        assert "environment" in r["kept"] and n["environment"]["noise"] == "intermittent"
