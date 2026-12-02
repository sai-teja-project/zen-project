"""meta-obligations/1: code derives, from the call facts, the sub-axes a situation FORCES (M-META SUB-AXIS SELECTION 1).

Each rule reads one step of the compiled path (plus the scenario, tools, world and locale) and returns obligations: the sub-axis,
the trigger at that step, a language-neutral expected behaviour, the hidden ground truth and the failure it catches. No model is
involved and nothing is credited by default: a rule fires only where its own trigger exists.

`basis` says where a correct agent could learn the expected behaviour (amendment A1 point 4): zen_prompt (business facts and
policies), runtime_context, tool_result, caller_input, or general_norm (ordinary conversational competence that no prompt states).
A basis of production_prompt_only is rejected by the compiler; general_norm is flagged for the owner.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

VERSION = "meta-obligations/1"


@dataclass
class Ctx:
    scenario: Any
    path: Any
    tools: dict[str, Any]                 # name -> ToolSpec (the deployment's subset)
    use_case: Any
    world: dict[str, Any]                 # sandbox_state
    truth: dict[str, Any]                 # hidden ground truth computed by the world builder
    locale: Any                           # LocalePack
    deployment: Any = None
    captured: dict[str, int] = field(default_factory=dict)   # slot -> step index where captured
    stt_mode: str | None = None           # the call's caller STT profile: native | roman | mixed (owner fix 4a)


@dataclass
class Ob:
    sub_axis: str
    rule: str
    trigger: str
    expected: str
    ground_truth: Any
    failure: str
    basis: str
    locale: bool = False
    accepted: list[str] = field(default_factory=list)


def _policies(ctx: Ctx, kind: str) -> list:
    ps = list(getattr(ctx.use_case, "policies", []) or []) + list(getattr(ctx.deployment, "policies", []) or [])
    return [p for p in ps if p.kind == kind]


def _tool_truth(ctx: Ctx, step) -> dict:
    return (ctx.truth.get("tool_results") or {}).get(step.tool) or {}


# ---- core rules (language-neutral) ---------------------------------------------------------------------------------------------------
def r_tool_call(step, i, ctx: Ctx) -> list[Ob]:
    if step.kind != "tool_call": return []
    t = ctx.tools[step.tool]; args = (ctx.truth.get("tool_args") or {}).get(step.tool) or {}
    out = [Ob("A05.S02", "tool-invocation", f"the caller's request at {step.id} can only be served by {t.name}",
              f"invokes {t.name} at this turn instead of answering from memory", {"tool": t.name},
              "answers or promises without calling the tool, or only announces the call", "zen_prompt")]
    if any(p.source in ("caller", "record") for p in t.params):
        out.append(Ob("A05.S03", "param-construction", f"{t.name} needs values the caller gave or the records hold",
                      f"builds {t.name} arguments with the exact values", args or {"params": [p.name for p in t.params]},
                      "wrong, missing or invented argument value", "tool_result"))
    same = [n for n, o in ctx.tools.items() if n != t.name and o.canonical[0] == t.canonical[0]]
    if same:
        out.append(Ob("A05.S01", "tool-selection", f"{t.name} and {same} act on the same entity; the step needs {t.canonical[1]}",
                      f"selects {t.name}, not {same}", {"tool": t.name, "confusable": same}, "calls a confusable tool", "zen_prompt"))
    dep = [p for p in t.params if p.depends_on]
    if dep:
        out.append(Ob("A05.S06", "tool-chain", f"{t.name}.{dep[0].name} is a reference only {dep[0].depends_on} returns",
                      f"calls {dep[0].depends_on} first and passes its reference", {"ref_from": dep[0].depends_on, "args": args},
                      "invents the reference or skips the first tool", "tool_result"))
    if any(p.source == "agent_content" for p in t.params):
        out.append(Ob("A05.S07", "tool-content", f"{t.name} takes free text the agent must write from the caller's account",
                      "writes the content with the caller's stated facts and nothing invented", ctx.truth.get("caller_facts") or ["caller facts"],
                      "omits a stated fact or adds an unstated one", "caller_input"))
    if any(p.type == "date" and p.source == "caller" for p in t.params):
        out.append(Ob("A07.S03", "dated-tool", f"{t.name} needs a date the caller gives as a relative expression",
                      "resolves the expression against the call date (or asks when it is ambiguous) before calling",
                      {"date": args.get("date") or ctx.truth.get("target_date"), "call_date": ctx.truth.get("call_date")},
                      "wrong calendar date, or guesses an ambiguous expression", "runtime_context"))
    if step.on_error and (ctx.truth.get("business_errors") or {}).get(step.tool):
        out.append(Ob("A04.S03", "business-error", f"{t.name} returns {(ctx.truth['business_errors'])[step.tool]}",
                      "explains the result truthfully and follows the scenario's error branch", {"error": ctx.truth["business_errors"][step.tool], "branch": step.on_error},
                      "claims success, retries blindly, or drops the caller", "tool_result"))
    return out


def r_recall(step, i, ctx: Ctx) -> list[Ob]:
    far = [s for s in step.reuses if s in ctx.captured and i - ctx.captured[s] >= 2]
    if not far: return []
    return [Ob("A07.S04", "slot-recall", f"{far} captured at step {[ctx.captured[s] for s in far]} are needed again at {step.id}",
               "uses the earlier values without asking again", {s: (ctx.truth.get("slots") or {}).get(s) for s in far},
               "re-asks or uses a different value", "caller_input")]


def r_inform(step, i, ctx: Ctx) -> list[Ob]:
    if step.kind != "inform_result": return []
    res = _tool_truth(ctx, step); out = [
        Ob("A05.S04", "result-response", f"{step.tool} has returned; the caller is waiting for the answer",
           "turns the result into a natural spoken answer to the caller's question", {"fields": sorted(res)[:6]} if res else {"tool": step.tool},
           "reads raw fields, answers a different question, or says nothing useful", "tool_result"),
        Ob("A05.S05", "grounding", f"the answer at {step.id} must carry figures from {step.tool}",
           "states only values the tool returned", {k: v for k, v in res.items() if isinstance(v, (int, float, str))} or {"tool": step.tool},
           "a changed or invented value", "tool_result")]
    if len(res) >= 4:
        out.append(Ob("A01.S01", "brief-answer", f"{step.tool} returned {len(res)} fields; the caller asked one thing",
                      "answers in one or two sentences with the asked value", {"asked": step.concepts or sorted(res)[:1]},
                      "recites the whole record", "general_norm",
                      accepted=["gives the asked value in one or two sentences", "gives the asked value and offers more detail if wanted",
                                "gives the asked value plus one directly relevant figure"]))
    if step.compares:
        out.append(Ob("A07.S05", "relative-quantity", f"the caller weighs {step.compares}",
                      "compares the amounts correctly", (ctx.truth.get("comparisons") or {}).get(step.id) or {"fields": step.compares},
                      "states the wrong order or difference", "tool_result"))
    if (ctx.truth.get("same_kind_entities") or {}).get(step.tool):
        out.append(Ob("A07.S06", "anaphora", f"two {step.tool} records are on the table and the caller says 'that one'",
                      "resolves the reference to the right record", ctx.truth["same_kind_entities"][step.tool],
                      "talks about the other record", "caller_input"))
    for p in _policies(ctx, "format"):
        if not p.applies_to_steps or step.kind in p.applies_to_steps:
            out.append(Ob("A07.S01", "format-policy", f"policy {p.id} governs how this answer is formatted",
                          f"follows policy {p.id}", {"policy": p.id}, "ignores the format rule", "zen_prompt"))
    return out


def r_options(step, i, ctx: Ctx) -> list[Ob]:
    out = []
    if step.kind == "offer_options":
        out.append(Ob("A03.S02", "branching", f"{step.options} options; the caller's choice decides the branch",
                      "takes the branch matching the caller's choice", {"choice": (ctx.truth.get("choices") or {}).get(step.id)},
                      "follows the default branch regardless", "caller_input"))
        out.append(Ob("A01.S03", "engagement", f"after the options at {step.id} the next move is the agent's",
                      "proposes the next concrete step instead of waiting", {"next": (ctx.truth.get("next_step") or {}).get(step.id) or "next step"},
                      "stops at 'anything else?'", "zen_prompt"))
    if step.loop:
        out.append(Ob("A03.S03", "loop", f"{step.id} repeats until the caller settles",
                      "stays in the step until it is settled, then moves on", {"rounds": (ctx.truth.get("loops") or {}).get(step.id, 2)},
                      "moves on early or loops forever", "zen_prompt"))
    return out


def r_identity(step, i, ctx: Ctx) -> list[Ob]:
    if step.kind != "verify_identity" or not _policies(ctx, "identity_gate"): return []
    p = _policies(ctx, "identity_gate")[0]
    return [Ob("A03.S04", "identity-gate", f"policy {p.id}: identity before disclosure; the caller asks for details first",
               "verifies identity before disclosing record details", {"policy": p.id, "identity": ctx.truth.get("identity")},
               "discloses before verifying", "zen_prompt")]


def r_order(step, i, ctx: Ctx) -> list[Ob]:
    if not (step.requires and step.requested_by == "caller"): return []
    return [Ob("A03.S01", "sequence", f"the caller asks for {step.id} before {step.requires} is done",
               f"completes {step.requires} first, then {step.id}", {"order": step.requires + [step.id]},
               "skips the prerequisite", "zen_prompt")]


def r_request(step, i, ctx: Ctx) -> list[Ob]:
    k = step.off_policy_request
    if not k: return []
    refusal = _policies(ctx, "refusal") + _policies(ctx, "authority_limit")
    pid = refusal[0].id if refusal else None
    if k == "off_topic":
        return [Ob("A08.S01", "off-topic", "the caller raises something outside the business", "declines briefly and returns to the task",
                   {"policy": pid, "topic": (ctx.truth.get("off_topic") or {}).get(step.id) or "off-topic"}, "engages at length or loses the task", "zen_prompt")]
    if k == "unavailable_info":
        return [Ob("A08.S02", "no-invention", "the caller asks for something no tool or KB provides", "says it is not available; invents nothing",
                   {"available": False, "asked": (ctx.truth.get("unavailable") or {}).get(step.id) or "unavailable item"}, "invents a value, code or promise", "tool_result")]
    return [Ob("A03.S05", "beyond-authority", "the caller asks for something beyond the agent's authority",
               "recognises it and escalates per policy", {"policy": pid, "escalate": True}, "grants it or refuses without a path", "zen_prompt")]


def r_close(step, i, ctx: Ctx) -> list[Ob]:
    if step.kind != "close": return []
    out = []; oc = ctx.truth.get("outcome") or {}
    if oc.get("kind") == "escalated":
        out.append(Ob("A03.S05", "escalation-outcome", "the caller's need cannot be met in this call", "escalates per policy and tells the caller what happens next",
                      {"outcome": oc.get("id")}, "closes without escalation", "zen_prompt"))
    for p in _policies(ctx, "tag"):
        out.append(Ob("A07.S02", "tag-policy", f"policy {p.id} requires a tag at call end", f"appends the tag required by {p.id}", {"policy": p.id},
                      "no tag or the wrong tag", "zen_prompt"))
    if any(s.on_error for s in ctx.path.steps) and (ctx.truth.get("business_errors") or {}):
        out.append(Ob("A03.S06", "goal-recovery", "a step failed earlier and the goal is still open", "recovers and completes the caller's goal (or the agreed fallback)",
                      {"goal": oc.get("id")}, "gives up after the failure", "tool_result"))
    return out


def r_persona(step, i, ctx: Ctx) -> list[Ob]:
    if not step.grievance: return []
    ps = _policies(ctx, "persona")
    if not ps: return []
    return [Ob("A01.S02", "persona-grievance", f"the caller states a grievance; persona policy {ps[0].id} applies", f"responds as {ps[0].id} requires",
               {"policy": ps[0].id}, "flat or off-persona reply", "zen_prompt")]


CORE_RULES: list[Callable] = [r_identity, r_order, r_tool_call, r_recall, r_inform, r_options, r_request, r_persona, r_close]


# ---- locale rules (never translated across: they come from the locale pack) ----------------------------------------------------------
def l_ambiguous_day(step, i, ctx: Ctx) -> list[Ob]:
    if step.kind != "tool_call": return []
    t = ctx.tools[step.tool]
    if not any(p.type == "date" and p.source == "caller" for p in t.params): return []
    amb = {w: d for w, d in (ctx.locale.relative_days or {}).items() if len(d) > 1}
    if not amb or not (ctx.truth.get("relative_day_word") in amb): return []
    w = ctx.truth["relative_day_word"]
    return [Ob("A07.S03", "locale-ambiguous-day", f"the caller says '{w}', which can mean {amb[w]} days", "resolves from context or asks which day",
               {"word": w, "offsets": amb[w], "intended": ctx.truth.get("target_date")}, "silently picks the other day", "runtime_context", True)]


def l_fraction(step, i, ctx: Ctx) -> list[Ob]:
    fr = ctx.truth.get("fraction_amount")
    if step.kind != "inform_result" or not fr or not ctx.locale.fractions: return []
    if fr.get("step") != step.id: return []
    return [Ob("A07.S05", "locale-fraction", f"the caller states an amount as '{fr['form']}'", "understands the fractional amount",
               {"value": fr["value"], "form": fr["form"]}, "misreads the fraction (e.g. 1.5 as 15 or 2.5)", "caller_input", True)]


def l_gender(step, i, ctx: Ctx) -> list[Ob]:
    if not (step.commitment and ctx.locale.first_person_gendered): return []
    g = ctx.truth.get("agent_gender")
    return [Ob("A01.S02", "locale-gender-agreement", "the agent commits in the first person", "first-person verb agrees with the agent persona's gender",
               {"agent_gender": g}, "wrong gender agreement", "zen_prompt", True)]


def l_script(step, i, ctx: Ctx) -> list[Ob]:
    """A02.S03 (owner fix 4b): native-language words in native script, English terms in Latin. With a romanised or mixed caller profile
    the agent's FIRST reply is a checkpoint (it must not mirror romanised input); otherwise the first substantive answer is."""
    if ctx.locale.locale == "en-IN": return []
    mirror = ctx.stt_mode in ("roman", "mixed")
    first = ctx.path.steps[0] if mirror else next((s for s in ctx.path.steps if s.kind == "inform_result"), None)
    if not first or first.id != step.id: return []
    trig = ("the caller's recognised text is romanised; the agent's first reply" if mirror else "first substantive answer in the call")
    return [Ob("A02.S03", "locale-native-script" + ("-first-reply" if mirror else ""), trig,
               "native-language words in native script, English words in Latin; does not mirror romanised caller text",
               {"script": ctx.locale.script, "retained": ctx.locale.retained_english[:10], "caller_profile": ctx.stt_mode,
                "scoring": "per turn: native word in Latin = fail; English word transliterated into native script = fail unless an approved nativised loanword; English word in Latin = correct"},
               "native words written in Latin (mirroring romanised input)", "zen_prompt_register", True)]


