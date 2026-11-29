from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Event


def test_default_visibility_hides_reference_speech():
    e = Event(id="E1", type="customer_speech", seq=1, reference_text="x")
    assert "agent" not in e.visibility
    assert "agent" in Event(id="E2", type="stt_final", seq=2, text="x").visibility
    assert Event(id="E3", type="stt_partial", seq=3, text="x").visibility == ["harness", "evaluator"]
    assert Event(id="E4", type="customer_state_update", seq=4).visibility == ["evaluator"]


def test_config_fingerprint_and_family():
    a = ScenarioConfig(domain="automotive", scenario_id="S", language="hi-IN", seed=1).finalize()
    b = ScenarioConfig(domain="automotive", scenario_id="S", language="ta-IN", seed=2).finalize()
    assert a.config_id != b.config_id
    assert a.family_id == b.family_id  # same semantics, different language/seed => same family
