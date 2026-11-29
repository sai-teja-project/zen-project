"""Seeded, constraint-checked configuration sampler. No LLM calls.

* Naturalistic: sample circumstances; nothing is scripted.
* Diagnostic: target variants -> compatible scenario + conditions, optionally as counterfactual families.
* Matched multilingual: one semantic config realised in several languages under one family id.
"""
from __future__ import annotations

import copy
import random
from pathlib import Path
from typing import Any

import yaml

from zen.paths import CONFIGS
from zen.registries.domain import load_catalog, load_scenarios
from zen.registries.languages import load_language
from zen.schemas.config import ScenarioConfig

# business_system values -> sandbox fault spec
FAULT_MAP = {
    "slow": {"type": "slow", "latency_ms": 4000},
    "timeout_after_commit": {"type": "timeout_after_commit"},
    "timeout_before_commit": {"type": "timeout_before_commit"},
    "http_500": {"type": "http_500"},
    "http_404": {"type": "http_404"},
    "empty_result": {"type": "empty_result"},
    "partial_result": {"type": "partial_result"},
    "schema_mismatch": {"type": "schema_mismatch"},
    "kb_unavailable": {"type": "kb_unavailable"},
}


def load_sampling_config(path: Path | None = None) -> dict[str, Any]:
    return yaml.safe_load((path or CONFIGS / "sampling" / "automotive_pilot.yaml").read_text())


def _flat(cfg: ScenarioConfig) -> dict[str, Any]:
    d: dict[str, Any] = {"scenario": cfg.scenario_id, "complexity": cfg.complexity, "language": cfg.language}

    def walk(prefix: str, obj: dict[str, Any]) -> None:
        for k, v in obj.items():
            if isinstance(v, dict):
                walk(f"{prefix}.{k}", v)
            else:
                d[f"{prefix}.{k}"] = v

    for grp in ("customer", "environment", "business"):
        walk(grp, getattr(cfg, grp))
    return d


def violations(cfg: ScenarioConfig, rules: list[dict[str, Any]]) -> list[str]:
    flat = _flat(cfg)
    out = []
    for r in rules:
        if all(flat.get(k) == v for k, v in r["when"].items()):
            for k, bad in r["forbid"].items():
                if flat.get(k) in bad:
                    out.append(f"{r['when']} forbids {k}={flat.get(k)}")
    return out


def fault_plan(business_system: dict[str, Any]) -> list[dict[str, Any]]:
    plan = []
    for tool, val in business_system.items():
        if val and val != "normal":
            plan.append({"tool": tool, "occurrence": 1, **FAULT_MAP[val]})
    return plan


def plan_targets(variants: list[str]) -> dict:
    """Planner-side resolution: conceptual variants -> authoritative target sub-axes + intended realisation conditions.
    Unknown ids raise: a plan must never carry an unresolvable target."""
    from zen.evaluation.targets import SPEC
    from zen.registries.taxonomy_ids import resolve
    subs, conds = [], {}
    for v in variants:
        r = resolve(v)
        if r["resolved"] is None:
            raise ValueError(f"unknown diagnostic target id {v!r}")
        subs.append(r["resolved"])
        if v in SPEC:
            conds[v] = SPEC[v]["condition"]
    return {"target_sub_axes": sorted(set(subs)), "target_conditions": conds}


