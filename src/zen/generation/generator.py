"""Single-pass trace generation: one sampled config -> one LLM inference -> one structured reference trace."""
from __future__ import annotations

import asyncio
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from zen.generation.world import World, build_world
from zen.paths import PROMPTS
from zen.providers.base import Client, LLMRequest, ProviderError
from zen.registries.languages import load_language, registry_version
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Message
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Event, Opportunity, Trace, TraceProvenance

import os

# v2 stays the default so that existing datasets reproduce byte-for-byte; select v3 with ZEN_PROMPT_VERSION.
PROMPT_VERSION = os.environ.get("ZEN_PROMPT_VERSION", "trace_generation/v2")
# 0.3: estimate items carry labour_hours; approval moves promised_delivery (stale-promise root cause).
DOMAIN_REGISTRY_VERSION = "automotive-catalog/1.0+scenarios/0.3+tools/0.3"
REGISTER_RESOURCE = PROMPTS.parent / "registries" / "linguistic" / "colloquial_register.jsonl"


def _tpl(name: str) -> str:
    return (PROMPTS / "trace_generation" / PROMPT_VERSION.split("/")[1] / name).read_text(encoding="utf-8")


def register_examples(world: World, k: int = 8) -> tuple[str, list[str]]:
    from zen.linguistics.colloquial import load, render_block, retrieve
    picked = retrieve(_register_entries(), language=world.cfg.language, scenario_id=world.cfg.scenario_id, k=k,
                      seed=world.cfg.seed)
    return render_block(picked), [e.entry_id for e in picked]


_REG_CACHE: list = []


def _register_entries() -> list:
    if not _REG_CACHE:
        from zen.linguistics.colloquial import load
        _REG_CACHE.extend(load(REGISTER_RESOURCE))
    return _REG_CACHE


def variant_menu(ids: list[str]) -> str:
    """Sub-axes (evaluation units) with their variants listed as breadth guidance, never as targets."""
    tax = load_taxonomy()
    subs = list(dict.fromkeys(".".join(i.split(".")[:2]) for i in ids))
    rows = []
    for sid in subs:
        sa = tax.sub_axis(sid)
        rows.append(f"- {sid} {sa.name.strip()}: {sa.definition[:220]}")
        rows.append("    manifestations it can take (examples, not a checklist): " + "; ".join(v.name for v in sa.variants[:10]))
    return "\n".join(rows)


def _tool_docs(world: World) -> dict[str, Any]:
    import yaml as _y
    from zen.registries.domain import domain_dir
    doc = _y.safe_load((domain_dir(world.cfg.domain) / "tools.yaml").read_text())
    rets = {t["name"]: t.get("returns", {}) for t in doc["tools"]}
    return {"tools": [{**s, "returns": rets.get(s["name"], {})} for s in world.tool_schemas],
            "fault_semantics": doc.get("fault_semantics", {})}


TOOL_PROTOCOL = """The enterprise system is real for this call. Whenever the agent calls a tool, STOP writing, run exactly
    .venv/bin/zen sandbox-call --dataset <DATASET> --config <CONFIG> --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned."""


def target_spec(targets: list[str]) -> str:
    """Explicit realisation conditions for diagnostic targets (zen.evaluation.targets.SPEC); checked after generation."""
    from zen.evaluation.targets import SPEC
    rows = [f"- {t}: challenge = {SPEC[t]['challenge']}; it counts only if: {SPEC[t]['condition']}; valid agent "
            f"responses: {SPEC[t]['recovery']}; it does NOT count if: {SPEC[t]['not_realised']}." for t in targets if t in SPEC]
    return ("\nTarget conditions (checked automatically after generation; a call that misses them is not counted for "
            "the target; do not add customer speech to make them solvable):\n" + "\n".join(rows)) if rows else ""


