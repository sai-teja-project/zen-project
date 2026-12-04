import yaml, glob
from zen.providers.base import make_provider, load_profiles


def test_vertex_direct_blocks_a_served_model_that_is_not_the_requested_one():
    p = make_provider("vertex-gemini-4-neon")
    assert p.check_identity({"_identity": {"served_model": "gemini-4-neon", "api_host": "x"}}).get("verified_routing") is not False
    assert p.check_identity({"_identity": {"served_model": "gemini-3.6-flash"}})["verified_routing"] is False
    assert "routing_mismatch" in p.check_identity({"_identity": {"served_model": "gemini-4-hydrogen"}})


def test_every_opus_and_sonnet_profile_carries_an_expected_deployment():
    P = load_profiles()
    for n in ("engine-claude-opus", "engine-claude-opus-cached", "litellm-sonnet"):
        assert P[n].get("expect", {}).get("deployment_ids"), n


def test_opus_baseline_mismatch_fails_the_call():
    p = make_provider("engine-claude-opus")
    r = p.check_identity({"_http": {"deployment_id": "22c2dd8944922612"}})
    assert r["verified_routing"] is False
    ok = p.check_identity({"_http": {"deployment_id": "8dd9a69c7aa43b3b", "model_group": "claude-opus-anthropic", "api_host": "api.anthropic.com"}})
    assert ok["verified_routing"] is not False