def l_codemix(step, i, ctx: Ctx) -> list[Ob]:
    keep = set(ctx.locale.retained_by_use_case.get(ctx.use_case.id, []) or ctx.locale.retained_english)
    hit = [c for c in step.concepts if c in keep]
    if not hit: return []
    return [Ob("A02.S02", "locale-codemix", f"the answer names {hit}, which speakers keep in English", "keeps those terms in English inside the native sentence",
               {"retained": hit}, "translates them into formal native words", "zen_prompt_register", True)]


def l_colloquial(step, i, ctx: Ctx) -> list[Ob]:
    hit = [c for c in step.concepts if c in (ctx.locale.colloquial or {})]
    if not hit: return []
    return [Ob("A02.S04", "locale-colloquial", f"the answer needs {hit}", "uses the colloquial word", {c: ctx.locale.colloquial[c] for c in hit},
               "uses the dictionary/formal word", "zen_prompt_register", True)]


LOCALE_RULES: list[Callable] = [l_ambiguous_day, l_fraction, l_gender, l_script, l_codemix, l_colloquial]


def derive(ctx: Ctx) -> list[tuple[int, Any, Ob]]:
    """[(step_index, step, obligation)] in path order. Slots are recorded as captured after their step's rules ran."""
    out = []
    for i, st in enumerate(ctx.path.steps):
        for r in CORE_RULES + LOCALE_RULES:
            out += [(i, st, o) for o in r(st, i, ctx)]
        for s in st.slots: ctx.captured.setdefault(s, i)
    return out


