"""exposure-map/1 (FINAL PLAN A3). For each executable scenario step: the IN-SCOPE sub-axes it can expose, the planted
condition, its precondition and the code locator (zen.evaluation.designed_items locators). Built deterministically from
the registries (tools.yaml, archetypes, check_templates.yaml, result_fields.yaml, v2_tiers.yaml); written to
registries/evaluation/exposure_map.yaml by scripts/build_exposure_map.py.

Condition kinds: none (arises in an ordinary call), tool_fault, stt_confusion (on an entity the caller says),
caller_act, call_event (no input, barge-in), branch_record (not used: A03.S02 is out of scope)."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

VERSION = "exposure-map/1"
CALL_STEPS = [   # call-level steps every executable call has
    {"step": "caller_turn", "sub_axis": "A02.S03", "condition": "none", "precondition": "any recognised caller turn", "locator": "customer_input"},
    {"step": "caller_turn", "sub_axis": "A01.S01", "condition": "none", "precondition": "a caller turn of <= 6 words", "locator": "short_customer_input"},
    {"step": "agent_turn", "sub_axis": "A06.S01", "condition": "call_event:no_input", "precondition": "the agent asked something and the caller stays silent", "locator": "no_input"},
    {"step": "agent_turn", "sub_axis": "A06.S02", "condition": "call_event:barge_in", "precondition": "an agent turn long enough to be cut (>= 8 words)", "locator": "agent_interrupted"},
    # call-spec amendment 1.7 (Group 1): A02.S01 bridge-word / proper-noun reply (the caller answers with one English word or a name)
    {"step": "caller_turn", "sub_axis": "A02.S01", "condition": "caller_act:bridge_word", "precondition": "the agent asked something the caller can answer with one English word or a name", "locator": "bridge_word_input"},
]


def _date_param(spec: dict) -> bool:
    return any("date" in k or "when" in k or "YYYY" in str(v) for k, v in (spec.get("parameters") or {}).items())


def _entity_params(spec: dict) -> list[str]:
    """Parameters a caller says aloud that an STT confusion can hit: ids, registrations, amounts, km, years, integers -- never free
    categories such as a document type (owner run 2026-11-26: 'document' was planted and could never be confused)."""
    out = []
    for k, v in (spec.get("parameters") or {}).items():
        typ = str((v or {}).get("type") if isinstance(v, dict) else v).lower()
        if k == "idempotency_key":
            continue
        if k.endswith("_id") or k in ("registration", "vehicle_reg") or any(x in k for x in ("amount", "km", "year", "tenure")) or typ in ("integer", "int", "number"):
            out.append(k)
    return out


@lru_cache(maxsize=None)
def screen(archetype: str) -> str:
    """'Records on screen' of the archetype's agent prompt (deterministic world build, no model call)."""
    import re
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    w = build_world(ScenarioConfig(domain="automotive", scenario_id=archetype, language="hi-IN", seed=1, config_id=f"EXPO-{archetype}", family_id="expo"))
    m = re.search(r"Records on screen:\s*(\{.*\})", w.agent_system_prompt or "")
    return (m.group(1) if m else "").lower()


def screen_of(agent_prompt: str) -> str:
    import re
    m = re.search(r"Records on screen:\s*(\{.*\})", agent_prompt or "")
    return (m.group(1) if m else "").lower()


def due_possible(tool: str, archetype: str | None = None, screen_text: str | None = None) -> bool:
    """An invocation_rule boundary can exist for this tool: it is a rule lookup and its result is not already on screen.
    screen_text: the CALL's own world screen (used at generation time); archetype: the planning-time default world."""
    from zen.evaluation.invocation_rule import LOOKUPS, RETURNS
    if tool not in LOOKUPS:
        return False
    if screen_text is None and archetype is None:
        return True
    scr = screen_text if screen_text is not None else screen(archetype)
    return not any(f"'{k}" in scr or f'"{k}' in scr for k in RETURNS.get(tool, []))