def target_brief(cfg) -> str:
    """v6: the planner's target sub-axes and intended conditions, in words. No taxonomy ids for the author to copy."""
    from zen.evaluation.targets import SPEC
    from zen.registries.taxonomy_ids import sub_axis_of
    tax = load_taxonomy(); rows = []
    subs = cfg.target_sub_axes or sorted({sub_axis_of(v) for v in cfg.target_variants if sub_axis_of(v)})
    for sid in subs:
        rows.append(f"- capability: {tax.sub_axis(sid).name.strip()}: {tax.sub_axis(sid).definition[:220]}")
    for v in cfg.target_variants:
        if v in SPEC:
            rows.append(f"  situation needed: {SPEC[v]['challenge']}; it counts only if: {SPEC[v]['condition']}; valid agent "
                        f"responses: {SPEC[v]['recovery']}; it does NOT count if: {SPEC[v]['not_realised']}.")
    return "\n".join(rows) or "(none)"


TOOL_PROTOCOL_FN = """The enterprise system is real for this call. Whenever the agent calls a tool, call the function
sandbox_call with {"tool": <tool name>, "arguments": {<the exact arguments the agent sends>}} and continue the call from
the returned observation. Copy the returned tool_call_id and the result (or error) into the trace verbatim. Do not
write any tool result yourself, and do not call sandbox_call for calls that are not in the trace: every execution is
recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of this call; let the agent deal
with them. The agent still knows only what the caller said and what tools returned. When the call is complete, reply
with the final JSON only (no further function calls)."""

SANDBOX_FN = {"name": "sandbox_call", "description": "Execute one enterprise tool call in the authoritative sandbox and return the observation.",
              "parameters": {"type": "object", "properties": {"tool": {"type": "string"}, "arguments": {"type": "object"}},
                             "required": ["tool", "arguments"]}}
MAX_TOOL_STEPS = 12


def build_prompt(world: World, tool_mode: str = "cli") -> str:
    cfg, sd, lang = world.cfg, world.scenario, world.language
    customer_brief = {"objective": sd.customer_objective, "secondary": sd.secondary_objectives, **cfg.customer}
    language_block = (
        f"{lang.name} ({lang.locale}), region {lang.region_defaults.city}. Register: {lang.speech_register}. "
        f"Script policy: {lang.script_policy}. Natural backchannels: {lang.backchannels}. Fillers: {lang.fillers}. "
        f"Self-corrections: {lang.self_correction_markers}. English words commonly kept in this domain (use only when "
        f"natural): {__import__('zen.domains', fromlist=['load']).load(cfg.domain).english_terms(lang)}."
    )
    stt = lang.stt_operators.model_dump(exclude={"calibrated_from_real_stt"})
    hints = sorted(set(sd.opportunity_hints) | set(cfg.target_variants))
    body = _tpl("contract.md")
    subs = {
        "customer_brief": json.dumps(customer_brief, ensure_ascii=False),
        "stt_operators": json.dumps(stt, ensure_ascii=False),
        "fault_plan": json.dumps(world.fault_plan) if world.fault_plan else "none (all tools behave normally)",
        "agent_prompt": world.agent_system_prompt,
        "tool_schemas": json.dumps(_tool_docs(world), ensure_ascii=False, indent=1),
        "initial_state": json.dumps(world.initial_state, ensure_ascii=False, indent=1),
        "language_block": language_block,
        "conditions": json.dumps({"customer": cfg.customer, "environment": cfg.environment, "business": cfg.business,
                                  "complexity": cfg.complexity, "call_events": cfg.call_events}, ensure_ascii=False),
        "terminal_states": json.dumps(sd.terminal_states),
        "variant_menu": variant_menu(hints),
        "language_name": lang.name,
    }
    if "{{register_examples}}" in body:
        # ZEN_REGISTER_EXAMPLES=0 disables retrieval (controlled experiment arm without the colloquial resource)
        subs["register_examples"] = (register_examples(world)[0] if os.environ.get("ZEN_REGISTER_EXAMPLES", "1") != "0"
                                     else "(none supplied in this configuration)")
    if "{{script_contract}}" in body:
        from zen.linguistics.script_policy import prompt_rule
        subs["script_contract"] = prompt_rule(cfg.language)
    if "{{behaviour_knowledge}}" in body:
        from zen.generation.knowledge import render
        subs["behaviour_knowledge"] = render(cfg.mode if PROMPT_VERSION.endswith("v5") else None)
    if "{{spoken_skills}}" in body:
        from zen.linguistics.skills import render as render_skills
        # ZEN_SPOKEN_SKILLS=0 disables the generalised skills, independently of ZEN_REGISTER_EXAMPLES (2x2 design)
        subs["spoken_skills"] = (render_skills(cfg.language) if os.environ.get("ZEN_SPOKEN_SKILLS", "1") != "0"
                                 else "(none supplied in this configuration)")
    if "{{tool_protocol}}" in body:
        ds = os.environ.get("ZEN_AUTHORITATIVE_TOOLS")
        subs["tool_protocol"] = ((TOOL_PROTOCOL_FN if tool_mode == "function" else TOOL_PROTOCOL.replace("<DATASET>", ds).replace("<CONFIG>", cfg.config_id)) if ds else
                                 "Write each tool result yourself from the business state above; replay will recompute it.")
    if "{{situation}}" in body:
        subs["situation"] = situation(world)
    for k, v in subs.items():
        body = body.replace("{{" + k + "}}", v)
    v6 = PROMPT_VERSION.split("/")[-1] >= "v6"
    tgt = (target_brief(cfg) if v6 else (variant_menu(cfg.target_variants) or "(none)") + target_spec(cfg.target_variants))
    mode = _tpl("naturalistic.md") if cfg.mode == "naturalistic" else _tpl("diagnostic.md").replace(
        "{{target_variants}}", tgt).replace(
        "{{counterfactual}}", json.dumps(cfg.counterfactual, ensure_ascii=False) or "{}")
    return body + "\n\n" + mode


