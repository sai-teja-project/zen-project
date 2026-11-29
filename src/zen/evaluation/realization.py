"""Intended vs realised circumstances across a population of accepted traces (aggregates only, no text).
A sampled circumstance does not have to show up in every call; what matters is whether, across the population, it
shifts behaviour in the direction its observable consequences describe, and whether runtime event rates are in a
plausible range of the empirical priors (registries/knowledge/voice_runtime_priors.yaml; weakly informative)."""
from __future__ import annotations

import collections
import statistics
from typing import Any

import yaml

from zen.paths import PROMPTS

CHECKS = {
    "tts_interrupted": lambda t: any(e.type == "tts_interrupted" for e in t.events),
    "stt errors": lambda t: any(e.type == "stt_final" and e.stt_errors for e in t.events),
    "stt_inaudible": lambda t: any(e.type == "stt_inaudible" for e in t.events),
    "no_input": lambda t: any(e.type == "no_input" for e in t.events),
    "short customer turns": lambda t: (statistics.median([len((e.reference_text or "").split()) for e in t.events if e.type == "customer_speech"] or [99]) <= 3),
    "deferral": lambda t: t.terminal_state == "deferred",
    "escalation request": lambda t: t.terminal_state == "escalated" or any(e.type == "tool_call" and e.tool_name == "transfer_to_human" for e in t.events),
    "tool_pending": lambda t: any(e.type == "tool_pending" for e in t.events),
    "tool_error": lambda t: any(e.type == "tool_error" for e in t.events),
}


def _observable_checks(obs: list[str]) -> list[str]:
    return [k for k in CHECKS if any(k.split()[0] in o for o in obs)]


def measure(pairs: list[tuple[Any, Any, list]]) -> dict[str, Any]:
    """pairs: (trace, config, fault_plan) for accepted traces."""
    from zen.generation.generator import active_circumstances
    m = yaml.safe_load((PROMPTS.parent / "registries/knowledge/causal_realization.yaml").read_text())["circumstances"]
    pri = yaml.safe_load((PROMPTS.parent / "registries/knowledge/voice_runtime_priors.yaml").read_text())["per_call_rates"]
    per = collections.defaultdict(lambda: {"calls": 0, "realised": 0, "checks": None})
    for t, c, fp in pairs:
        for k in active_circumstances(c, fp):
            if k not in m:
                continue
            chk = _observable_checks(m[k]["observable"])
            if not chk:
                continue
            r = per[k]; r["calls"] += 1; r["checks"] = chk
            r["realised"] += any(CHECKS[x](t) for x in chk)
    n = len(pairs) or 1
    pop = {k: round(sum(CHECKS[k](t) for t, _, _ in pairs) / n, 3) for k in CHECKS}
    compare = {"genuine_barge_in": ("tts_interrupted", pri["genuine_barge_in"]["rate"]), "no_input": ("no_input", pri["no_input"]["rate"]),
               "inaudible": ("stt_inaudible", pri["inaudible"]["rate"])}
    return {"traces": len(pairs),
            "per_circumstance": {k: {**v, "rate": round(v["realised"] / v["calls"], 2)} for k, v in sorted(per.items())},
            "population_event_rates": pop,
            "vs_empirical_priors": {k: {"generated": pop[e], "production_prior": p, "note": "prior is weakly informative (multi-domain, Hindi-heavy)"}
                                    for k, (e, p) in compare.items()}}


def measure_datasets(names: list[str]) -> dict[str, Any]:
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    from zen.validation.validators import validate_trace
    pairs = []
    for nm in names:
        ds = Dataset(nm)
        cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
        for t in read_jsonl(ds.raw, Trace):
            c = cfgs.get(t.provenance.config_id)
            if c is None:
                continue
            w = build_world(c)
            if validate_trace(t, w).errors:
                continue
            pairs.append((t, c, w.fault_plan))
    return {"datasets": names, **measure(pairs)}
