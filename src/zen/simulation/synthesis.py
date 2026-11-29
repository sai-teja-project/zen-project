"""Bounded autonomous situation synthesis (POC, 2026-11-19).

From a domain archetype (policies, tools, world state, terminal states, catalogue scenarios, condition space) and the
customer-behaviour knowledge, a model proposes situations in the existing Situation contract. Diversity is steered by
sampled DECISION DRIVERS (what the customer's decision hinges on), not by resampling names or prices. Every proposal
goes through situation.validate; invalid proposals are kept with their problems, never repaired by hand.
Provenance of every synthesized situation: "synthesized" (model), checked by the deterministic validator only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import random
from typing import Any

import yaml

DRIVERS = ["affordability vs desire", "time pressure vs thoroughness", "low trust from a past experience",
           "a third person who must agree", "a mistaken belief about policy or price", "competing offer elsewhere",
           "a constraint that conflicts with the default process", "uncertainty about what is really needed",
           "a commitment already made to someone else", "changing circumstances during the call"]

PROMPT = """You design realistic customer situations for phone calls with a business, used to generate benchmark
conversations. You are given the business domain design. Propose ONE situation in which a real person calls (or is called)
with their own life around the call. It must create a genuine decision whose outcome depends on how the conversation goes,
using only what the domain supports (tools, policies, world state below). Do not invent business capabilities, prices or
policies that the design does not contain. Do not write dialogue.

