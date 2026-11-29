"""Naturalistic methodology v2: sampled circumstances reach the author as causal tendencies (prompt v7), profile v2
stops forcing ordinary traits, and realisation is measurable. No model calls."""
import yaml
from zen.generation import generator as G
from zen.generation.world import build_world
from zen.sampling.sampler import Sampler


def _cfg(profile):
    c = yaml.safe_load(open("configs/sampling/automotive_all.yaml")); c["naturalistic_profile"] = profile; return c


def test_v2_keeps_sampled_traits_v1_forces_them():
    hi = {p: 0 for p in ("v1", "v2")}
    for p in hi:
        s = Sampler(seed=5, cfg=_cfg(p))
        for i in range(120):
            c = s.sample_one(scenario_id="AUT-ARCH-RSA-EXPIRED", language="hi-IN", mode="naturalistic")
            hi[p] += c.customer["traits"]["interruption_tendency"] == "high"
    assert hi["v2"] > hi["v1"]


def test_v7_situation_states_causal_tendencies_v6_does_not(monkeypatch):
    s = Sampler(seed=9, cfg=_cfg("v2"))
    c = next(x for x in (s.sample_one(scenario_id="AUT-ARCH-RSA-EXPIRED", language="ta-IN", mode="naturalistic") for _ in range(200))
             if x.customer["traits"]["interruption_tendency"] == "high")
    w = build_world(c)
    monkeypatch.setattr(G, "PROMPT_VERSION", "trace_generation/v7")
    assert "talks over the agent" in G.situation(w) and "tts_interrupted" in G.situation(w)
    monkeypatch.setattr(G, "PROMPT_VERSION", "trace_generation/v6")
    assert "talks over the agent" not in G.situation(w)


def test_v7_contract_has_no_suppression_clause():
    t = open("prompts/trace_generation/v7/contract.md").read()
    assert "Do not add drama" not in t and "Never add an event that has no cause" in t