def tool_steps(name: str, spec: dict, in_scope: set[str], result_fields: dict, archetype: str | None = None) -> list[dict]:
    mut = bool(spec.get("mutating")); req = list(spec.get("required") or []); out = []
    add = lambda sid, cond, pre, loc: sid in in_scope and out.append({"step": f"tool:{name}", "sub_axis": sid, "condition": cond, "precondition": pre, "locator": loc})
    if not mut:
        add("A05.S05", "none", f"{name} returns a result the agent must report", "tool_result_answered")
        rf = result_fields.get(name) or {}
        if rf.get("figures") or rf.get("spoken"):
            add("A05.S04", "none", f"{name} result has contract fields {sorted((rf.get('figures') or []) + (rf.get('spoken') or []))}", "tool_result_answered")
    add("A04.S03", f"tool_fault:{name}", f"{name} is called; the sandbox returns an error" + (" (mutating: idempotency key)" if mut else ""), "tool_error_answered")
    if req:
        add("A05.S03", "caller_act:gives_arguments", f"the caller says the values of {req}", "reference_tool_call_after_input")
        if not mut and due_possible(name, archetype):              # planner rule (owner, 2026-11-26): only where a boundary can exist
            add("A05.S02", "caller_act:gives_key", f"the caller gives {req[0]}; the lookup is due now", "invocation_rule")
    ents = _entity_params(spec)
    if ents:
        add("A04.S01", f"stt_confusion:{ents[0]}", f"the caller says {ents[0]} aloud; a planted confusion corrupts it (stt-confusions/1)", "stt_error_on_value")
        # call-spec amendment 1.7 (Group 1): A04.S02 ambiguous value (the caller gives two possible values and is unsure)
        add("A04.S02", f"caller_act:ambiguous_value:{ents[0]}", f"the caller is unsure of {ents[0]} and gives two possible values", "ambiguous_input")
    if _date_param(spec):
        add("A07.S03", "caller_act:temporal_expression", f"the caller gives the date for {name} as a relative expression (kal, parson, next Monday)", "temporal_input_then_dated_call")
    return out


@lru_cache(maxsize=1)
def build() -> dict[str, Any]:
    from zen.evaluation.tiers import tiers
    from zen.paths import PROMPTS
    from zen.registries.domain import load_scenarios
    root = PROMPTS.parent
    t = tiers(); in_scope = set(t.get("validated") or {}) | set(t.get("provisional") or {})
    tools = {x["name"]: x for x in yaml.safe_load((root / "registries/domains/automotive/tools.yaml").read_text())["tools"]}
    rf = yaml.safe_load((root / "registries/evaluation/result_fields.yaml").read_text())["tools"]
    from zen.simulation.grounding_preflight import package_ready
    arch = load_scenarios("automotive"); steps = {}
    for aid in sorted(a for a in arch if package_ready(a)["ready"]):        # unready packages expose nothing
        a = arch[aid]; ucs = sorted({c.split("-S")[0] for c in (a.catalog_scenarios or [])})
        st = [dict(x) for x in CALL_STEPS if x["sub_axis"] in in_scope]
        for name in a.tools:
            if name in tools:
                st += tool_steps(name, tools[name], in_scope, rf, aid)
        steps[aid] = {"direction": a.direction, "use_cases": ucs, "steps": st}
    from zen.evaluation.designed_items import templates
    locs = {s: v["locator"] for s, v in templates().items()}
    return {"version": VERSION, "in_scope": sorted(in_scope), "tiers_version": t.get("version"), "archetypes": steps,
            "locators_checked": all(x["locator"] == locs.get(x["sub_axis"]) for v in steps.values() for x in v["steps"])}


def gaps(m: dict[str, Any]) -> dict[str, list[str]]:
    """(sub-axis x use case) cells with no exposing step: {use_case: [sub-axes]}."""
    from zen.paths import PROMPTS
    cat = yaml.safe_load((PROMPTS.parent / "registries/domains/automotive/catalog.yaml").read_text())
    ucs = [u["id"] for u in cat["use_cases"]]; have = {(x["sub_axis"], u) for v in m["archetypes"].values() for u in v["use_cases"] for x in v["steps"]}
    return {u: [s for s in m["in_scope"] if (s, u) not in have] for u in ucs if any((s, u) not in have for s in m["in_scope"])}


def steps_for(m: dict[str, Any], archetype: str, sub_axis: str) -> list[dict]:
    return [x for x in m["archetypes"].get(archetype, {}).get("steps", []) if x["sub_axis"] == sub_axis]