SITUATION_TEXT = {
    "initial_emotion": {"anxious": "is worried about it", "frustrated": "is already frustrated about this", "angry": "is angry about this"},
    "time_pressure": {"medium": "has a few minutes, not much more", "high": "is short of time"},
    "decision_confidence": {"undecided": "has not decided yet", "changes_mind": "is unsure and may change their mind"},
    "needs_to_consult": {"spouse": "will want to check with their spouse before agreeing to anything", "parent": "will want to check with a parent before agreeing to anything"},
}


def situation(world: World) -> str:
    """The customer's situation in plain sentences: purpose + only the facts that are NOT ordinary (prompt v5).
    Ordinary values (calm, no misconception, quiet line, systems working) are not mentioned at all."""
    cfg, sd = world.cfg, world.scenario
    c = cfg.customer
    who = c.get("name", "The customer")
    reason = c.get("reason")
    if sd.direction == "outbound":
        lines = [f"The business ({world.mapping.get('business', 'the business')}) calls {who}. Why the agent is calling: "
                 f"{sd.business_purpose or sd.customer_objective}",
                 f"What {who} privately has in mind (the agent does not know this until {who} says it): "
                 f"{reason or 'nothing in particular; responds to what the agent brings up'}."]
    else:
        lines = [f"{who} calls {world.mapping.get('business', 'the business')}. Their own reason: "
                 f"{reason or sd.customer_objective}.",
                 f"What they want out of the call, in their own terms: {sd.customer_objective.lower()}."]
    lines.append("This is private background for you as the author. The people in the call do not know a scenario "
                 "exists; they say only what the moment needs and reveal the rest if and when it becomes relevant.")
    facts = [txt for k, m in SITUATION_TEXT.items() for v, txt in m.items() if c.get(k) == v]
    if c.get("misconception") not in (None, "none"):
        facts.append("believes something that is not quite right: " + str(c["misconception"]).replace("_", " "))
    env = cfg.environment
    if env.get("noise") not in (None, "none"):
        facts.append(f"is somewhere with {env['noise']} background noise ({env.get('setting', '').replace('_', ' ')})")
    if env.get("line_quality") == "intermittent":
        facts.append("the phone line is patchy")
    if env.get("distraction") not in (None, "none"):
        facts.append(f"is partly occupied ({str(env['distraction']).replace('_', ' ')})")
    if cfg.call_events:
        facts.append("call event: " + ", ".join(cfg.call_events))
    lines.append(f"{who} " + "; ".join(facts) + "." if facts else "Nothing unusual about this caller or this call.")
    faults = [f"{f['tool']} will {f['type'].replace('_', ' ')}" for f in world.fault_plan]
    if faults:
        lines.append("Systems: " + "; ".join(faults) + " (exact behaviour in the tool documentation).")
    if PROMPT_VERSION.split("/")[-1] >= "v7":
        tend = realization_tendencies(cfg, world.fault_plan)
        if tend:
            lines.append("How these circumstances tend to show up in a voice call (tendencies, not requirements; let them "
                         "happen where they naturally would, with their consequences):\n" + "\n".join(f"- {x}" for x in tend))
    return "\n".join(lines)