{circumstances}{fixed}Decision drivers for this situation (what the customer's decision mainly hinges on): {drivers}
Language of the call: {language}

DOMAIN DESIGN
Archetype: {archetype}
Customer objective (designer's summary): {objective}
Business policies: {policies}
Tools available to the agent: {tools}
Possible end states: {terminal}
Business world state (records the agent can look up): {state}
Catalogue scenarios composed here: {catalog}
Conditions the designers vary: {conditions}
Ordinary reasons customers have called about this (examples, not a list to copy): {reasons}

CUSTOMER BEHAVIOUR KNOWLEDGE (tagged by provenance): {behaviour}

Output ONLY JSON with these keys (the Situation contract):
{{"title": "...", "customer_reason_for_call": "...",
 "customer": {{"persona": "...", "trust": "level + reason", "objectives": [{{"id": "O1", "text": "...", "priority": "must|want|nice", "flexible": true}}],
   "beliefs": [{{"text": "...", "true_in_world": true|false|null, "source": "..."}}], "history": ["..."], "knows": ["..."],
   "does_not_know": ["..."], "constraints": ["..."], "preferences": ["..."], "decision_rules": ["..."],
   "intentions": [{{"id": "<given id>", "what": "...", "why": "...", "when": "..."}}]}},
 "grounding_exceptions": [],
 "speech_profile": {{"register": "...", "verbosity": "...", "disclosure": "...", "interruptions": "..."}},
 "channel": {{"noise": "none|intermittent|persistent", "line_quality": "good|weak", "background": "...", "device": "..."}},
 "legitimate_outcomes": [{{"outcome": "<one of the end states>", "when": "..."}}],
 "world_events": [],
 "recipient": {{"answered_by": "intended|third_party", "relation": "<if third_party>", "authorised": false, "identity_established": false}},
 "assumptions": ["..."]}}
For an OUTBOUND call, "recipient" says who actually picks up: usually the intended customer; sometimes, when the
circumstances make it natural (shared family phone, the customer is driving and a family member answers), someone else, in
which case "customer" describes THAT person (their own life and reasons, what they know about the account holder's
matter). identity_established is true only if this call continues something the customer already confirmed on this number
(e.g. a callback they requested). For inbound calls omit "recipient"."""


def _domain_brief(sd) -> dict[str, Any]:
    from zen.registries.domain import load_catalog
    names = {x.id: x.name for u in load_catalog("automotive").use_cases for x in u.scenarios}
    return {"archetype": f"{sd.id}: {sd.title}", "objective": sd.customer_objective,
            "policies": [p.text for p in sd.policies], "tools": sd.tools, "terminal": sd.terminal_states,
            "state": json.dumps(sd.initial_state, ensure_ascii=False)[:3500], "catalog": [f"{c}: {names.get(c, '')}" for c in sd.catalog_scenarios],
            "conditions": json.dumps(sd.condition_space.model_dump(), ensure_ascii=False)[:1500], "reasons": sd.customer_reasons}


def _rubrics() -> set[str]:
    from zen.paths import PROMPTS
    return set((yaml.safe_load((PROMPTS.parent / "registries/evaluation/subaxis_rubrics/active_draft.yaml").read_text()) or {}).get("rubrics") or {})


def circumstances_for(sub_axes: list[str]) -> tuple[str, dict[str, Any]]:
    """Evaluation-aware steering WITHOUT exposing targets: target sub-axes -> their opportunity-contract levers ->
    the causal-realization tendency of each lever (a circumstance of the person/line, never a behaviour script).
    Returns the prompt block and the hidden intent record. Sub-axes without levers are reported as retrospective-only."""
    from zen.evaluation.contracts import contracts, levers
    causal = yaml.safe_load((__import__("zen.paths", fromlist=["PROMPTS"]).PROMPTS.parent / "registries/knowledge/causal_realization.yaml").read_text())["circumstances"]
    lev, no_lever, unsupported = {}, [], []
    for sa in sub_axes:
        st = (contracts().get(sa) or {}).get("status", "missing")
        if st == "missing" and sa in _rubrics():
            no_lever.append(sa); continue          # rubric exists, no opportunity contract: retrospective discovery only
        if not st.startswith("supported"):
            unsupported.append(sa); continue
        ls = [l for l in levers(sa) if l in causal]
        if not ls:
            no_lever.append(sa)
        for l in ls:
            lev[l] = causal[l]["tendency"]
    intent = {"target_sub_axes": sub_axes, "levers": sorted(lev), "retrospective_only": no_lever, "unsupported": unsupported,
              "note": "planner steering only; coverage is awarded solely by retrospective discovery + mutation qualification"}
    if not lev:
        return "", intent
    block = ("Circumstances of this person and this call (let them shape who the caller is and how the call goes; they are "
             "tendencies, not things that must happen, and must not be written as instructions to anyone):\n"
             + "\n".join(f"- {t}" for t in lev.values()) + "\n")
    return block, intent


async def synthesize(archetype: str, language: str, n: int, client, seed: int = 0,
                     target_sub_axes: list[str] | None = None, persona: dict | None = None) -> list[dict[str, Any]]:
    from zen.generation.generator import extract_json
    from zen.generation.knowledge import load as behaviour
    from zen.providers.base import LLMRequest
    from zen.registries.domain import load_scenarios
    from zen.schemas.checkpoint import Message
    from zen.simulation.situation import Situation, validate
    sd = load_scenarios("automotive")[archetype]
    rng = random.Random(f"{archetype}|{seed}")
    beh = {g: [f"{p['text']} [{p['provenance']}]" for p in ps] for g, ps in behaviour()["principles"].items()
           if g in ("customer_behaviour", "progression", "intent_and_authorization", "emotion", "business_interaction")}
    from zen.simulation import opportunity_design as OD
    from zen.simulation.situation import select_branch
    designs, infeasible = OD.designs_for(target_sub_axes or [], sd, sd.direction)
    designed = {d["sub_axis"] for d in designs}
    # sub-axes with a causally sufficient design use it; the rest keep the old lever steering (reported as such)
    circ, intent = circumstances_for([x for x in (target_sub_axes or []) if x not in designed])
    intent = {**intent, "design_version": OD.VERSION, "designs": [d["id"] for d in designs], "designs_infeasible": infeasible}
    circ = OD.synthesis_block(designs) + circ
    out = []
    for i in range(n):
        drivers = rng.sample([x for x in DRIVERS if not persona or persona["third_party_decision"] or x != "a third person who must agree"], 2)
        branch = select_branch(sd, rng)
        fixed = (f"THE CUSTOMER'S ACTUAL PROBLEM (fixed by the business design; build the whole situation around it, and only "
                 f"outcomes consistent with it): {branch['description']}\n" if branch else "")
        # grounding/1: the situation author sees the ACTUAL world this situation will run in (filled, canonical), not the
        # template with {customer_name}-style placeholders that made authors invent names and identifiers
        from zen.generation.world import build_world
        from zen.schemas.config import ScenarioConfig
        _w = build_world(ScenarioConfig(domain="automotive", scenario_id=archetype, language=language, seed=500 + i,
                                        config_id=f"SYNTH-{archetype}-{seed}-{i}", family_id="synth", **({"customer": {"name": persona["name"], **({"region": persona["region"]} if persona.get("region") else {})}} if persona else {})))
        _st = _w.initial_state
        _cid = next(iter(_st.get("customers") or {"": {}}))
        _acct = {"account_holder": (_st.get("customers") or {}).get(_cid, {}).get("name"), "customer_id": _cid,
                 "vehicles": {k: (v or {}).get("model") for k, v in (_st.get("vehicles") or {}).items() if isinstance(v, dict)},
                 **{c: list(v) for c, v in _st.items() if c in ("bookings", "job_cards", "complaints", "appointments", "bills") and isinstance(v, dict)}}
        fixed += ("THE ACCOUNT IN THE BUSINESS SYSTEM (canonical; this situation runs against exactly this world): "
                  + json.dumps(_acct, ensure_ascii=False) + "\nThe customer (when they are the intended person) IS this account holder: "
                  "use this name, and when they know an identifier or their vehicle, it is exactly one of these. If the situation is "
                  "MEANT to depart from the records (they misremember a reference, someone else answers, a record is genuinely "
                  "missing, or they do not have a reference at hand), declare it in \"grounding_exceptions\": "
                  "[{\"kind\": \"wrong_identifier|unauthorized_recipient|failed_lookup|unknown_to_customer\", \"identifier\": \"...\", "
                  "\"reason\": \"...\"}]. Undeclared departures make the situation invalid.\n")

        if persona:
            from zen.simulation.persona import block as persona_block
            fixed += persona_block(persona)
        fixed += v2_contract_block(sd)
        import os as _os
        if _os.environ.get("ZEN_END_STATE", "0") == "1":
            from zen.evaluation.end_state import _mutating
            fixed += ("END STATES: every legitimate outcome in your JSON must be exactly one of: " + ", ".join(sd.terminal_states) + ". Never use the outcome names of the business "
                      "contract below. Also add one more key INSIDE the same single JSON object, \"expected_end_state\": a list of "
                      "{\"outcome\": \"<one of those end states>\", \"committed\": [], \"forbidden\": [], \"args\": {}} with one entry per way a CORRECT agent can end this call. "
                      "committed and forbidden hold only these exact names, no prose: " + ", ".join(sorted(_mutating("automotive", list(sd.tools)))) +
                      ". args maps a committed name to parameter values fixed by the records or the customer's facts (or {}). It is never shown to either speaker.\n")
        body = PROMPT.format(circumstances=circ, fixed=fixed, drivers="; ".join(drivers), language=language,
                             behaviour=json.dumps(beh, ensure_ascii=False)[:5000], **_domain_brief(sd))
        r = await client.complete(LLMRequest(system="Output only JSON.", stage="situation_synthesis", max_tokens=16000,
                                             messages=[Message(role="user", content=body)], metadata={"ref": f"SYN-{archetype}-{i}"}))
        rec: dict[str, Any] = {"archetype": archetype, "drivers": drivers, "intent": intent, "raw": r.text, "model": r.model}
        try:
            d = extract_json(r.text)
            sid = "SYN-" + hashlib.sha256(f"{archetype}|{seed}|{i}".encode()).hexdigest()[:8].upper()
            d, dprobs = OD.compile_designs(d, designs)
            if _os.environ.get("ZEN_END_STATE", "0") == "1":
                from zen.evaluation.end_state import validate_expected
                es = d.pop("expected_end_state", None)
                bad = validate_expected(es, list(sd.tools), {x.get("outcome") for x in d.get("legitimate_outcomes") or []})
                intent = {**intent, **({"expected_end_state_rejected": bad[:5]} if bad else {"expected_end_state": es})}      # rejected -> the derived state is used, labelled as derived
            d["composition_branch"] = branch or {}
            d["catalog_provenance"] = catalog_provenance(sd, d)
            d["sandbox_semantics"] = 2                       # grounding/1 contract: canonical lookups + preflight
            sit = Situation.model_validate({**d, "id": sid, "status": "draft", "archetype": archetype, "language": language,
                                            "seed": 500 + i, "generation_intent": {**intent, **({"persona": persona} if persona else {})}, **({"config": {"customer": {"name": persona["name"], **({"region": persona["region"]} if persona.get("region") else {})}}} if persona else {}), "provenance": {"customer": "assumed", "legitimate_outcomes": "derived",
                                                                             "channel": "assumed", "speech_profile": "assumed", "synthesis": "assumed"},
                                            "assumptions": (d.get("assumptions") or []) + ["SYNTHESIZED by model from the domain design; validator-checked only; not domain-team approved"]})
            sit = compile_levers(sit, intent, sd)
            rec["situation"] = sit.model_dump(); rec["problems"] = validate(sit) + dprobs
        except Exception as e:  # noqa: BLE001  kept as an invalid proposal
            rec["problems"] = [f"{type(e).__name__}: {e}"[:300]]
        out.append(rec)
    return out


REUSE_CAP = 8


def situation_fingerprint(archetype: str, language: str, target_sub_axes: list[str] | None) -> str:
    """Cache identity: same package definition, language, targets and prompt -> the same situation may be reused."""
    from zen.registries.domain import load_scenarios
    sd = load_scenarios("automotive")[archetype]
    return hashlib.sha256(json.dumps([archetype, language, sorted(target_sub_axes or []), sd.model_dump(mode="json"), PROMPT], sort_keys=True,
                                     ensure_ascii=False, default=str).encode()).hexdigest()[:16]


async def synthesize_one(archetype: str, language: str, client, cache_dir: Path, seed: int = 0, target_sub_axes: list[str] | None = None,
                         retry_rejected: bool = True, persona: dict | None = None) -> dict[str, Any]:
    """situation-reuse/1 (2026-11-24): ONE proposal; a second only if the first is invalid. A valid situation is cached by
    fingerprint and reused at most REUSE_CAP times with a new engine seed (so draws, channel and speech vary). Reused calls
    share situation_id/family: they are DEPENDENT and must be counted and split as one family."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    f = cache_dir / f"{situation_fingerprint(archetype, language, target_sub_axes)}{hashlib.sha256(json.dumps(persona, sort_keys=True).encode()).hexdigest()[:8] if persona else ''}.json"
    if f.exists():
        c = json.loads(f.read_text())
        if c["uses"] < REUSE_CAP:
            c["uses"] += 1; f.write_text(json.dumps(c, ensure_ascii=False, default=str))
            return {**c["record"], "reused": True, "use": c["uses"], "engine_seed": c["record"]["situation"]["seed"] + 1000 * (c["uses"] - 1)}
    tries = []
    for k in range(2 if retry_rejected else 1):
        r = (await synthesize(archetype, language, 1, client, seed=seed + k, target_sub_axes=target_sub_axes, **({"persona": persona} if persona else {})))[0]; tries.append(r)
        if r.get("situation") and not r["problems"]:
            f.write_text(json.dumps({"uses": 1, "record": r}, ensure_ascii=False, default=str))
            return {**r, "reused": False, "use": 1, "engine_seed": r["situation"]["seed"], "rejected_first": tries[:-1]}
    return {**tries[-1], "reused": False, "use": 0, "rejected_first": tries[:-1]}


V2_PKG = Path(__file__).resolve().parents[3] / "metadata_proposals/automotive_v2"


def v2_contract_block(sd) -> str:
    """Metadata v2 business contracts of the package's scenarios and composition, as AUTHOR context for the situation
    (what outcomes are legitimate, what needs a receipt, what must not be forced). Never shown to the agent or candidates.
    Absent package -> empty (the engine still runs on its own registries)."""
    try:
        S = {x["id"]: x for x in yaml.safe_load((V2_PKG / "catalog/scenarios.yaml").read_text())["scenarios"]}
        C = {x["id"]: x for x in yaml.safe_load((V2_PKG / "catalog/compositions.yaml").read_text())["active_compositions"]}
    except (OSError, KeyError, TypeError):
        return ""
    lines = []
    for sid in sd.catalog_scenarios:
        x = S.get(sid)
        if x:
            ec = x["execution_contract"]
            lines.append(f"- {sid} {x['original_source_title']}: {ec.get('requirements', '')} Legitimate outcomes: {', '.join(ec.get('outcomes', []))}.")
    c = C.get(sd.composite or "")
    if c:
        ec = c["execution_contract"]
        rule = ec.get("hard_rule") or ec.get("branch_rule") or ""
        lines.append(f"- Composition {c['id']}: {rule} Completion is never forced: the customer may decline, defer or redirect.")
    if not lines:
        return ""
    return ("BUSINESS CONTRACT (domain metadata v2; for designing a realistic situation, not a script): a business outcome "
            "exists only with its system receipt; a spoken note or promise is not a write.\n" + "\n".join(lines) + "\n")


def catalog_provenance(sd, d: dict, domain: str = "automotive") -> dict[str, Any]:
    """Which supplied catalogue items this situation is built from, and what the synthesis added."""
    from zen.registries.domain import load_catalog
    cat = load_catalog(domain)
    cs = list(sd.catalog_scenarios)
    tr = [{"from": a, "to": b, "reason": next((t.reason for t in cat.transitions if t.from_scenario == a and t.to_scenario == b), None),
           "in_catalogue": any(t.from_scenario == a and t.to_scenario == b for t in cat.transitions)} for a, b in zip(cs, cs[1:])]
    ext = ["customer life (persona, reason, history, beliefs, constraints)"]
    if d.get("state_overrides"):
        ext.append(f"state overrides: {sorted(d['state_overrides'])}")
    if d.get("world_events"):
        ext.append(f"world events: {[e.get('id') for e in d['world_events']]}")
    if (d.get("customer") or {}).get("intentions"):
        ext.append("customer intentions (opportunity designs)")
    import hashlib as _h
    v2 = {}
    try:
        v2 = {"metadata_version": yaml.safe_load((V2_PKG / "MANIFEST.yaml").read_text()).get("version")}
    except (OSError, AttributeError):
        pass
    return {**v2, "catalogue_version": "automotive-catalog/" + load_catalog(domain).version if hasattr(load_catalog(domain), "version") else None,
            "path_variant": (d.get("composition_branch") or {}).get("problem") or "default",
            "session_scope": "same_session", "linked_previous_session_id": None,
            "role_policy_version": _h.sha256(json.dumps([p.model_dump() for p in sd.policies], sort_keys=True).encode()).hexdigest()[:12],
            "catalog_scenarios": cs, "composite": sd.composite, "transitions": tr, "single_workflow": len(cs) == 1,
            "source": "grounded_composition" if sd.grounding else "hand_written_archetype", "package": sd.id,
            "synthesized_extensions": ext}


def diversity(sits: list[dict[str, Any]]) -> dict[str, Any]:
    """Pairwise token-Jaccard of objectives+beliefs+constraints (lower = more distinct). Deterministic, coarse."""
    def bag(s):
        c = s["customer"]; txt = " ".join([o["text"] for o in c["objectives"]] + [b["text"] for b in c["beliefs"]] + c["constraints"])
        return {w for w in txt.lower().split() if len(w) > 3}
    bags = [bag(s) for s in sits]; pairs = []
    for i in range(len(bags)):
        for j in range(i + 1, len(bags)):
            u = bags[i] | bags[j]
            pairs.append(len(bags[i] & bags[j]) / len(u) if u else 0)
    return {"pairs": len(pairs), "mean_jaccard": round(sum(pairs) / len(pairs), 3) if pairs else None,
            "max_jaccard": round(max(pairs), 3) if pairs else None,
            "distinct_outcome_sets": len({tuple(sorted(o["outcome"] for o in s["legitimate_outcomes"])) for s in sits})}


def plan_synthesis(qualified: dict[tuple[str, str], int], targets: dict[str, int], language: str, *, max_situations: int,
                   seed: int = 0) -> list[dict[str, Any]]:
    """Adaptive coverage (dry run, no model calls): actual QUALIFIED counts per (sub_axis, language) vs targets ->
    deficit rows -> the existing coverage planner (zen.coverage.engine.plan_gaps: greedy, diminishing returns,
    scenario eligibility from registry opportunity hints) -> archetype + target sub-axes + lever circumstances."""
    from zen.coverage.engine import plan_gaps
    rows = [{"sub_axis_id": sa, "language": language, "status": "deficit" if qualified.get((sa, language), 0) < t else "met",
             "deficit": max(0, t - qualified.get((sa, language), 0)), "manifestations_seen": []} for sa, t in targets.items()]
    plan = []
    for cfg in plan_gaps(rows, seed=seed, max_configs=max_situations):
        subs = sorted({v.split(".V")[0] if ".V" in v else v for v in (cfg.target_variants or []) if v.count(".") == 1})
        _, intent = circumstances_for(subs)
        plan.append({"archetype": cfg.scenario_id, "language": cfg.language, "target_sub_axes": subs,
                     "levers": intent["levers"], "retrospective_only": intent["retrospective_only"], "unsupported": intent["unsupported"]})
    return plan


def fault_mode() -> str:
    from zen.simulation.situation import fault_mode as f
    return f()


def compile_levers(sit, intent: dict[str, Any], sd):
    """Lever -> mechanism (2026-11-20). Prompt tendencies alone did not realise runtime phenomena (Q1: no backend fault
    ever occurred). Backend levers become a DETERMINISTIC scheduled sandbox fault on a mutating archetype tool (the agent
    still decides whether to call it; nothing is scripted). Channel levers are realised by recognition/2 in the runtime."""
    from zen.registries.domain import load_tools
    from zen.simulation.situation import WorldEvent
    lev = set(intent.get("levers") or [])
    causal = yaml.safe_load((__import__("zen.paths", fromlist=["PROMPTS"]).PROMPTS.parent / "registries/knowledge/causal_realization.yaml").read_text())["circumstances"]
    if any((causal.get(l) or {}).get("population") == "diagnostic" for l in lev):
        sit = sit.model_copy(update={"population": "diagnostic"})
    if not lev & {"backend.error", "backend.slow"} or any(e.effect.get("kind") == "sandbox_fault" for e in sit.world_events):
        return sit
    tools = load_tools(sit.domain)
    mut = [t for t in sd.tools if getattr(tools.get(t), "mutating", False)] or list(sd.tools)
    if not mut:
        return sit
    rng = random.Random(sit.id)
    if fault_mode() == "expected":
        from zen.simulation.situation import expected_fault_tools
        exp = expected_fault_tools(sd.id, sit.domain)
        mut = [t for t in mut if t in exp] or [t for t in sd.tools if t in exp]
        if not mut:
            raise ValueError(f"planned backend fault, but no tool is on the expected flow of {sd.id}")
    tool = rng.choice(mut)
    ftype = "timeout_before_commit" if "backend.error" in lev else "timeout_after_commit"
    ev = WorldEvent(id="WE-BACKEND-LEVER", description=f"backend {ftype} on the next {tool} call (compiled from planner lever)",
                    precondition={}, effect={"kind": "sandbox_fault", "tool": tool, "type": ftype}, schedule="deterministic")
    return sit.model_copy(update={"world_events": list(sit.world_events) + [ev], "population": "diagnostic"})
