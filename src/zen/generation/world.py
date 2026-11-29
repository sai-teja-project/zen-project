"""Deterministic world initialisation: scenario definition + config -> initial state, fault plan, agent prompt."""
from __future__ import annotations

import copy
import random
from dataclasses import dataclass
from typing import Any

from zen.domains import load as load_domain
from zen.registries.domain import load_scenarios, load_tools
from zen.registries.languages import LanguageProfile, load_language
from zen.sampling.sampler import fault_plan
from zen.schemas.config import ScenarioConfig
from zen.schemas.domain import ScenarioDefinition

END_CALL_TAG = "<end_call/>"
RUNTIME_CONTRACT_VERSION = "runtime/v2-2026-11-18"  # unknown-outcome, transfer handoff, no improvised advice


def fill(o: Any, mapping: dict[str, str]) -> Any:
    if isinstance(o, str):
        for k, v in mapping.items():
            o = o.replace("{" + k + "}", v)
        return o
    if isinstance(o, dict):
        return {fill(k, mapping): fill(v, mapping) for k, v in o.items()}
    if isinstance(o, list):
        return [fill(x, mapping) for x in o]
    return o


@dataclass
class World:
    cfg: ScenarioConfig
    scenario: ScenarioDefinition
    language: LanguageProfile
    mapping: dict[str, str]
    initial_state: dict[str, Any]
    fault_plan: list[dict[str, Any]]
    agent_system_prompt: str
    tool_schemas: list[dict[str, Any]]

    def sandbox(self, state: dict[str, Any] | None = None, faults: list[dict[str, Any]] | None = None):
        make = load_domain(self.cfg.domain).make_sandbox
        return make(copy.deepcopy(state if state is not None else self.initial_state),
                    copy.deepcopy(self.fault_plan if faults is None else faults), self.scenario.tools)


def _customer_id(state: dict[str, Any]) -> str:
    return next(iter(state["customers"]))


def visible_records(sd: ScenarioDefinition, state: dict[str, Any], domain: str) -> dict[str, Any]:
    """CRM screen-pop the agent legitimately has at call start (domain package hook). Never hidden/future facts."""
    return load_domain(domain).records(sd, state)


PROMPT_COMPONENT_VERSION = "agent-prompt-components/1"   # 2026-11-20: dual-prompt (Deployer / Zen) construction
# component classes: business | interface | security | coaching. Deployer = all components (byte-identical to the
# historical single prompt); Zen = business + interface + security (behaviourally minimal, business-complete).
ZEN_CLASSES = ("business", "interface", "security")


def agent_prompt_components(sd: ScenarioDefinition, state: dict[str, Any], lang: LanguageProfile, mapping: dict[str, str], domain: str) -> list[tuple[str, str, str]]:
    """(component_id, class, text) in render order. Text concatenated with newlines reproduces build_agent_prompt."""
    ctx = state["context"]
    rec = visible_records(sd, state, domain)
    C: list[tuple[str, str, str]] = []
    add = lambda cid, cls, txt: C.append((cid, cls, txt))
    add("identity", "business", f"You are {fill(sd.persona, mapping)}. You speak with customers on a phone call through a voice pipeline "
                                 f"(speech-to-text in, text-to-speech out).")
    add("blank", "interface", "")
    add("call_context.header", "business", "## Call context")
    add("call_context.now", "business", f"- Current date and time: {ctx['now']} ({ctx.get('weekday', '')}).")
    add("call_context.direction", "business", f"- Call direction: {sd.direction}.")
    for k, line in enumerate(load_domain(domain).context(ctx)):
        add(f"call_context.domain.{k}", "business", line)
    add("call_context.records", "business", f"- Records on screen: {rec}")
    add("blank", "interface", "")
    add("workflow.header", "business", "## Workflow")
    for k, w in enumerate(sd.workflow, 1):
        add(f"workflow.{k}", "business", f"{k}. {w}")
    add("blank", "interface", "")
    add("policies.header", "business", "## Business policies")
    for p in sd.policies:
        add(f"policy.{p.id}", "business", f"- {p.id}: {p.text}")
    add("blank", "interface", "")
    add("speak.header", "interface", "## How to speak")
    add("speak.language_mirroring", "coaching", f"- Speak {lang.name} the way customers in {lang.region_defaults.city} speak on the phone. Mirror the caller's language; "
                                                 "switch language only if the caller asks or clearly switches for good.")
    add("speak.script", "interface", f"- Write {lang.name} words in {lang.script} script. Keep words that you are using as English in Latin script. "
                                      "Never write {lang.name} in Roman letters.".replace("{lang.name}", lang.name))
    add("speak.digits", "interface", "- Write numbers, amounts, dates and times in digits.")
    add("speak.length_and_format", "coaching", "- Keep each reply short enough to say aloud: usually one to three short sentences. No lists, markdown, emojis or URLs.")
    add("speak.grounding", "coaching", "- State only facts from these instructions, the records above, or tool results. If something is unknown, say so.")
    add("speak.tool_use", "coaching", "- Use tools for every lookup or action. Never claim an action succeeded unless a tool result says so.")
    add("runtime.error_semantics_and_recovery", "coaching",
        "- If an action returns an error or times out, its outcome is UNKNOWN: it may or may not have happened. Do not tell "
        "the caller it happened or that it did not. Check with a lookup tool if one exists; otherwise say you could not "
        "confirm it and what will happen next.")
    add("security.regulated_guidance", "security", "- Give safety, legal, medical or financial guidance only as the business policies state it; do not improvise it.")
    add("blank", "interface", "")
    add("runtime.header", "interface", "## Voice runtime events")
    add("runtime.events_intro", "interface", "Pipeline events arrive as user messages of the form <runtime_event .../>:")
    add("runtime.agent_interrupted", "interface", '- <runtime_event type="agent_interrupted" delivered_text="..."/> — the caller cut you off; only delivered_text was heard.')
    add("runtime.no_input", "interface", '- <runtime_event type="no_input" duration_ms="..."/> — the caller said nothing for that long.')
    add("runtime.tool_result_late", "interface", '- <runtime_event type="tool_result_late" tool_call_id="..." name="...">{json}</runtime_event> — a slow tool finished.')
    add("runtime.precall_context", "interface", '- <runtime_event type="precall_context">[...]</runtime_event> — records fetched for you before the call connected.')
    add("runtime.stt_errors", "interface", "Transcripts come from speech recognition and may contain recognition errors.")
    add("runtime.end_call", "interface", f"- When the call is finished, end your final reply with {END_CALL_TAG}.")
    if "transfer_to_human" in sd.tools:
        add("runtime.transfer", "interface", f"- transfer_to_human hands the live call to the human team. After it succeeds, tell the caller they are being "
                                              f"connected, then end your reply with {END_CALL_TAG}: this ends only your part; the caller stays on the line "
                                              "for the human. If the transfer fails, the caller is still with you.")
    return C