def active_circumstances(cfg, fault_plan) -> list[str]:
    """Keys of the causal-realisation map that this configuration activates (used for prompts AND measurement)."""
    c, env = cfg.customer, cfg.environment
    keys = [f"traits.{k}={v}" for k, v in (c.get("traits") or {}).items()]
    keys += [f"{k}={c.get(k)}" for k in ("initial_emotion", "time_pressure", "needs_to_consult") if c.get(k)]
    keys += [f"environment.{k}={v}" for k, v in env.items()]
    if any(f["type"] in ("slow", "slow_success") for f in fault_plan):
        keys.append("backend.slow")
    if any(f["type"].startswith(("http_", "timeout")) for f in fault_plan):
        keys.append("backend.error")
    return keys


def realization_tendencies(cfg, fault_plan) -> list[str]:
    import yaml as _y
    from zen.paths import PROMPTS as _P
    m = _y.safe_load((_P.parent / "registries" / "knowledge" / "causal_realization.yaml").read_text(encoding="utf-8"))
    act = set(active_circumstances(cfg, fault_plan)); out = []
    for k, v in m["circumstances"].items():
        if k in act:
            out.append(f"{v['tendency']} (the agent would observe: {', '.join(v['observable'])})")
    for co in m.get("co_occurrence", []):
        if set(co["with"]) <= act:
            out.append(f"together: {co['note']}")
    return out


class ParseError(ValueError):
    pass