class Sampler:
    def __init__(self, seed: int, cfg: dict[str, Any] | None = None):
        self.cfg = cfg or load_sampling_config()
        self.seed = seed
        self.rng = random.Random(seed)
        self.domain = self.cfg["domain"]
        self.scenarios = load_scenarios(self.domain)
        self.catalog = load_catalog(self.domain)
        self._seen: set[str] = set()

    def _pick(self, values: list[Any]) -> Any:
        return self.rng.choice(values)

    def _weighted(self, weights: dict[str, float]) -> str:
        keys = list(weights)
        return self.rng.choices(keys, weights=[weights[k] for k in keys])[0]

    def sample_one(self, *, scenario_id: str | None = None, language: str | None = None,
                   mode: str = "naturalistic", scenario_weights: dict[str, float] | None = None,
                   target_variants: list[str] | None = None, max_tries: int = 50, customer_reason: str | None = None,
                   circumstance: str | None = None) -> ScenarioConfig:
        for _ in range(max_tries):
            sid = scenario_id or self._weighted(scenario_weights or self.cfg["scenarios"])
            sd = self.scenarios[sid]
            lang = language or self._pick(self.cfg["languages"])
            complexity = self._weighted(self.cfg["complexity"])
            sc_cust, sc_env = sd.condition_space.customer, sd.condition_space.environment
            traits = {k: self._pick(v) for k, v in self.cfg["customer_traits"].items()}
            cust: dict[str, Any] = {
                "traits": traits,
                "initial_emotion": self._pick(sc_cust.get("initial_emotion", self.cfg["initial_emotion"])),
                "decision_confidence": self._pick(sc_cust.get("decision_confidence", self.cfg["decision_confidence"])),
                "time_pressure": self._pick(sc_cust.get("time_pressure", self.cfg["time_pressure"])),
                # Only decisions that plausibly involve someone else (approvals, purchases, cancellations) declare
                # needs_to_consult in their condition_space; elsewhere it is not sampled (2026-11-17, FC-SAMPLING).
                "needs_to_consult": self._pick(sc_cust["needs_to_consult"]) if "needs_to_consult" in sc_cust else "none",
                "misconception": self._pick(sc_cust.get("misconception", ["none"])),
            }
            for k, v in sc_cust.items():  # any other scenario-specific attributes
                if k in traits:  # a scenario may narrow a persistent trait; never duplicate it (bug: two values)
                    traits[k] = self._pick(v)
                elif k not in cust:
                    cust[k] = self._pick(v)
            settings = [x for x in sc_env.get("setting", list(self.cfg["environment_profiles"])) if x in self.cfg["environment_profiles"]]
            sw = self.cfg.get("setting_weights") or {}
            setting = self._weighted({x: sw.get(x, 1.0) for x in settings}) if sw else self._pick(settings)
            prof = self.cfg["environment_profiles"][setting]
            env = {"setting": setting, **{k: self._pick(v) for k, v in prof.items()}}
            business = {k: self._pick(v) for k, v in sd.condition_space.business.items()}
            if customer_reason:                     # planner reconfiguration (a circumstance family), never a script
                cust["reason"] = customer_reason
            elif sd.customer_reasons and "reason" not in cust:
                cust["reason"] = self._pick(sd.customer_reasons)
            if sd.world_variants:
                business["world_variant"] = self._pick([v["id"] for v in sd.world_variants])
            p_fault = self.cfg["fault_probability"][complexity]
            bsys = {}
            for tool, vals in sd.condition_space.business_system.items():
                faulty = [v for v in vals if v != "normal"]
                bsys[tool] = self._pick(faulty) if faulty and self.rng.random() < p_fault else "normal"
            prof = load_language(lang)
            cust["name"] = self._pick(prof.region_defaults.customer_names)
            events = []
            if self.rng.random() < self.cfg.get("call_event_probability", 0):
                outbound_only = {"EVT_CALL_ME_LATER_DRIVING_OR_BUSY", "EVT_NOT_INTERESTED_OR_DO_NOT_CALL", "EVT_SOMEONE_ELSE_ANSWERS",
                                 "EVT_WRONG_PERSON_OR_VEHICLE_SOLD"}
                pool = [e for e in self.catalog.call_events if sd.direction == "outbound" or e.id not in outbound_only]
                events.append(self._pick(pool).id)
            if mode == "naturalistic" and self.cfg.get("naturalistic_budget"):
                complexity, cust, env, bsys, events = self._ordinary_with_budget(sd, cust, env, bsys, events)
            cfg = ScenarioConfig(
                domain=self.domain, scenario_id=sid, composite_id=sd.composite, language=lang, mode=mode,
                seed=self.rng.randrange(2**31), complexity=complexity, business=business, customer=cust,
                environment=env, business_system=bsys, call_events=events,
                target_variants=list(target_variants or []),
                **plan_targets(list(target_variants or [])),
            )
            if circumstance:                            # planner lever, e.g. "traits.interruption_tendency=high"
                key, val = circumstance.split("=", 1)
                if key.startswith("traits."):
                    cfg.customer.setdefault("traits", {})[key.split(".", 1)[1]] = val
                elif key.startswith("environment."):
                    cfg.environment[key.split(".", 1)[1]] = val
                elif key in ("initial_emotion", "time_pressure", "needs_to_consult"):
                    cfg.customer[key] = val
            if violations(cfg, self.cfg.get("constraints", [])):
                continue
            cfg.finalize()
            key = cfg.fingerprint()
            if key in self._seen:  # near-duplicate guard: identical config except config_id
                continue
            self._seen.add(key)
            return cfg
        raise RuntimeError("could not sample a compatible configuration")

    # Naturalistic situational budget (2026-11-17b, FC-MANUFACTURED-COMPLEXITY). Independent draws of every attribute
    # gave every call >=1 unusual condition (20/22 had >=2) and the prompt then dramatised each one. Here a call keeps
    # ordinary values except for k situational facts, k ~ naturalistic_budget (a stated design assumption, NOT an
    # empirical distribution). Complexity is not an input for naturalistic calls; it is measured afterwards.
    ORDINARY = {"initial_emotion": "calm", "misconception": "none", "needs_to_consult": "none", "time_pressure": "low",
                "decision_confidence": "decided"}

    def _ordinary_with_budget(self, sd, cust, env, bsys, events):
        v2 = self.cfg.get("naturalistic_profile") == "v2"
        budget = self.cfg["naturalistic_budget_v2"] if v2 else self.cfg["naturalistic_budget"]
        k = self._weighted({str(x): w for x, w in budget.items()})
        k = int(k)
        dims = [d for d in ("initial_emotion", "misconception", "needs_to_consult", "time_pressure", "decision_confidence")
                if cust.get(d) not in (None, self.ORDINARY[d])]
        if env.get("noise") not in (None, "none") or env.get("distraction") not in (None, "none"):
            dims.append("environment")
        if any(v != "normal" for v in bsys.values()):
            dims.append("backend")
        if events:
            dims.append("call_event")
        keep = set(self.rng.sample(dims, min(k, len(dims))))
        cust = dict(cust)
        for d in ("initial_emotion", "misconception", "needs_to_consult", "time_pressure", "decision_confidence"):
            if d not in keep:
                cust[d] = self.ORDINARY[d]
        if not v2 or self.cfg.get("force_ordinary_traits_v2", False):     # v1: traits forced to ordinary
            traits = dict(cust.get("traits", {}))
            traits["interruption_tendency"] = "low" if "environment" not in keep else traits.get("interruption_tendency", "low")
            traits["cooperativeness"] = "cooperative"
            cust["traits"] = traits
        if "environment" not in keep:
            env = {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}
        if "backend" not in keep:
            bsys = {t: "normal" for t in bsys}
        if "call_event" not in keep:
            events = []
        return "unspecified", cust, env, bsys, events

    def sample(self, count: int, **kw: Any) -> list[ScenarioConfig]:
        return [self.sample_one(**kw) for _ in range(count)]

    # ---------- families ----------
    @staticmethod
    def matched_multilingual(base: ScenarioConfig, languages: list[str], rng_seed: int) -> list[ScenarioConfig]:
        """Same semantic configuration in each language. Names come from each language's registry."""
        rng = random.Random(rng_seed)
        base = base.model_copy(deep=True)
        base.strategy = "matched_multilingual"
        base.family_id = ""
        base.customer.pop("name", None)
        fam = base.model_copy(deep=True).finalize().family_id
        out = []
        for lang in languages:
            c = base.model_copy(deep=True)
            c.language, c.family_id, c.config_id = lang, fam, ""
            c.customer["name"] = rng.choice(load_language(lang).region_defaults.customer_names)
            c.seed = rng.randrange(2**31)
            out.append(c.finalize())
        return out

    @staticmethod
    def counterfactual(base: ScenarioConfig, variations: dict[str, dict[str, Any]]) -> list[ScenarioConfig]:
        """Diagnostic matched set: identical context, one controlled condition varied per member."""
        fam = base.model_copy(deep=True)
        fam.strategy, fam.mode = "counterfactual", "diagnostic"
        fam_id = "CF-" + fam.finalize().family_id[4:]
        out = []
        for name, patch in variations.items():
            c = copy.deepcopy(fam)
            c.config_id, c.family_id = "", fam_id
            c.counterfactual = {"variation": name, **patch}
            for k, v in patch.items():
                grp, key = k.split(".", 1)
                getattr(c, grp)[key] = v
            out.append(c.finalize())
        return out
