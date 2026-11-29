"""Apply the current (v5) sampling principles to legacy configurations (2026-11-18).

Legacy configs (v2-v4) stack many situational facts. normalize() keeps at most k non-ordinary facts, where k is drawn
from the naturalistic budget with the config's own seed (deterministic), PROTECTS facts a diagnostic target needs
(noise/line for STT targets, the faulted backend for failure targets, call events for turn-dynamic targets), adds the
scenario's private customer reason when missing, and records what was dropped. The original config is never edited;
the normalised config gets a new config_id and `normalized_from`.
"""
from __future__ import annotations

import copy
import hashlib
import json
import random
from typing import Any

from zen.registries.domain import load_scenarios
from zen.sampling.sampler import Sampler

ORD = {"initial_emotion": "calm", "misconception": "none", "needs_to_consult": "none", "time_pressure": "low",
       "decision_confidence": "decided"}
PROTECT = {"A04.S01": {"environment"}, "A04.S02": {"environment"}, "A06.S01": {"environment", "call_event"},
           "A06.S02": {"call_event", "environment"}, "A04.S03": {"backend"}, "A05.S05": {"backend"}}


def normalize(cfg: dict[str, Any], sampling_cfg: dict[str, Any] | None = None) -> tuple[dict[str, Any], dict[str, Any]]:
    c = copy.deepcopy(cfg)
    if sampling_cfg is None:
        import yaml
        from zen.paths import PROMPTS
        sampling_cfg = yaml.safe_load((PROMPTS.parent / "configs" / "sampling" / "automotive_all.yaml").read_text())
    s = Sampler(seed=cfg["seed"], cfg=sampling_cfg)
    rng = random.Random(cfg["seed"])
    sd = load_scenarios(cfg["domain"])[cfg["scenario_id"]]
    cust, env = c["customer"], c["environment"]
    facts = {d: cust.get(d) for d in ORD if cust.get(d) not in (None, ORD[d])}
    if env.get("noise") not in (None, "none") or env.get("distraction") not in (None, "none") or env.get("line_quality") == "intermittent":
        facts["environment"] = env.get("setting")
    if any(v != "normal" for v in (c.get("business_system") or {}).values()):
        facts["backend"] = "fault"
    if c.get("call_events"):
        facts["call_event"] = ",".join(c["call_events"])
    protected = set()
    for tv in c.get("target_variants") or []:
        protected |= PROTECT.get(".".join(tv.split(".")[:2]), set())
    budget = s.cfg["naturalistic_budget"]
    k = int(rng.choices(list(budget), weights=list(budget.values()))[0])
    free = [f for f in facts if f not in protected]
    keep = set(rng.sample(free, min(k, len(free)))) | (protected & set(facts))
    dropped = {f: v for f, v in facts.items() if f not in keep}
    for d in ORD:
        if d in dropped:
            cust[d] = ORD[d]
    traits = cust.setdefault("traits", {})
    if traits.get("cooperativeness") not in (None, "cooperative") and "initial_emotion" in dropped:
        traits["cooperativeness"] = "cooperative"
    for t in ("talkativeness", "domain_knowledge"):  # duplicated legacy keys outside traits
        cust.pop(t, None)
    if "environment" in dropped:
        c["environment"] = {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}
    if "backend" in dropped:
        c["business_system"] = {t: "normal" for t in c.get("business_system") or {}}
    if "call_event" in dropped:
        c["call_events"] = []
    if sd.customer_reasons and "reason" not in cust:
        cust["reason"] = rng.choice(sd.customer_reasons)
    c["complexity"] = "unspecified"
    c["normalized_from"] = cfg["config_id"]
    c["config_id"] = "CFG-" + hashlib.sha256(json.dumps(c, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    report = {"from": cfg["config_id"], "to": c["config_id"], "facts_before": facts, "kept": sorted(keep),
              "protected": sorted(protected & set(facts)), "dropped": dropped, "reason_added": cust.get("reason")}
    return c, report