def extract_json(text: str) -> dict[str, Any]:
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(\{.*\})\s*```", t, re.S)
    if m:
        t = m.group(1)
    elif not t.startswith("{"):
        i, j = t.find("{"), t.rfind("}")
        if i < 0 or j < 0:
            raise ParseError("no JSON object in response")
        t = t[i: j + 1]
    try:
        return json.loads(t)
    except json.JSONDecodeError as e:
        raise ParseError(f"invalid JSON: {e}") from e


def taxonomy_sha() -> str:
    return load_taxonomy().source_sha256


def to_trace(data: dict[str, Any], world: World, generator: str) -> Trace:
    cfg = world.cfg
    if not isinstance(data.get("events"), list) or not data["events"]:
        raise ParseError("missing events")
    events = []
    for i, raw in enumerate(data["events"], 1):
        raw = {k: v for k, v in raw.items() if k not in ("seq", "visibility")}  # visibility is assigned, never trusted
        try:
            events.append(Event(seq=i, **raw))
        except Exception as e:  # pydantic validation
            raise ParseError(f"event {raw.get('id')}: {e}") from e
    # Correlation fields are derived, never trusted from the author: results/errors/pending take the tool name of
    # the call they answer (generators often omit it, which showed up as "TOOL PENDING None").
    names = {e.tool_call_id: e.tool_name for e in events if e.type == "tool_call" and e.tool_call_id}
    for e in events:
        if e.type in ("tool_result", "tool_error", "tool_pending") and e.tool_call_id in names and not e.tool_name:
            e.tool_name = names[e.tool_call_id]
    # Author-proposed opportunity labels are ADVISORY metadata only (2026-11-18 contract change): they never become
    # authoritative opportunities or coverage, and an unresolvable label never invalidates the conversation. Known
    # variant ids resolve to their parent sub-axis; unknown ids are dropped; every action is logged on the trace.
    from zen.registries.taxonomy_ids import resolve
    advisory, mlog = [], []
    raw_opps = data.get("opportunities", []) or []
    if not isinstance(raw_opps, list):
        mlog.append({"field": "opportunities", "action": "malformed_dropped", "type": type(raw_opps).__name__}); raw_opps = []
    for k, o in enumerate(raw_opps):
        if not isinstance(o, dict):
            mlog.append({"field": f"opportunities[{k}]", "action": "malformed_dropped"}); continue
        ids = list(o.get("sub_axis_ids") or []) + [i for x in (o.get("assertions") or []) if isinstance(x, dict)
                                                   for i in (x.get("sub_axis_ids") or [])]
        res = [resolve(str(i)) for i in dict.fromkeys(ids)]
        for r in res:
            if r["action"] != "kept_sub_axis":
                mlog.append({"field": f"opportunities[{k}]", **r})
        advisory.append({**o, "sub_axis_ids": sorted({r["resolved"] for r in res if r["resolved"]})})
    opps: list = []
    tid = "TR-" + hashlib.sha256(f"{cfg.config_id}|{generator}".encode()).hexdigest()[:12]
    return Trace(
        trace_id=tid, family_id=cfg.family_id, scenario_id=cfg.scenario_id, composite_id=cfg.composite_id,
        domain=cfg.domain, language=cfg.language, mode=cfg.mode, strategy=cfg.strategy,
        agent_system_prompt=world.agent_system_prompt, tools=world.scenario.tools, initial_state=world.initial_state,
        fault_plan=world.fault_plan, events=events, terminal_state=data.get("terminal_state", "unresolved"),
        unresolved_objectives=data.get("unresolved_objectives", []), opportunities=opps,
        advisory_annotations=advisory, metadata_log=mlog, intended_complexity=cfg.complexity,
        final_state={"proposed_changes": data.get("proposed_final_state_changes", {})},
        provenance=TraceProvenance(
            generator=generator, prompt_version=PROMPT_VERSION, domain_registry_version=__import__('zen.domains', fromlist=['load']).load(cfg.domain).version,
            language_registry_version=registry_version(), taxonomy_sha256=taxonomy_sha(), config_id=cfg.config_id,
            seed=cfg.seed, notes=[f"language registry: {load_language(cfg.language).status_note}"] + [f"call_event {x}" for x in cfg.call_events] + (
                [f"register examples: {','.join(register_examples(world)[1])}"] if PROMPT_VERSION.endswith(("v3", "v4")) else []) + (
                [f"authoritative_tools:session:{os.environ['ZEN_AUTHORITATIVE_TOOLS']}"] if os.environ.get("ZEN_AUTHORITATIVE_TOOLS") else []) + [
                f"arms: examples={os.environ.get('ZEN_REGISTER_EXAMPLES', '1')} skills={os.environ.get('ZEN_SPOKEN_SKILLS', '1')}"],
        ),
    )


async def generate_one(cfg: ScenarioConfig, client: Client, attempt_no: int = 1) -> tuple[Trace | None, dict[str, Any]]:
    """Returns (trace, attempt_record). Exactly one generation inference per call (cache hits are free)."""
    world = build_world(cfg)
    ds = os.environ.get("ZEN_AUTHORITATIVE_TOOLS")
    loop = bool(ds) and client.p.kind != "handoff"  # API author: real tool results through a function-call loop
    prompt = build_prompt(world, tool_mode="function" if loop else "cli")
    messages = [Message(role="user", content=prompt)]
    attempt: dict[str, Any] = {"config_id": cfg.config_id, "profile": client.p.profile, "prompt_version": PROMPT_VERSION,
                               "prompt_sha256": hashlib.sha256(prompt.encode()).hexdigest()[:16], "tool_loop": loop}
    total = {"input_tokens": 0, "output_tokens": 0, "cached_tokens": 0, "cache_write_tokens": 0, "reasoning_tokens": 0}
    steps = 0
    gen_max = int(client.p.cfg.get("generation_max_tokens", 16000))   # per-profile transport setting (documented)
    per_request: list[dict[str, Any]] = []                              # inference count + context growth
    while True:
        req = LLMRequest(system="You generate structured synthetic reference data. Output only JSON.",
                         messages=messages, tools=[SANDBOX_FN] if loop else [], json_schema=None, temperature=0.9,
                         max_tokens=gen_max, seed=cfg.seed + attempt_no - 1, stage="generation",
                         metadata={"config": cfg.model_dump(), "ref": cfg.config_id if not loop else f"{cfg.config_id}#{steps}",
                                   # a retry must be a NEW request, never a cache hit of the failed attempt
                                   "cache_salt": cfg.config_id if attempt_no == 1 else f"{cfg.config_id}:attempt{attempt_no}"})
        try:
            resp = await client.complete(req)
        except ProviderError as e:
            from zen.providers.base import BudgetExhausted
            st = ("budget_exhausted" if isinstance(e, BudgetExhausted) else
                  "truncated" if "finish_reason=length" in str(e) else "provider_error")
            attempt.update(status=st, reason=str(e)[:300], tool_steps=steps, usage=total, requests=per_request,
                           inference_count=len(per_request))
            return None, attempt
        for k in total:
            total[k] += getattr(resp.usage, k, 0) or 0
        raw = resp.raw or {}
        finish = raw.get("stop_reason") or ((raw.get("choices") or [{}])[0].get("finish_reason"))
        per_request.append({"input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens,
                            "reasoning_tokens": resp.usage.reasoning_tokens, "finish": finish, "tool_calls": len(resp.tool_calls)})
        if not (loop and resp.tool_calls):
            break
        if steps >= MAX_TOOL_STEPS:
            attempt.update(status="tool_loop_limit", reason=f"more than {MAX_TOOL_STEPS} sandbox calls", tool_steps=steps, usage=total)
            return None, attempt
        from zen.environment.session import call as sandbox_exec
        messages.append(Message(role="assistant", content=resp.text or "", tool_calls=resp.tool_calls))
        for tc in resp.tool_calls:
            a = tc.get("arguments") or {}
            if isinstance(a, str):
                a = json.loads(a or "{}")
            try:
                obs = sandbox_exec(ds, cfg.config_id, str(a.get("tool", "")), a.get("arguments") or {})
            except Exception as e:  # integrity failure etc.: surfaced to the author, recorded in the attempt
                obs = {"error": {"code": "SANDBOX_REFUSED", "message": str(e)[:200]}}
            messages.append(Message(role="tool", tool_call_id=tc.get("id"), name="sandbox_call", content=json.dumps(obs, ensure_ascii=False)))
            steps += 1
    attempt.update(model=resp.model, cached=resp.cached, usage=total, tool_steps=steps, requests=per_request,
                   inference_count=len(per_request), mode="tool_assisted" if loop else "single",
                   identity=(resp.raw or {}).get("_identity"))
    try:
        trace = to_trace(extract_json(resp.text), world, f"{client.p.profile}:{resp.model}")
    except ParseError as e:
        truncated = per_request and per_request[-1]["finish"] in ("length", "max_tokens")
        attempt.update(status="truncated" if truncated else "parse_error", reason=str(e)[:300])
        return None, attempt
    from zen.generation.world import RUNTIME_CONTRACT_VERSION
    ident = (resp.raw or {}).get("_identity") or {}
    trace.provenance.effective_generation = {
        "profile": client.p.profile, "requested_model_alias": client.p.model, "served_model_reported": resp.model,
        "routing": {k: ident.get(k) for k in ("verified_routing", "verified_by", "model_group", "api_host", "api_model_path", "deployment_id")},
        "identity_declared_in_profile": client.p.cfg.get("identity"), "inference_mode": attempt.get("mode"),
        "inference_count": attempt.get("inference_count"), "tool_steps": steps, "prompt_version": PROMPT_VERSION,
        "prompt_sha256": attempt.get("prompt_sha256"), "runtime_contract": RUNTIME_CONTRACT_VERSION, "max_tokens": gen_max,
        "sampling_omitted": ident.get("sampling_omitted"), "usage": total, "config_requested_profile": cfg.generator_profile}
    attempt.update(status="generated", trace_id=trace.trace_id)
    return trace, attempt


async def generate_many(cfgs: list[ScenarioConfig], client: Client, done: set[str] | None = None,
                        on_result=None) -> list[tuple[Trace | None, dict[str, Any]]]:
    """Concurrent generation; configs already in `done` are skipped (resumable jobs)."""
    todo = [c for c in cfgs if not done or c.config_id not in done]

    async def run(c: ScenarioConfig):
        r = await generate_one(c, client)
        if on_result:
            on_result(*r)
        return r

    return await asyncio.gather(*(run(c) for c in todo))


def write_prompt_preview(cfg: ScenarioConfig, path: Path) -> Path:
    path.write_text(build_prompt(build_world(cfg)), encoding="utf-8")
    return path