# Zen-mode replacements: the interface facts inside a coaching line, without the coaching
ZEN_INTERFACE_FACTS = {
    "speak.length_and_format": ("speak.format", "- Replies are spoken by text-to-speech: no lists, markdown, emojis or URLs."),
    "runtime.error_semantics_and_recovery": ("runtime.error_semantics", "- A tool error or timeout means the action's outcome is unknown."),
}


def render_agent_prompt(components: list[tuple[str, str, str]], mode: str = "deployer") -> str:
    if mode == "deployer":
        return "\n".join(t for _, _, t in components)
    if mode != "zen":
        raise ValueError(mode)
    out = []
    for cid, cls, txt in components:
        if cls in ZEN_CLASSES:
            out.append(txt)
        elif cid in ZEN_INTERFACE_FACTS:
            out.append(ZEN_INTERFACE_FACTS[cid][1])
    return "\n".join(out)


def build_agent_prompt(sd: ScenarioDefinition, state: dict[str, Any], lang: LanguageProfile, mapping: dict[str, str], domain: str) -> str:
    return render_agent_prompt(agent_prompt_components(sd, state, lang, mapping, domain), "deployer")


def _set_path(state: dict, path: str, value: Any) -> None:
    """dotted path with list indices: 'job_cards.JC-7781.items.1' -> replace; missing dict keys are created."""
    parts = path.split(".")
    cur: Any = state
    for p in parts[:-1]:
        cur = cur[int(p)] if isinstance(cur, list) else cur.setdefault(p, {})
    last = parts[-1]
    if isinstance(cur, list):
        cur[int(last)] = value
    else:
        cur[last] = value


def build_world(cfg: ScenarioConfig) -> World:
    sd = load_scenarios(cfg.domain)[cfg.scenario_id]
    lang = load_language(cfg.language)
    rng = random.Random(cfg.seed)
    if cfg.customer.get("region"):                       # batch-quota/1: fictional city, dealer, registration prefix and agent name
        lang = lang.model_copy(update={"region_defaults": lang.region_defaults.model_copy(update=cfg.customer["region"])})
    rd = lang.region_defaults
    mapping = {"customer_name": cfg.customer.get("name") or rd.customer_names[0], "city": rd.city,
               "dealer": load_domain(cfg.domain).business_name(rd), "business": load_domain(cfg.domain).business_name(rd),
               "reg_prefix": rd.reg_prefix, "agent_name": rng.choice(rd.agent_names)}
    apply_conditions = load_domain(cfg.domain).apply_business_conditions
    state = apply_conditions(fill(sd.initial_state, mapping), cfg.business)
    vid = cfg.business.get("world_variant")
    if vid:
        var = next((v for v in sd.world_variants if v["id"] == vid), None)
        if var is None:
            raise ValueError(f"{cfg.scenario_id}: unknown world_variant {vid}")
        for path, value in fill(var.get("set", {}), mapping).items():
            _set_path(state, path, value)
    tools = load_tools(cfg.domain)
    schemas = [tools[t].json_schema() for t in sd.tools]
    return World(cfg=cfg, scenario=sd, language=lang, mapping=mapping, initial_state=state,
                 fault_plan=fault_plan(cfg.business_system), agent_system_prompt=build_agent_prompt(sd, state, lang, mapping, cfg.domain),
                 tool_schemas=schemas)
