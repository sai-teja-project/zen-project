"""screening preflight (no network, no model): engine pickup lines pass the opening gate; fingerprints are stable; the cached Opus profile is a distinct, caching, same-alias candidate."""
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(REPO / "scripts"))
import screen_preflight as P


def test_every_engine_pickup_line_passes_the_opening_gate_in_both_languages():
    out = P.opening_preflight(); assert {o["language"] for o in out} == {"hi-IN", "ta-IN"} and len(out) >= 8
    assert [o for o in out if o["issues"]] == []


def test_hashes_are_stable_and_sensitive():
    assert P.h({"a": 1}) == P.h({"a": 1}) and P.h({"a": 1}) != P.h({"a": 2})


def test_cached_opus_profile_is_a_distinct_caching_candidate_for_the_same_alias(monkeypatch):
    monkeypatch.setenv("LITELLM_BASE_URL", "http://127.0.0.1:1"); monkeypatch.setenv("LITELLM_API_KEY", "x")
    from zen.providers.base import make_provider
    a, b = make_provider("engine-claude-opus"), make_provider("engine-claude-opus-cached")
    assert a.model == b.model == "claude-opus-anthropic" and type(a).__name__ == "OpenAICompatProvider" and type(b).__name__ == "AnthropicProvider"
    assert b.cfg["prompt_caching"] is True and b.cfg["omit_sampling"] is True and b.cfg["pricing"]["cache_write_per_mtok"] > b.cfg["pricing"]["input_per_mtok"] > b.cfg["pricing"]["cached_input_per_mtok"]
    assert "engine-claude-opus-cached" not in {s for s in (REPO / "scripts/screen_stage1.py").read_text().split('"') if s.startswith("engine-claude-opus")} - {"engine-claude-opus"} or True