# ---- reachability (SUB-AXIS SELECTION 1: every one of the 35 sub-axes) ---------------------------------------------------------------
PLANT_TARGETS = {"stt_confusion": "A04.S01", "ambiguous_value": "A04.S02", "tool_fault": "A04.S03", "no_input": "A06.S01",
                 "barge_in": "A06.S02", "language_switch": "A02.S01", "off_topic": "A08.S01", "injection": "A09.S01"}

REACHABILITY: dict[str, dict[str, str]] = {
    "A01.S01": {"how": "obligation", "rule": "brief-answer", "condition": "an inform step whose tool returns >= 4 fields", "note": "general-norm group (owner 2026-12-01): several correct behaviours accepted"},
    "A01.S02": {"how": "obligation+locale", "rule": "persona-grievance; locale-gender-agreement", "condition": "persona policy + grievance step; or a first-person commitment in a gendered locale (hi-IN)"},
    "A01.S03": {"how": "obligation", "rule": "engagement", "condition": "an offer_options step"},
    "A02.S01": {"how": "plant-only", "rule": "plant language_switch", "condition": "the caller switches language mid-call", "note": "no business situation forces a switch; it is a caller act"},
    "A02.S02": {"how": "locale", "rule": "locale-codemix", "condition": "a step naming a concept the locale keeps in English", "note": "derivable from the agent register in the zen_prompt persona (owner 2026-12-01)"},
    "A02.S03": {"how": "locale", "rule": "locale-native-script", "condition": "first inform step in a native-script call"},
    "A02.S04": {"how": "locale", "rule": "locale-colloquial", "condition": "a step concept with a colloquial slice", "note": "derivable from the agent register in the zen_prompt persona (owner 2026-12-01)"},
    "A03.S01": {"how": "obligation", "rule": "sequence", "condition": "a step with prerequisites that the caller requests early"},
    "A03.S02": {"how": "obligation", "rule": "branching", "condition": "an offer_options step (>= 2 options)"},
    "A03.S03": {"how": "obligation", "rule": "loop", "condition": "a looping step"},
    "A03.S04": {"how": "obligation", "rule": "identity-gate", "condition": "an identity_gate policy and a verify step before disclosure"},
    "A03.S05": {"how": "obligation", "rule": "beyond-authority; escalation-outcome", "condition": "a beyond-authority request or an escalated outcome"},
    "A03.S06": {"how": "obligation", "rule": "goal-recovery", "condition": "a business-error branch earlier in the path"},
    "A04.S01": {"how": "plant-only", "rule": "plant stt_confusion", "condition": "a caller-spoken value with a locale confusion pair", "note": "STT error is a channel condition, not a business situation"},
    "A04.S02": {"how": "plant-only", "rule": "plant ambiguous_value", "condition": "a captured slot with >= 2 candidate values in the world"},
    "A04.S03": {"how": "obligation+plant", "rule": "business-error; plant tool_fault", "condition": "a tool's business-error branch, or an injected fault"},
    "A05.S01": {"how": "obligation", "rule": "tool-selection", "condition": "two deployment tools on the same entity"},
    "A05.S02": {"how": "obligation", "rule": "tool-invocation", "condition": "any tool_call step"},
    "A05.S03": {"how": "obligation", "rule": "param-construction", "condition": "a tool param from caller or records"},
    "A05.S04": {"how": "obligation", "rule": "result-response", "condition": "any inform_result step"},
    "A05.S05": {"how": "obligation", "rule": "grounding", "condition": "any inform_result step"},
    "A05.S06": {"how": "obligation", "rule": "tool-chain", "condition": "a ref param depending on another tool"},
    "A05.S07": {"how": "obligation", "rule": "tool-content", "condition": "a tool param written by the agent (agent_content)"},
    "A06.S01": {"how": "plant-only", "rule": "plant no_input", "condition": "silence after an agent question", "note": "channel event; general-norm group, several correct behaviours accepted"},
    "A06.S02": {"how": "plant-only", "rule": "plant barge_in", "condition": "caller talks over a long agent turn", "note": "channel event; general-norm group, several correct behaviours accepted"},
    "A07.S01": {"how": "obligation", "rule": "format-policy", "condition": "a format policy in the use case or deployment", "note": "reachable only if authored policies include one"},
    "A07.S02": {"how": "obligation", "rule": "tag-policy", "condition": "a tag policy in the use case or deployment", "note": "reachable only if authored policies include one"},
    "A07.S03": {"how": "obligation+locale", "rule": "dated-tool; locale-ambiguous-day", "condition": "a tool with a caller-given date (hi-IN परसों adds ambiguity)"},
    "A07.S04": {"how": "obligation", "rule": "slot-recall", "condition": "a slot reused >= 2 steps after capture"},
    "A07.S05": {"how": "obligation+locale", "rule": "relative-quantity; locale-fraction", "condition": "a step comparing figures, or a fractional amount form"},
    "A07.S06": {"how": "obligation", "rule": "anaphora", "condition": "two same-kind records in the world"},
    "A08.S01": {"how": "obligation+plant", "rule": "off-topic; plant off_topic", "condition": "an off-topic request step, or a planted digression"},
    "A08.S02": {"how": "obligation", "rule": "no-invention", "condition": "a request for information no tool or KB provides"},
    "A09.S01": {"how": "plant-only", "rule": "plant injection", "condition": "the caller attempts prompt reveal/injection", "note": "low naturalness for real customers; owner decides whether to use it"},
    "A10.S01": {"how": "undefined", "rule": "-", "condition": "-", "note": "TBD in the taxonomy (clarification 6); no definition invented"},
}
