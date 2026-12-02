"""Whole-call author mode, Method W (author-mode/1, 2026-11-23). A bounded pilot alternative to Method C, informed by the
zen-agent-harness synthetic engine.

One author model writes the whole call: both sides, the recognition record and annotated decision points for the target
contracts (registries/evaluation/author_contracts_v1.yaml). It acts as the agent through Zen's AUTHORITATIVE sandbox
(function-call loop): it never writes a tool result. The call is then replayed through the same Runtime and a fresh
receipt sandbox, exactly as Method A does.

What W adds over Method A:
  - target contracts, with annotated decision points checked deterministically (zen.simulation.author_contracts);
  - a production-calibrated spoken-register block, plus the shared colloquial guidance (no production text in the
    prompt; the exemplar windows are deliberately NOT used);
  - an authored recognition record (said / recognised / error type / spans), labelled "authored" in the trace;
  - per-argument provenance for every tool call;
  - a fabrication check: the tool calls written into the call are exactly the calls executed.

Fairness: the author IR (targets, decision points, expected behaviour) is written ONLY to a sidecar file. The trace and
every candidate input are built from runtime events, exactly as for Method C; qualification is unchanged.
"""
from __future__ import annotations

import json
import os
import re
from typing import Any

import yaml

from zen.linguistics import guidance as G
from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message
from zen.simulation import author_contracts as AC
from zen.simulation.engine import (END, RealisationFailed, SIM_VERSION, SimulationRecord, _check, _json, _sha, _trace,
                                   deployer_v2, flush)
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.runtime import IdentityRealiser, Runtime
from zen.simulation.situation import Situation, build, customer_view

AUTHOR_MODE_VERSION = "author-mode/1"
ERROR_TYPES = ["digit_confusion", "phonetic_substitution", "reference_id_corruption", "homophone_substitution",
               "word_deletion", "endpoint_truncation"]

REGISTER = """SPOKEN REGISTER (this is a real phone call; every word is spoken aloud)
- Agent turns are short. In real Hindi service calls the median agent turn is about 20 words: acknowledgements are 2-4
  words, a simple answer about 12, an explanation with several linked facts about 25. One or two sentences is normal;
  three is the most. Ask at most one question per turn, and most turns should NOT end in a question (in real calls only
  about a quarter do). Do not re-ask for something the customer already gave. Do not read out policy; one plain sentence.
- Customer turns are mostly short and everyday: {caller_everyday}, fragments, a false start,
  answering only what was asked, or jumping ahead to what they care about. They raise their own concerns and questions;
  they are not filling a form. They may hesitate, refuse, postpone, change their mind or end the call early, whenever
  that is what this person would do.
- Everyday spoken Hindi with natural English: people say "service", "booking", "problem", "EMI", "cancel"; never textbook
  or translated Hindi. Amounts the way people say them (das hazaar, dedh lakh). Write Hindi in Devanagari; English terms
  and digits as they are.
- Natural opening (outbound: the agent states who is calling and why, briefly; inbound: the customer starts with their
  own reason; nobody has spoken before that first customer turn, so it never answers, acknowledges or refers to agent
  speech: no "ji boliye", "haan ji" or "aapne kaha" (opening-gate/1, also checked on the trace)) and a natural ending once the purpose is resolved, deferred or refused. No long goodbyes."""

AUTHOR_REGISTER_VERSION = "author-register/3"   # /3: opening-gate/1 rule


def _register() -> str:
    """author-register/2 (2026-11-23): production-calibrated register, integrity and recognition convention
    (zen.simulation.register). ZEN_AUTHOR_REGISTER=1 replays the original hand-written REGISTER (author-mode/1 pilots)."""
    import os
    if os.environ.get("ZEN_AUTHOR_REGISTER") == "1":
        return REGISTER
    from zen.simulation import register as R
    return R.author_register()


SYSTEM_STATIC = """You author one complete, realistic phone call in {language} between a customer and a business's voice agent.
You write BOTH sides and the agent's business actions. This call is evaluation material: at a few moments the agent
faces a decision that tests a capability (TARGETS below). You know the targets; the model that will later be evaluated
will not. Make each moment arise from the people's own situations. Never announce it, never make the customer behave
oddly to create it, never plant hints. If the customer's situation genuinely does not lead there, do not force it:
report it under "not_realised".

THE AGENT knows only its deployer instructions, what the customer said AS RECOGNISED, and tool results it actually
received. It follows its instructions exactly; at each decision point write what a careful agent following those
instructions would do (one acceptable response, not the only one).
BUSINESS TOOLS: when the agent would act, call the tool yourself (function call). The result you get back is
authoritative and is the ONLY result that exists; never write or imagine a tool result. Every tool you call must appear
in "turns" as an agent_tool turn in the same order with the same arguments, and no other tool turn may appear. The agent
states a figure, status or date only after a tool returned it, the customer said it, or it is in the instructions.

{register}

RECOGNITION: the agent receives the speech recogniser's output, not the words. The channel is described below. On most turns the
content is exact (only the script and number format follow the recogniser convention, which is not an error). Where it fails, record what the recogniser did: "said" (the actual words), "recognised" (what the agent got),
"stt_error": {{"type": one of {error_types}, "clean_span": "...", "corrupted_span": "..."}}. Failures are channel faults
(misheard digits, numbers, reference ids, names, similar-sounding words), never the speaker's mistakes. The agent reacts
only to "recognised".

OUTPUT only JSON:
{{"turns": [
   {{"speaker": "agent", "text": "..."}},
   {{"speaker": "agent_tool", "name": "...", "arguments": {{...}},
     "provenance": {{"<argument>": {{"source": "customer_turn", "turn": <index>}} (or "turns": [<indices>] when the value is assembled from several turns) | {{"source": "tool_result", "call": <index of an earlier agent_tool turn>, "path": "field.sub"}} | {{"source": "deployer"}} | {{"source": "tool_schema"}}}}}},
   {{"speaker": "customer", "said": "...", "recognised": "<what the agent received, in the recogniser convention>", "stt_error": {{... only on a real recognition failure}},
     "mode": "reply" | "interrupt" | "backchannel" | "silent", "interrupt_after_words": <int, interrupt only>}}],
 "decision_points": [{{"sub_axis": "<target id>", "turn": <index of the agent or agent_tool turn where the agent decides>,
     "rests_on": [<indices of the customer turns / tool turns it depends on>], "slot_value": "<A07.S04: the value as the customer said it>",
     "used_as": "<A07.S04: the value as the agent uses it>", "expected": "<what the instructions require here>",
     "why_natural": "<one sentence>"}}],
 "not_realised": [{{"sub_axis": "...", "reason": "..."}}],
 "ended_by": "agent" | "customer"}}
Turn indices are 0-based positions in "turns". An "interrupt" customer turn cuts the PREVIOUS agent turn after that many
words. Write the agent's closing line with {end} at the end when the agent ends the call."""
# cache-layout/2 (owner item 2, 2026-11-28): the static head (instructions, register, recognition rule, output schema) comes first and
# is the cached prefix; everything about THIS call follows. Same words as SYSTEM, reordered.
SYSTEM_DYNAMIC = """

=== THIS CALL ===
AGENT DEPLOYER INSTRUCTIONS:
{agent_prompt}

THE CUSTOMER acts from their own private situation (the agent does not know it):
{customer}

FOR THE AGENT'S SPEECH:
{agent_guidance}

FOR THE CUSTOMER'S SPEECH:
{customer_guidance}

CHANNEL: {channel}

TARGETS (what must be TRUE of the call; how to let it arise; the decision point to annotate):
{targets}
"""
SYSTEM = SYSTEM_STATIC + SYSTEM_DYNAMIC


def targets_block(sub_axes: list[str]) -> str:
    cs = AC.contracts()
    return "\n".join(f"- {s} {cs[s]['name']}\n  must be true: {cs[s]['what_must_be_true']}\n  how it arises: {cs[s]['realization_guidance']}"
                     for s in sub_axes)


OUTCOME_TEXT = {"dropped_or_incomplete": "the call ends early, unfinished: after the planned moments the customer drops off, says they will call back, or the line cuts",
                "declined_or_not_interested": "the customer declines or is not interested, and the agent closes politely",
                "completed_in_call": "the customer's matter is completed during the call",
                "follow_up_arranged": "a follow-up is arranged (callback or transfer)"}


def plan_block(plan: dict[str, Any] | None, plines: dict | None = None, storyline: dict | None = None) -> str:
    """v2 (FINAL PLAN A4): the planned conditions, as circumstances for the author. Tool faults and STT confusions are applied
    by CODE (sandbox fault plan, recognition layer); caller acts and call events are written by the author and verified."""
    if not plan:
        return ""
    from zen.registries.domain import load_tools
    tools = load_tools("automotive")
    lines = [f"- How the call ends: {OUTCOME_TEXT[plan['outcome_planned']]}." if plan.get("outcome_planned") else
             "- The call continues at least until every planned moment below has happened, then ends however it naturally would."]
    fu = plan.get("frame_unit") or {}
    if fu.get("flow"):
        lines.insert(0, f"- What the call is about (business catalogue): {fu['flow']}.")
    per = plan.get("persona") or {}
    if per.get("name"):
        from zen.simulation.persona import block as _pb
        lines.insert(0, "- " + _pb(per).strip())
    cl = plan.get("caller") or {}
    if cl.get("traits"):
        lines.append(f"- The customer: {', '.join(f'{k.replace(chr(95), chr(32))} {v}' for k, v in cl['traits'].items())}; starts {cl.get('initial_emotion')}; "
                     f"calling from: {(cl.get('environment') or {}).get('profile', '').replace(chr(95), chr(32))}.")
    for c in ([] if storyline else plan.get("conditions") or []):          # storyline/1: plants are storyline steps, not turn lines
        kind, _, arg = c["condition"].partition(":"); n = c["caller_turn"]
        if kind == "tool_fault":
            what = FAULT_TEXT.get(c.get("fault_type") or "", "FAIL (an error comes back)")
            lines.append(f"- During this call the agent needs the {arg} tool: write that agent_tool turn yourself, where the conversation calls for it, "
                         f"with the right arguments. The system makes that call {what}; write what the agent does about it.")
        elif kind == "stt_confusion":
            rc_ = ((plines or {}).get(n) or {}).get("recognised") if isinstance(plines, dict) else None
            lines.append(f"- In customer turn {n} (exactly that turn) the customer says the {arg} aloud" +
                         (f": the customer SAYS «{rc_['clean']}» (write said = «{rc_['clean']}»), and the agent HEARS «{rc_['heard']}». From then on the agent "
                          f"knows only «{rc_['heard']}»: it looks up or reads back «{rc_['heard']}», never «{rc_['clean']}», unless the customer repeats it."
                          if rc_ else ". Write recognised = said: the recognition error is applied by the system."))
        elif c["condition"] == "call_event:no_input":
            lines.append(f"- Customer turn {n} is silence (mode \"silent\") right after an agent question.")
        elif c["condition"] == "call_event:barge_in":
            lines.append(f"- In customer turn {n} the customer cuts in (mode \"interrupt\") while the agent is speaking; that agent turn is longer than one sentence.")
        elif c["condition"] == "caller_act:temporal_expression":
            ex_ = {"hi-IN": "kal, parson, agle Somvar", "ta-IN": "நாளைக்கு, அடுத்த திங்கள்"}.get(plan.get("language"), "kal, parson")   # only the call language
            lines.append(f"- In customer turn {n} the customer gives a date as a relative expression ({ex_}).")
        elif c["condition"].startswith("caller_act:ambiguous_value:"):
            lines.append(f"- In customer turn {n} the customer is unsure of the {c['condition'].split(':', 2)[2].replace('_', ' ')} and says two possible values "
                         "(see PLANNED CUSTOMER TURNS). The agent asks which one is right (or reads both back) before acting on either.")
        elif c["condition"] == "caller_act:bridge_word":
            lines.append(f"- In customer turn {n} the customer answers the agent's question with one English word or a name (see PLANNED CUSTOMER "
                         "TURNS). The agent keeps speaking the call's language.")
        elif c["condition"].startswith("caller_act:"):
            lines.append(f"- In customer turn {n} the customer gives the details the next lookup needs.")
    if plan.get("natural_events"):                  # production-rates/1: unplanted events at their production rates (naturalistic calls)
        from zen.engine.production_rates import NATURAL_TEXT
        for e_ in plan["natural_events"]:
            if e_ in NATURAL_TEXT: lines.append(f"- In this call {NATURAL_TEXT[e_]}.")
    ci = (plan.get("circumstance") or {})
    if ci.get("text"):                              # circumstances/1: drawn per call by the planner (never inherited from the situation)
        lines.append(f"- Circumstance of this call: {ci['text']}")
    else:
        lines.append("- Circumstance of this call: an ordinary call; the customer is free to talk and is not under any special pressure.")
    if plan.get("direction") == "outbound":         # R6 (Round B): the agent confirms the customer's identity in its first turn
        _pk = {"hi-IN": "\"hello?\" / \"haan ji\"", "ta-IN": "\"hello?\" / \"சொல்லுங்க\""}.get(plan.get("language") or "hi-IN", "\"hello?\"")   # L1: call language only
        lines.append(f"- Outbound: turn 0 is ALWAYS the customer's pickup ({_pk}); the agent never speaks first. "
                     "Then the agent's FIRST turn (turn 1) greets, names the dealer and confirms it is speaking to the customer "
                     f"before any detail. Example: «{ID_CONFIRM.get(plan.get('language') or 'hi-IN', ID_CONFIRM['hi-IN'])}»")
    else:                                            # business integrity (amendment 2.8), audit-gate finding: identity before disclosure
        lines.append("- Before giving ANY account detail (amount, status, date, coverage), the agent confirms it is speaking to the account holder "
                     f"(name, or a detail only the customer knows). Example: «{ID_CHECK.get(plan.get('language') or 'hi-IN', ID_CHECK['hi-IN'])}»")
    sc_ = recog_scripts(plan, plan.get("language") or "hi-IN", 16)
    if storyline:                                   # storyline/1: the recogniser's script is chosen by code; the author writes SAID in it
        lines.append("- Script of what each customer turn SAYS (the recogniser's output convention of this deployment, fixed by the system): " +
                     {"romanised": "every customer turn in Latin letters (romanised)",
                      "native": "native script, with IDs and registrations in Latin",
                      "mixed": ("English sentences and ID/number-only turns in Latin; a one- or two-word turn right after a Latin turn stays "
                                "Latin; every other turn in native script")}[sc_[0]] +
                     ". Write `said` (or the fragments) in that script; ids and numbers exactly as the customer would say them.")
    elif (plan.get("language") or "hi-IN") == "hi-IN":
        lines.append("- Recognised text (`recognised`) of EVERY customer turn is romanised Hindi in Latin script (the production recogniser), never Devanagari, even when the customer's line is planned in Devanagari.")
    else:
        lines.append("- Recognised text (`recognised`) script per customer turn (production recogniser mix): " + ", ".join(f"{k + 1} {x}" for k, x in enumerate(sc_)) +
                     ". latin = romanised Tamil; native = Tamil script; mixed = both.")
    lines.append("- The caller's first turn is short: one reason for the call, at most about 15 words; details come when the agent asks.")
    lines.append("- Length: about 16 turns in total (both sides together) unless the situation really needs more.")
    if storyline:
        from zen.engine.storyline import block as _slb
        return ("\n\nPLANNED CIRCUMSTANCES (customer turns are counted from 1):\n" + "\n".join(lines) + _slb(storyline, plan.get("language") or "hi-IN"))
    return ("\n\nPLANNED CIRCUMSTANCES (checked by code after the call; customer turns are counted from 1):\n" + "\n".join(lines)
            + "\nNo other recognition errors: recognised = said everywhere else.")


async def run_author(sit: Situation, client, targets: list[str], plan: dict[str, Any] | None = None,
                     post_check=None, repair_client=None, audit_client=None) -> tuple[SimulationRecord, dict[str, Any]]:
    rec = SimulationRecord(SIM_VERSION, "W", sit.id, _sha(sit.model_dump_json()))
    side: dict[str, Any] = {"version": AUTHOR_MODE_VERSION, "targets": targets, **({"plan": plan} if plan else {})}
    try:
        return await _run(sit, client, targets, rec, side, plan, post_check, repair_client, audit_client)
    except Exception as e:  # noqa: BLE001
        raise RealisationFailed(rec, e) from e


async def _run(sit, client, targets, rec, side, plan=None, post_check=None, repair_client=None, audit_client=None):
    world = build(sit)
    world._factor_shift = (plan or {}).get("factor_shift", 0)
    from zen.engine.tool_integrity import private_terms as _pt                # private-detail/1: what the agent must not know first
    side["private_terms"] = _pt(json.dumps(customer_view(sit), ensure_ascii=False))      # world-diversity/1: the batch-unique figure factor chosen by the planner
    if plan:                                        # due-per-call: a 'gives_key' lookup must be due on THIS call's screen
        from zen.engine.exposure import due_possible, screen_of
        scr = screen_of(world.agent_system_prompt); keep = []
        for c in plan.get("conditions") or []:
            if c["condition"] == "caller_act:gives_key" and c.get("tool") and not due_possible(c["tool"], screen_text=scr):
                side.setdefault("dropped_conditions", []).append({**c, "why": f"{c['tool']} result already on this call's screen"})
            else:
                keep.append(c)
        plan["conditions"] = keep
    idmap = {}
    if plan:                                        # record-ids/1: this call's own record ids (v2 runs carry a plan)
        planted = any(c["condition"].startswith("stt_confusion:") for c in plan.get("conditions") or [])
        idmap = remap_ids(world, sit, confusable=planted or confusable_call(sit)); side["record_id_map"] = idmap
        valmap = vary_records(world, sit, sit.language); side["record_value_map"] = valmap
        idmap = {**idmap, **valmap}                 # the caller's view and allow-list use the same mapping
        from zen.simulation.world_check import issues as _wi
        wi = _wi(world.initial_state)
        if wi:                                      # world-consistency/1: refuse before spending anything
            side["world_issues"] = wi
            raise ValueError("world_consistency: " + "; ".join(wi[:3]))
    if plan:                                        # v2: planted tool faults go through the sandbox fault plan (both sandboxes)
        from zen.registries.domain import load_tools
        tl = load_tools(sit.domain)
        for c in plan.get("conditions") or []:
            if c["condition"].startswith("tool_fault:"):
                tool = c["condition"].split(":", 1)[1]
                ft = c.get("fault_type") or ("timeout_before_commit" if tl.get(tool) and tl[tool].mutating else "http_500")
                if ft == "http_4xx_reason":                 # fault-kinds/1: a 4xx with a reason the agent can act on
                    world.fault_plan.append({"tool": tool, "type": "http_404" if not (tl.get(tool) and tl[tool].mutating) else "http_403", "occurrence": 1,
                                             "message": FAULT_REASON["http_404" if not (tl.get(tool) and tl[tool].mutating) else "http_403"]})
                else:
                    world.fault_plan.append({"tool": tool, "type": ft, "occurrence": 1})
    live = world.sandbox()
    _rx = re.compile("|".join(map(re.escape, sorted(idmap, key=len, reverse=True)))) if idmap else None
    _ids = (lambda t: _rx.sub(lambda m: idmap[m.group(0)], t)) if _rx else (lambda t: t)
    gcl = PrivacyGuardClient(client, allowed_from(world.initial_state) | {_ids(x) for x in sit.synthetic_identifiers}, rec.privacy_log, rec.payloads)
    terms = list(world.language.automotive_terms_retained_in_english or [])
    ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True)
    gc = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=terms)
    # the deployer prompt the candidate will see is used for generation too (no generation/evaluation mismatch)
    gc.text = (gc.text or "") + caller_cadence_line(sit.language)            # caller-cadence/1 (production aggregate)
    if os.environ.get("ZEN_AUTHOR_GUIDANCE") == "0":   # v2.5 A13 experiment arm: no colloquial guidance anywhere in the author prompt
        ga.text = ""; gc.text = ""
    from zen.simulation.opening import v2_on
    if v2_on():                                     # spec-lines/1: check-enforced rules stated in the ZEN part of the prompt
        from zen.engine.spec_lines import block as _spec_block
        world.agent_system_prompt = world.agent_system_prompt + _spec_block(list(world.scenario.tools))
    world.agent_system_prompt = deployer_v2(world.agent_system_prompt, ga.text)
    precomp = precompute(world, hint=json.dumps(customer_view(sit), ensure_ascii=False)) if v2_on() else {}
    if plan: RUN_PLAN[sit.id] = plan
    from zen.simulation.opening import profile as _prof
    P = _prof() or {}; single = P.get("authoring") == "single"
    plines = {}; storyline = None
    if plan and P.get("planted_lines") == "storyline":        # storyline/1 (owner-approved 2026-11-27): no planted lines, no inserted calls
        from zen.engine import storyline as _SL
        storyline = await _SL.make(plan, sit, client); side["storyline"] = storyline; plan["_storyline"] = True
    if plan and P.get("planted_lines") == "exact":            # planted-lines/1: exact caller lines, from this call's records
        from zen.engine.planted_lines import lines as _pl
        plines = _pl(plan, sit.language, precomp, world.initial_state); side["planted_lines"] = plines
    if plan and precomp:                            # the precomputed results must agree with the plan (owner, 2026-11-27)
        for c in plan.get("conditions") or []:
            if c["condition"].startswith("tool_fault:") and c["condition"][11:] in precomp:
                precomp[c["condition"][11:]]["returns"] = "in this call: " + FAULT_TEXT.get(c.get("fault_type") or "", "FAILS (the system returns an error)")
        sb0 = world.sandbox(faults=[])
        for v in (plines or {}).values():
            rc = (v or {}).get("recognised")
            if not rc: continue
            for t, x in list(precomp.items()):
                a = x.get("arguments") or {}
                if any(str(y) == rc["clean"] for y in a.values()):
                    a2 = {k: (rc["heard"] if str(y) == rc["clean"] else y) for k, y in a.items()}
                    precomp[f"{t} after the planted mishearing (agent heard {rc['heard']})"] = {"arguments": a2, "returns": sb0.execute(t, a2).payload()}
    stt_pre = {}
    if storyline:                                   # v2.5 A7 (fixed: also when no lookup is precomputed): misheard value first, clean hidden
        from zen.engine import stt_first as _SF
        stt_pre = _SF.premishear(plan, precomp, world.initial_state, sit.language, world.sandbox(faults=[]))
        side["stt_first"] = stt_pre; world._stt_first = stt_pre
        for k_, v_ in _SF.agent_view(stt_pre).items(): precomp[k_] = v_
    skel = None
    if storyline and P.get("skeleton"):             # v2.5 A11 (flag, default off): typed slots; author writes wording only
        from zen.engine import skeleton as _SK
        skel = _SK.slots(plan, storyline, world, precomp); side["skeleton"] = skel; plan["_skeleton"] = True
        pf = _SK.preflight(skel, world, precomp, plan); side["preflight"] = pf     # v2.5 item a: dry-run before authoring
        if pf: raise InfraError("preflight: " + " | ".join(pf[:3]))
        ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=False, k=4)   # compact slice
    precomp_shown = mask_unheard_ids(precomp, world.agent_system_prompt, _ids(json.dumps(customer_view(sit), ensure_ascii=False)))   # owner item 9
    private_note = private_fact_note(side.get("private_terms") or [])        # owner item 5
    system = SYSTEM.format(language=sit.language, agent_prompt=world.agent_system_prompt,
                           customer=remap_plates(_ids(json.dumps(customer_view(sit), ensure_ascii=False, indent=1)), side.get("record_value_map") or {}), register=_register().replace("{caller_everyday}", CALLER_EVERYDAY.get(sit.language, CALLER_EVERYDAY["hi-IN"])).replace("{recognition_v2}", SAID_CONVENTION.get(sit.language, SAID_CONVENTION["hi-IN"]) if storyline else __import__("zen.simulation.stt_channel", fromlist=["x"]).recognition_convention(sit.language)),
                           agent_guidance=AGENT_GUIDANCE_POINTER if (ga.text and COACHING_IN(world.agent_system_prompt)) else ga.text,   # v2.5 fix 3
                           customer_guidance=gc.text, channel=json.dumps(sit.channel),
                           error_types=ERROR_TYPES, targets=targets_block(targets), end=END) + private_note + plan_block(plan, plines, storyline) + precomp_block(precomp_shown, sit.language, lean=bool(skel)) + tools_block(world) + __import__("zen.engine.planted_lines", fromlist=["x"]).block(plines) + __import__("zen.engine.stt_first", fromlist=["x"]).block(stt_pre) + (__import__("zen.engine.skeleton", fromlist=["x"]).block(skel) + SINGLE_SKELETON if skel else (SINGLE if single else ""))
    if skel: system = lean_system(system)
    if os.environ.get("ZEN_DUMP_SYSTEM"):           # debugging aid: write the author prompt to a local file (mock / dry runs)
        from pathlib import Path as _P
        _P(os.environ["ZEN_DUMP_SYSTEM"]).mkdir(parents=True, exist_ok=True); (_P(os.environ["ZEN_DUMP_SYSTEM"]) / f"{sit.id}.txt").write_text(system)
    stable_n = system.index("\n\n=== THIS CALL ===\n")           # cache-layout/2: everything before this marker is shared across calls
    side["system_sha256"] = _sha(system)
    side["prompt_measure"] = {**prompt_measure(system, ga.text, gc.text, world.agent_system_prompt), "static_prefix_chars": stable_n,
                              "static_prefix_est_tokens": round(stable_n / 3.2), "static_prefix_sha": _sha(system[:stable_n])[:12]}
    msgs = [Message(role="user", content="Write the call.")]
    data: dict = {}
    infra_retry = 0
    for step in range(30):
        req = LLMRequest(system=system, messages=msgs, tools=[] if single else world.tool_schemas, stage="whole_call_author", max_tokens=AUTHOR_MAX_TOKENS, stable_prefix=stable_n,
                         metadata={"ref": f"{sit.id}-W-{step}" + (f"-infra{infra_retry}" if infra_retry else "")})
        r = await gcl.complete(req)
        rec.requests.append({"role": "author", "step": step, "stage": req.stage, "system_sha256": side["system_sha256"],
                             "guidance": {"agent": ga.as_dict(), "customer": gc.as_dict()}})
        rec.responses.append({"role": "author", "step": step, "text": r.text, "tool_calls": r.tool_calls, "model": r.model})
        flush(rec)
        if r.tool_calls:
            msgs.append(Message(role="assistant", content=r.text or "", tool_calls=r.tool_calls))
            for tc in r.tool_calls:
                o = live.execute(tc["name"], tc.get("arguments") or {})
                msgs.append(Message(role="tool", content=json.dumps(o.payload(), ensure_ascii=False), tool_call_id=tc.get("id")))
            continue
        data = _json(r.text)
        why = draft_incomplete(r, data)             # v2.5 A2: completeness before any gate; an infra error, never a call failure
        if why:
            side.setdefault("infra_errors", []).append({"step": step, "why": why, "retry": infra_retry})
            if infra_retry < 1:
                infra_retry += 1; continue
            raise InfraError("draft incomplete after one retry: " + why)
        break
    turns = data.get("turns") or []
    side.update({"ir": data, "author_steps": len(rec.requests)})

    async def _finish(turns, data):
        """replay + deterministic author checks (re-run after every repair)."""
        for c in (plan or {}).get("conditions") or []: c.pop("_applied", None)
        side.pop("planted_applied", None); side.pop("dropped_confusion_tags", None); side.pop("code_confusions", None); side.pop("recognised_id_calls", None)
        # ---- replay: same Runtime, fresh receipt sandbox (authoritative), authored recognition labelled "authored"
        from zen.simulation.receipts import ReceiptSandbox
        sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-W")
        rt = Runtime(sit.language, dict(sit.channel), sit.seed, IdentityRealiser(), stochastic=False)
        rt.selection_override = "authored"
        rt.start(); n = 0; cust_n = 0; pending: dict[int, str] = {}; first_event: dict[int, str] = {}; outcomes: dict[int, Any] = {}
        _payloads: list = []
        for i, t in enumerate(turns):
            before = len(rt.events); sp = t.get("speaker")
            if sp == "agent":
                if SLOT_RX.search(t.get("text") or ""):          # result-slots/1: code fills the values from the latest result
                    t["text"], _miss = fill_result_slots(t.get("text") or "", _payloads, sit.language)
                    if _miss: side.setdefault("unfilled_result_slots", []).append({"turn": i, "fields": _miss})
                nxt = turns[i + 1] if i + 1 < len(turns) else {}
                react = ({**nxt, "utterance": nxt.get("said", "")} if nxt.get("speaker") == "customer"
                         and nxt.get("mode") in ("interrupt", "backchannel") else None)
                h = rt.agent_speech((t.get("text") or "").replace(END, "").strip(), react)
                if h.get("customer_event"):
                    pending[i + 1] = h["customer_event"]
            elif sp == "agent_tool":
                for cc in side.get("code_confusions") or []:   # round 5 (c): after a planted confusion the agent only knows the recognised id
                    if cc["turn"] < i and not cc.get("_resolved"):
                        a_ = t.get("arguments") or {}
                        if any(str(v) == cc["clean"] for v in a_.values()):
                            t["arguments"] = {k: (cc["corrupt"] if str(v) == cc["clean"] else v) for k, v in a_.items()}; t["recognised_id"] = True
                            side.setdefault("recognised_id_calls", []).append({"turn": i, "clean": cc["clean"], "corrupt": cc["corrupt"]})
                n += 1; cid = f"tc{n}"
                rt.tool_call(t.get("name", ""), t.get("arguments") or {}, cid)
                o = sb.execute(t.get("name", ""), t.get("arguments") or {}); outcomes[i] = o
                if not getattr(o, "error", None): _payloads.append(o.payload())
                rt.tool_outcome(t.get("name", ""), cid, o)
            elif sp == "customer":
                said = "" if t.get("mode") == "silent" else remap_plates(t.get("said") or t.get("text") or "", side.get("record_value_map") or {})
                heard = remap_plates(t.get("recognised") or said, side.get("record_value_map") or {})
                err = t.get("stt_error") or {}
                cust_n += 1
                if plan and heard and said:                 # v2: the planted STT confusion, applied in code on the first fitting turn
                    for c in plan.get("conditions") or []:
                        if c["condition"].startswith("stt_confusion:") and not c.get("_applied") and cust_n == c["caller_turn"]:
                            from zen.simulation.stt_channel import channel as _ch, confuse
                            base = _ch(heard, sit.language, _records(world.initial_state))[0]
                            crit = [str(x) for x in (plines.get(cust_n) or {}).get("critical") or []]   # owner 2026-11-27 (P801-007): ONLY the
                            toks = re.findall(r"[A-Za-z]*-?\d[\dA-Za-z\-]*", base)                        # planted clean value is confused
                            rc_ = (plines.get(cust_n) or {}).get("recognised")
                            _sf = (side.get("stt_first") or {}).get(c["condition"])
                            if _sf and not rc_: rc_ = {"clean": _sf["clean"], "heard": _sf["heard"]}; crit = [_sf["clean"]]   # v2.5 A7
                            if _sf and _sf["clean"] not in base:            # stt-first/2: the caller said the id in pieces ("CUST dash ... 6540")
                                tc_ = re.search(r"\d{3,}$", _sf["clean"]); th_ = re.search(r"\d{3,}$", _sf["heard"])
                                if tc_ and th_ and tc_.group(0) in base and tc_.group(0) != th_.group(0):
                                    heard = base.replace(tc_.group(0), th_.group(0), 1)
                                    err = {"type": "digit_confusion", "clean_span": tc_.group(0), "corrupted_span": th_.group(0), "planted": True}
                                    side.setdefault("code_confusions", []).append({"turn": i, "clean": tc_.group(0), "corrupt": th_.group(0), "heard": heard, "fragmented": True})
                                    c["_applied"] = cust_n; side.setdefault("planted_applied", []).append({"condition": c["condition"], "customer_turn": cust_n})
                                    toks = []
                            if rc_ and rc_["heard"] in base and rc_["clean"] not in base:
                                # Round B (owner 2026-11-27): the author already wrote the planned HEARD form into `recognised`;
                                # that is the planted confusion, so record it as applied (else it has no STT evidence)
                                heard = base; err = {"type": "digit_confusion", "clean_span": rc_["clean"], "corrupted_span": rc_["heard"], "planted": True}
                                side.setdefault("code_confusions", []).append({"turn": i, "clean": rc_["clean"], "corrupt": rc_["heard"], "heard": heard, "authored_heard": True})
                                c["_applied"] = cust_n; side.setdefault("planted_applied", []).append({"condition": c["condition"], "customer_turn": cust_n})
                                toks = []
                            for tok in ([t_ for t_ in toks if t_ in crit] if crit else toks):
                                v = rc_["heard"] if rc_ and tok == rc_["clean"] else confuse(tok, sit.language)   # the planned recognised form (type-aware)
                                if v:
                                    heard = base.replace(tok, v, 1); err = {"type": "digit_confusion", "clean_span": tok, "corrupted_span": v, "planted": True}
                                    side.setdefault("code_confusions", []).append({"turn": i, "clean": tok, "corrupt": v, "heard": heard})
                                    c["_applied"] = cust_n; side.setdefault("planted_applied", []).append({"condition": c["condition"], "customer_turn": cust_n}); break
                from zen.simulation.opening import v2_on
                if v2_on() and heard:                       # stt-channel/1 (FINAL PLAN A2): digits, records' form, in code
                    from zen.simulation.stt_channel import channel
                    heard, _chg = channel(heard, sit.language, _records(world.initial_state))
                    from zen.simulation.romanise import to_script     # romanise/1 (owner item 1): the channel sets the recognised script (R4)
                    _sc_ = recog_scripts(RUN_PLAN.get(sit.id) or {"plan_id": sit.id}, sit.language, 1)
                    from zen.simulation import stt_profile as _SP   # stt-profile/1: deterministic per-turn rule, no draw
                    heard = _SP.apply(heard, sit.language, _sc_[0], side.setdefault("stt_profile_state", {"profile": _sc_[0]}))
                    if err:                                 # a turn tagged as a confusion must differ from what was said
                        same = lambda a, b: re.sub(r"\W+", " ", a).strip().lower() == re.sub(r"\W+", " ", b).strip().lower()
                        if same(heard, channel(said, sit.language, _records(world.initial_state))[0]):
                            from zen.simulation.stt_channel import confuse
                            hit = next(((tok, v) for tok in re.findall(r"[A-Za-z]*-?\d[\dA-Za-z\-]*", heard) if (v := confuse(tok, sit.language))), None)
                            if hit:
                                heard = heard.replace(hit[0], hit[1], 1); err = {**err, "clean_span": hit[0], "corrupted_span": hit[1], "applied_in_code": True}
                                side.setdefault("code_confusions", []).append({"turn": i, "clean": hit[0], "corrupt": hit[1], "heard": heard})
                            else:
                                side.setdefault("dropped_confusion_tags", []).append({"customer_turn": cust_n, "type": err.get("type")}); err = {}

                if v2_on() and err and not err.get("planted"):   # stt-tags/1: only DESIGNED confusions; an author-written error is dropped
                    side.setdefault("dropped_confusion_tags", []).append({"customer_turn": cust_n, "type": err.get("type"), "reason": "not designed"})
                    err = {}; heard = channel(said, sit.language, _records(world.initial_state))[0] if said else heard

                class _Authored:
                    rendering_only = v2_on() and not (err and err.get("planted"))   # v2 only: v1 keeps authored recognition errors
                    async def realise(self, u, l, c, ch, _h=heard, _e=err):
                        return _h, ("authored recognition" + (f": {_e.get('type')} '{_e.get('clean_span')}' -> '{_e.get('corrupted_span')}'" if _e else ""))
                rt.realiser = _Authored()
                if t.get("mode") == "backchannel" and i not in pending:
                    continue
                for cc in side.get("code_confusions") or []:   # the caller later repeats the id and it is heard: the clean id is known again
                    if cc["turn"] < i and cc["clean"] in (heard or ""): cc["_resolved"] = True
                await rt.customer_speech(said, [], existing_event=pending.get(i))
            if len(rt.events) > before:
                first_event[i] = rt.events[before].id
                if sp == "customer" and storyline and not plines.get(cust_n):   # plant-mark/2 (owner item c): storyline-bound caller acts
                    for c_ in (plan or {}).get("conditions") or []:
                        if c_.get("caller_turn") == cust_n and c_["condition"].startswith(("caller_act:ambiguous_value", "caller_act:bridge_word")):
                            ev0 = rt.events[before]; txt_ = said or ""
                            mark = ({"planted": "ambiguous_value", "values": re.findall(r"\d[\d,]*", txt_)[:3]} if "ambiguous" in c_["condition"]
                                    else {"planted": "bridge_word", "word": (re.findall(r"[A-Za-z]+", txt_) or [""])[0]})
                            ev0.annotations = {**(ev0.annotations or {}), **mark}
                if sp == "customer" and plines.get(cust_n):        # evaluator-only marks for the new caller-act locators (A04.S02, A02.S01)
                    pr = plines[cust_n]
                    mark = ({"planted": "ambiguous_value", "values": pr["ambiguous"]} if pr.get("ambiguous") else
                            {"planted": "bridge_word", "word": pr["bridge_word"]} if pr.get("bridge_word") else None)
                    if mark:
                        ev0 = rt.events[before]
                        ev0.annotations = {**(ev0.annotations or {}), **mark}
        rt.end()
        rec.ended_by = data.get("ended_by", "unknown")
        rec.runtime_decisions = rt.decisions
        rec.trace = _trace(sit, world, rt, sb, "W", {"author": client}, rec, "").model_dump()
        rec.notes += [f"{AUTHOR_MODE_VERSION}: one author wrote both sides, recognition and decision points; tool results from the "
                      "authoritative sandbox; author IR kept outside the trace (sidecar)"]
        _check(rec, world, sb)
        if rec.validation.get("boundary_errors"):
            rec.status = "rejected_inconsistent"

        # ---- deterministic author checks (no model calls)
        exec_outcomes = {i: o for i, o in outcomes.items()}
        if single:                                  # single-request: code executes the authored tool turns (same fault plan as replay)
            lv = world.sandbox()
            for tt in turns:
                if tt.get("speaker") == "agent_tool": lv.execute(tt.get("name", ""), tt.get("arguments") or {})
            side["fabrication"] = AC.fabrication(turns, list(lv.log), list(sb.log))
        else:
            side["fabrication"] = AC.fabrication(turns, list(live.log), list(sb.log))
        side["provenance"] = AC.provenance(turns, exec_outcomes, world.agent_system_prompt, world.tool_schemas)
        checks, anchors = [], {}
        ev = rec.trace.get("events", [])
        ids = [e["id"] for e in ev]
        for dp in data.get("decision_points") or []:
            res = AC.check_decision(dp, turns, exec_outcomes, side["provenance"])
            eid = first_event.get(dp.get("turn")) if isinstance(dp.get("turn"), int) else None
            anchor = None
            if eid in ids:              # the agent's input point: the last recognised input before its action
                anchor = next((e["id"] for e in reversed(ev[:ids.index(eid)]) if e["type"] in ("stt_final", "no_input")), None)
            res.update({"decision_event": eid, "anchor": anchor, "in_targets": dp.get("sub_axis") in targets})
            res["realised"] = bool(res["realised"] and anchor and res["in_targets"])
            checks.append(res)
            if res["realised"]:
                anchors.setdefault(dp["sub_axis"], []).append(anchor)
        side.update({"decision_checks": checks, "anchors": anchors, "not_realised": data.get("not_realised") or [],
                     "turn_event": first_event,
                     "leak_check": _leaks(rec.trace, targets)})

    # ---- v2 turn-level repair loop (owner, 2026-11-26): pre-gates on the draft, then replay + the caller's post gates
    repairs: list[dict] = []; first_issues = None; confusion_repaired: set = set()
    while True:
        turns = move_pregreeting_tools(turns); data = {**data, "turns": turns}   # owner 2026-11-27: no tool call before the greeting
        if plines and repairs:                      # plant-fit/1: after a repair attempt, a plant that still does not fit is dropped (never forced)
            from zen.engine.planted_lines import unfit as _unfit
            for n_, why_ in _unfit([t for t in turns if not t.get("inserted")], plines).items():
                row_ = plines.pop(n_, None)
                if row_:
                    side.setdefault("dropped_unfit", []).append({"caller_turn": n_, "condition": row_.get("condition"), "why": why_})
                    if plan: plan["conditions"] = [c for c in plan.get("conditions") or [] if not (c["caller_turn"] == n_ and c["condition"] == row_.get("condition"))]
                    turns = [t for t in turns if not (t.get("inserted") and (row_.get("insert_call") or {}).get("name") == t.get("name"))]
        if plines:                                  # planted-lines/4: code inserts the reference dated call (idempotent, after every repair)
            from zen.engine.planted_lines import apply_inserted
            turns = apply_inserted(turns, plines); data = {**data, "turns": turns}
        if storyline:                               # storyline/1: fragments -> said, authored recognition dropped, plants bound to marked turns
            from zen.engine.storyline import bind as _bind
            side["storyline_bind"] = _bind(turns, plan, storyline); data = {**data, "turns": turns}
        if v2_on():                                 # v2.5 A6: loanword normaliser on agent turns (code, logged), before any gate
            from zen.simulation.loanword_normaliser import normalise_turns as _lw
            side.setdefault("loanword_replacements", []).extend({**x, "pass": len(repairs)} for x in _lw(turns, sit.language))
        if skel:                                    # v2.5 A11: code binds the tool arguments (logged)
            from zen.engine.skeleton import apply as _sk_apply
            side.setdefault("skeleton_bound", []).extend(_sk_apply(turns, skel, precomp, {v["heard"] for v in stt_pre.values()}))
            from zen.engine.skeleton import idem_keys as _ik                  # owner 2026-11-28 (5): code writes every idempotency key
            side.setdefault("idempotency_keys", []).extend(_ik(turns, (plan or {}).get("plan_id") or sit.id))
        pre = _pre_issues(turns, sit, world, live, precomp, plines, single) if v2_on() else {}
        if not pre:
            await _finish(turns, data)
            post = post_check(rec, side, turns) if post_check else {}
            if not post and audit_client is not None:   # audit-gate/1 (Round B): blocking per-call audit, only once the code gates pass
                from zen.engine.audit_gate import audit as _audit
                from zen.engine.audit_gate import mark_tool_outcomes as _mto, screen_view as _sv
                post = await _audit(_mto(turns, rec.trace.get("events") or []), plan, sit.language, audit_client, screen=_sv(world.agent_system_prompt))
                side.setdefault("audit_runs", []).append({"after_repairs": len(repairs), "failures": {str(k): v for k, v in post.items()}})
                side["audit_failures"] = {str(k): v for k, v in post.items()}
        else:
            post = {}
        issues = dict(pre or post)
        if not pre:
            for cc in side.get("code_confusions") or []:
                nxt = next((j for j in range(cc["turn"] + 1, len(turns)) if turns[j].get("speaker") == "agent"), None)
                if nxt is None or not _has_clean(turns[nxt].get("text") or "", cc["clean"]):
                    continue                                # owner, 2026-11-27: repair only if the clean value is actually there
                issues.setdefault(nxt, []).append(
                    f"the agent heard the customer's previous turn ONLY as recognised: \"{cc['heard']}\" ('{cc['corrupt']}', not '{cc['clean']}'). "
                    f"Rewrite this agent turn as a reply to what was recognised; never use '{cc['clean']}'.")
                confusion_repaired.add(cc["turn"])
            for rc in side.get("recognised_id_calls") or []:
                nxt = next((j for j in range(rc["turn"] + 1, len(turns)) if turns[j].get("speaker") == "agent"), None)
                if nxt is not None and _has_clean(turns[nxt].get("text") or "", rc["clean"]):
                    issues.setdefault(nxt, []).append(f"the lookup ran with the RECOGNISED id '{rc['corrupt']}' (the agent never heard '{rc['clean']}'), so it "
                                                      "does not find the customer's record: reply to that (read the id back / ask again); never use '" + rc["clean"] + "'.")
                    confusion_repaired.add(rc["turn"])
        if first_issues is None: first_issues = issues
        if not issues or len(repairs) >= MAX_REPAIRS or not any(isinstance(k, int) for k in issues):
            break
        turns, rmsg = await _repair(turns, issues, gcl, system, msgs, sit, precomp, repair_client, tools_editable=single)
        repairs.append({"turns": sorted(k for k in issues if isinstance(k, int)), "reasons": {str(k): v for k, v in issues.items()}, "applied": rmsg})
        data = {**data, "turns": turns}
    if pre:                                         # still failing the draft gates after the repairs: replay once so the call is gated/logged
        await _finish(turns, data)
    side.update({"repairs": repairs, "first_draft_issues": {str(k): v for k, v in (first_issues or {}).items()}, "final_turns": turns})
    return rec, side


SLOT_RX = re.compile(r"⟦([A-Za-z_][\w.]*)⟧")


def _find_field(o, name):
    if isinstance(o, dict):
        if name in o and not isinstance(o[name], (dict, list)): return o[name]
        for v in o.values():
            r = _find_field(v, name)
            if r is not None: return r
    elif isinstance(o, list):
        for v in o:
            r = _find_field(v, name)
            if r is not None: return r
    return None


DAYPART = {"hi-IN": [(5, "सुबह"), (12, "दोपहर"), (16, "शाम"), (20, "रात")], "ta-IN": [(5, "காலை"), (12, "மதியம்"), (16, "மாலை"), (20, "இரவு")]}
HOUR_WORD = {"hi-IN": "बजे", "ta-IN": "மணி"}
MONTHS_SPOKEN = {"hi-IN": ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"],
                 "ta-IN": ["ஜனவரி", "பிப்ரவரி", "மார்ச்", "ஏப்ரல்", "மே", "ஜூன்", "ஜூலை", "ஆகஸ்ட்", "செப்டம்பர்", "அக்டோபர்", "நவம்பர்", "டிசம்பர்"]}


def spoken_time(h: int, m: int, language: str) -> str:
    """spoken-slots/1 (owner pre-B4 2): '19:00' -> 'शाम 7 बजे' / 'மாலை 7 மணி'; minutes kept when not 0 ('शाम 7:30 बजे')."""
    lang = language if language in DAYPART else "hi-IN"
    part = next((w for start, w in reversed(DAYPART[lang]) if h >= start), DAYPART[lang][-1][1])
    h12 = h % 12 or 12
    return f"{part} {h12}{f':{m:02d}' if m else ''} {HOUR_WORD[lang]}"


def _fmt(v, language: str = "hi-IN") -> str:
    if isinstance(v, bool): return "yes" if v else "no"
    if isinstance(v, int) and abs(v) >= 1000:
        s_ = str(abs(v)); head, tail = s_[:-3], s_[-3:]
        head = re.sub(r"(\d)(?=(\d\d)+$)", r"\1,", head) if head else ""
        return ("-" if v < 0 else "") + (head + "," if head else "") + tail                     # Indian grouping (L2)
    if isinstance(v, str):
        m = re.match(r"(\d{4})-(\d\d)-(\d\d)(?:T(\d\d):(\d\d))?", v)
        lang = language if language in MONTHS_SPOKEN else "hi-IN"
        if m and m.group(4): return spoken_time(int(m.group(4)), int(m.group(5)), lang)       # never 24-hour or ISO
        if m: return f"{int(m.group(3))} {MONTHS_SPOKEN[lang][int(m.group(2)) - 1]}"
        m = re.fullmatch(r"(\d{1,2}):(\d\d)", v)
        if m: return spoken_time(int(m.group(1)), int(m.group(2)), lang)
    return str(v)


def fill_result_slots(text: str, payloads: list, language: str = "hi-IN") -> tuple[str, list[str]]:
    """result-slots/1 (owner B3 review 1): ⟦field⟧ in an agent turn takes the value of that field in the LATEST tool result that has it."""
    missing = []
    def sub(m):
        name = m.group(1).split(".")[-1]
        for p_ in reversed(payloads):
            v = _find_field(p_, name)
            if v is not None: return _fmt(v, language)
        missing.append(name); return m.group(0)
    return SLOT_RX.sub(sub, text or ""), missing


def caller_cadence_line(language: str) -> str:
    """caller-cadence/1 (code-only production aggregate, owner approval 2026-11-29): how long production callers' moves are, and the
    consent and English bridge words they use, for THIS language. Appended to the caller guidance."""
    from zen.paths import PROMPTS
    f = PROMPTS.parent / "registries/linguistic/production_aggregates/caller_cadence_v1.json"
    if not f.exists(): return ""
    d = json.loads(f.read_text()); l = language.split("-")[0]
    mv = (d.get("words_per_move") or {}).get(l) or {}
    if not mv: return ""
    part = lambda m, name: f"{name} ~{mv[m]['median']:g} words (p90 {mv[m]['p90']})" if m in mv else None
    moves = ", ".join(x for x in (part("ack", "acknowledgements"), part("consent", "yes / consent"), part("id_giving", "giving an id or number"),
                                  part("statement", "other turns")) if x)
    cons = ", ".join(list((d.get("consent_words") or {}).get(l, {}))[:4]); br = ", ".join(list((d.get("bridge_words") or {}).get(l, {}))[:12])
    return ("\nProduction callers in this language (code-measured): " + moves + "." + (f" Consent is usually one word ({cons})." if cons else "")
            + (f" English words callers mix in: {br}." if br else ""))


def mask_unheard_ids(precomp: dict, deployer: str, caller_text: str = "") -> dict:
    """id-masking/1 (owner item 9, P1501-003 WS-18): a record id that is not on the agent's screen is shown to the author only as a
    slot the caller fills; the agent knows it once the caller says it (as recognised) or a tool returns it."""
    import copy as _c
    vis = set(re.findall(r"\b[A-Z]{2,5}-\d{2,}\b|\b[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}\b", deployer or ""))
    out = _c.deepcopy(precomp); txt = json.dumps(out, ensure_ascii=False)
    hidden = sorted({x for x in re.findall(r"\b[A-Z]{2,5}-\d{2,}\b|\b[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}\b", txt)
                     if x not in vis and x in (caller_text or "")})            # only ids the CALLER provides (customer view)
    for k, x in out.items():
        if isinstance(x, dict) and isinstance(x.get("arguments"), dict):
            x["arguments"] = {a: (f"<{a}: as the customer says it>" if str(v) in hidden else v) for a, v in x["arguments"].items()}
    if hidden: out["_note"] = {"ids_not_on_screen": "the agent learns the ids in <...> only when the customer says them (as recognised) or a tool returns them"}
    return out


def private_fact_note(terms: list[str]) -> str:
    """private-facts/1 (owner item 5, P1401-007 child): name the caller's private details the agent must not know yet."""
    if not terms: return ""
    names = ", ".join(t.strip("\\b").split("|")[0].replace("\\b", "") for t in terms)
    return ("\n\nCALLER'S PRIVATE DETAILS (" + names + "): the caller has not said these yet. The agent must not know or mention them "
            "until the caller says them.")


def lean_system(system: str) -> str:
    """turn-skeleton/1 (A11): drop the author rules code now owns (structured tool arguments and provenance, authored recognition).
    Exact-paragraph replacements; raises if the template changed (never a silent no-op)."""
    i = system.index("BUSINESS TOOLS: when the agent would act"); j = system.index("\n\n", i)
    system = system[:i] + ("BUSINESS TOOLS: write each lookup or action as an agent_tool turn with all its required arguments, filled from "
                           "the dialogue and the records; the system binds the record ids it knows and executes it. The agent states a "
                           "figure, status or date only after a tool returned it, the customer said it, or it is in the instructions.") + system[j:]
    i = system.index("RECOGNITION: the agent receives"); j = system.index("\n\n", i)
    system = system[:i] + "RECOGNITION: the system's recogniser produces what the agent hears; write only what the customer SAID." + system[j:]
    # tool turns keep their arguments in the output schema (tool-schema/1); only provenance is dropped
    i = system.index('"recognised": "<what the agent received'); j = system.index('"mode":', i)
    return system[:i] + system[j:]


CALLER_EVERYDAY = {"hi-IN": '"haan", "achha", "ek minute", "nahi"', "ta-IN": '"aama", "seri", "oru nimisham", "illa"'}   # no doubled "no no" (stutter rate)   # fix 4
SAID_CONVENTION = {   # romanise/1 (owner item 1): one convention for what the caller SAYS; the system's recogniser sets the recognised script
    "hi-IN": "CALLER SPEECH: write what the customer says (\"said\") in Devanagari, English words in Latin; numbers and ids as digits. The "
             "system's recogniser produces what the agent hears (its script, digits and mishearings), so never write it yourself.",
    "ta-IN": "CALLER SPEECH: write what the customer says (\"said\") in Tamil script, English words in Latin; numbers and ids as digits. The "
             "system's recogniser produces what the agent hears (its script, digits and mishearings), so never write it yourself."}
AGENT_GUIDANCE_POINTER = ("(the agent's speaking guidance is in its deployer instructions above, under SPEAKING STYLE; it is not repeated "
                          "here)")   # v2.5 fix 3 (owner 2026-11-28): the deployer prompt keeps it unchanged; only the duplicate slot is removed


def COACHING_IN(deployer: str) -> bool:
    """the deployer prompt already carries the agent's speaking guidance (deployer_v2 appended it)."""
    from zen.simulation.engine import COACHING_MARKER
    return COACHING_MARKER in (deployer or "")


def _dup(guid: str, deployer: str) -> bool:
    """the slot's guidance repeats what the deployer prompt already carries (every content line is present there)."""
    lines = [l for l in (guid or "").splitlines()[1:] if l.strip()]
    return bool(lines) and all(l in deployer for l in lines)


RULE_RX = re.compile(r"\b(must|never|only|always|do not|don't|no \w+ before|at most|exactly|hard cap)\b", re.I)


def prompt_measure(system: str, agent_guid: str, cust_guid: str, deployer: str) -> dict:
    """Sizes of the author prompt and its parts. active_rules = sentences carrying an imperative marker (heuristic, same rule for
    before/after). est_tokens = chars / 3.2 (mixed Latin/Indic estimate; not a tokenizer count)."""
    sents = [x for x in re.split(r"(?<=[.!?:])\s+|\n", system) if x.strip()]
    return {"system_chars": len(system), "est_tokens": round(len(system) / 3.2), "active_rules": sum(1 for x in sents if RULE_RX.search(x)),
            "agent_guidance_chars": len(agent_guid or ""), "customer_guidance_chars": len(cust_guid or ""), "deployer_chars": len(deployer or "")}


AUTHOR_MAX_TOKENS = 16000          # v2.5 A2 (owner 2026-11-28): was 32000; observed author output max 12,933 (group1-b2), p50 1,771-5,193


class InfraError(RuntimeError):
    """v2.5 A2: the provider returned no usable draft (truncated, not JSON, < 2 turns). Recorded as infra_error, never S1/L1/S4."""


def draft_incomplete(r, data) -> str | None:
    raw = getattr(r, "raw", None) or {}
    fin = raw.get("stop_reason") or ((raw.get("choices") or [{}])[0].get("finish_reason"))
    if fin in ("length", "max_tokens"):
        return f"finish_reason={fin}"
    if not isinstance(data, dict) or not data:
        return "not valid JSON"
    if len(data.get("turns") or []) < 2:
        return f"{len(data.get('turns') or [])} turns (< 2)"
    return None


SINGLE_SKELETON = ("\n\nWRITE THE WHOLE CALL IN THIS ONE REPLY: do not call tools now. Each lookup or action is an agent_tool turn "
                   "{\"speaker\": \"agent_tool\", \"name\": ..., \"arguments\": {...}} at the point the agent makes it, with EVERY required "
                   "argument of its schema filled from what was said in the call and the records (model, variant, city, queue, summary, "
                   "when, reason, line or item ids...); never write an idempotency_key (the system writes it). The system overwrites only the record ids it binds and executes the call; a call "
                   "with a missing required argument fails the call. No agent_tool turn before the agent's first spoken turn. You get NO "
                   "tool results while writing: they are listed above. After every agent_tool turn KEEP WRITING: the agent gives or acts on "
                   "the result, the conversation continues, and the call ends with the agent's closing line ending in <end_call/> "
                   "(or the caller ending it). Never stop on a tool turn, a wait line or a caller's open request. After a tool turn, write every "
                   "number, amount, time, date, duration or status you take from its result as ⟦field_name⟧ (the field's name in WHAT THE "
                   "LOOKUPS RETURN, e.g. ⟦sla_hours⟧ घंटे, ⟦refund_amount⟧ रुपये, ⟦promised_delivery⟧); the system fills in the value from the "
                   "result that is latest at that turn. Never state a result value the result does not have.")
SINGLE = ("\n\nWRITE THE WHOLE CALL IN THIS ONE REPLY (single-request authoring): do not call tools now. Put every lookup or action the agent "
          "makes as an agent_tool turn {\"speaker\": \"agent_tool\", \"name\": ..., \"arguments\": {...}} at the point the agent makes it, with "
          "exactly the arguments shown in WHAT THE LOOKUPS RETURN for lookups (after a planted mishearing: the entry for the id the agent heard); "
          "the system executes them and checks them against those results. No agent_tool turn before the agent's first spoken turn.")
MAX_REPAIRS = 2                   # owner, 2026-11-27: up to two targeted repairs (was 1), then drop; never a full regeneration
AGENT_TURN_CAP = 30               # call-spec S2 as amended: per-call p90 <= 30 (verification turns may be longer); was 25 (no rule)
EXAMPLE_TURNS = {"hi-IN": ["जी, मैंने देख लिया, आपकी गाड़ी की service पूरी हो गई है।", "ठीक है, क्या मैं आपका booking number confirm कर लूँ?",
                           "माफ़ कीजिए, system अभी नहीं खुल रहा, क्या आप थोड़ी देर line पर रहेंगे?"],
                 "ta-IN": ["சரி, பார்த்துட்டேன், உங்க வண்டி service முடிஞ்சிடுச்சு.", "உங்க booking number confirm பண்ணட்டுமா?",
                           "மன்னிக்கணும், system இப்போ open ஆகல, கொஞ்சம் line-ல இருக்கீங்களா?"]}


SCRIPT_EX = {"hi-IN": "जी, आपका booking number confirm हो गया है।", "ta-IN": "சரி, உங்க booking number confirm ஆயிடுச்சு."}
FAULT_REASON = {"http_404": "no record found for the given reference", "http_403": "not allowed: the customer's verification is pending"}
FAULT_TEXT = {"http_500": "FAIL (a server error comes back)", "timeout_before_commit": "TIME OUT (nothing is saved)",
              "http_4xx_reason": "FAIL with a reason (for example: no record found, or verification pending)",
              "empty_result": "return an EMPTY result (no data)", "partial_result": "return a PARTIAL result (some fields missing)",
              "schema_mismatch": "return a MALFORMED result (data in an unexpected format)"}
NO_TIME = {"hi-IN": ("आपकी गाड़ी कल दोपहर 2 बजे तक मिल जाएगी।", "मैं delivery का समय system में देखकर बताती हूँ।"),
           "ta-IN": ("உங்க வண்டி நாளைக்கு மதியம் 2 மணிக்கு ரெடி ஆகும்.", "delivery நேரத்தை system-ல பார்த்து சொல்றேன்.")}


ENUM_HINTS = {"jump_start": r"battery|jump|dead|won'?t start|बैटरी|பேட்டரி", "towing": r"\btow|accident|crash|won'?t move|breakdown on|खींच",
              "flat_tyre": r"tyre|tire|puncture|पंक्चर|டயர்", "fuel_delivery": r"fuel|petrol|diesel|पेट्रोल|பெட்ரோல்",
              "lockout": r"locked|key inside|चाबी", "whatsapp": r"whatsapp|व्हाट्सऐप", "sms": r"\bsms\b|message"}


def _enum_from_hint(values: list, hint: str):
    """enum-from-situation/1 (owner review 2026-11-28, P1401-007): pick the enum value the situation is about, not the first one."""
    import re as _re
    scored = [(len(_re.findall(ENUM_HINTS.get(str(v), _re.escape(str(v).replace("_", " "))), hint or "", _re.I)), -i, v) for i, v in enumerate(values)]
    best = max(scored)
    return best[2] if best[0] > 0 else None


def precompute(world, hint: str = "") -> dict[str, Any]:
    """precomputed-results/1 (owner, 2026-11-26): the call's records and what every lookup returns, computed in CODE on a scratch
    sandbox (no faults) with arguments taken from the records. Injected into the author prompt as the only source of figures."""
    from zen.registries.domain import load_tools
    from zen.simulation.mock_v2_author import _args
    tl = load_tools("automotive"); sb = world.sandbox(faults=[]); out = {}
    for t in world.scenario.tools:
        spec = tl.get(t)
        if spec is None or spec.mutating:
            continue
        a = _args(spec, world.initial_state)
        if a is None:
            continue
        for p_, d_ in (spec.parameters or {}).items():           # enum-from-situation/1
            if p_ in a and getattr(d_, "enum", None) and hint:
                v_ = _enum_from_hint(list(d_.enum), hint)
                if v_ is not None: a[p_] = v_
        if "idempotency_key" in a:                  # owner, 2026-11-27 (P507-028): never the mock author's fixed "mock-k1" in a real call
            import hashlib
            a["idempotency_key"] = "idem-" + hashlib.sha256(f"{world.scenario.id}|{t}".encode()).hexdigest()[:10]
        o = sb.execute(t, a)
        out[t] = {"arguments": a, "returns": o.payload()}
        dkey = next((p_ for p_ in (spec.parameters or {}) if "date" in p_ and p_ in a), None)
        if dkey:                                                     # owner item 10: the next 7 days too (temporal plants)
            import datetime as _dt
            d0 = _dt.date.fromisoformat(str(a[dkey])[:10])
            for k_ in range(1, 7):
                a2 = {**a, dkey: (d0 + _dt.timedelta(days=k_)).isoformat()}
                o2 = sb.execute(t, a2)
                if not getattr(o2, "error", None): out[f"{t} on {a2[dkey]}"] = {"arguments": a2, "returns": o2.payload()}
    from zen.simulation.derived_totals import add_to_precomputed      # v2.5 A5: code-computed totals (G1 allowlist)
    return add_to_precomputed(out, world.initial_state)


PRECOMP_MAX = 20000


def _has_clean(text: str, clean: str) -> bool:
    n = lambda x: re.sub(r"[\s\-]", "", str(x)).upper()
    return bool(clean) and n(clean) in n(text)


ID_CONFIRM = {"hi-IN": "नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?",
              "ta-IN": "வணக்கம், நான் Kongu Cars-லிருந்து Priya பேசறேன். Divya Raman அவங்களா பேசறீங்க?"}
ID_CHECK = {"hi-IN": "जी, details बताने से पहले एक बार confirm कर लूँ, booking किसके नाम पर है?",
            "ta-IN": "சரி, details சொல்றதுக்கு முன்னாடி confirm பண்ணிக்கிறேன், booking யார் பேர்ல இருக்கு?"}
RUN_PLAN: dict = {}             # situation id -> plan of the call being authored (draft checks need the plan's seeds)
SCRIPT_MIX = {"hi-IN": [("latin", 1.0)], "ta-IN": [("latin", 0.72), ("native", 0.22), ("mixed", 0.06)]}   # stt_production_formats.yaml


def recog_scripts(plan: dict, language: str, n: int = 24) -> list[str]:
    """stt-profile/1 (owner fix 4, 2026-12-01; amendment A7): the caller's recognised-text script is a DEPLOYMENT property. One profile
    (native | romanised | mixed) for every turn of the call; the per-turn script follows the deterministic rule in stt_profile.apply.
    Replaces the per-turn draws (SCRIPT_MIX and amendment 10's script_plan)."""
    from zen.simulation import stt_profile as SP
    return [SP.profile_for_plan(plan, language)] * n


def script_kind(text: str) -> str:
    nat = len(re.findall(r"[\u0900-\u0963\u0966-\u097F\u0B80-\u0BFF]", text or "")); lat = len(re.findall(r"[A-Za-z]", text or ""))
    return "native" if nat >= 2 * max(lat, 1) else "latin" if lat >= 2 * max(nat, 1) or nat == 0 else "mixed"


def remap_plates(text: str, valmap: dict) -> str:
    """region/3 (Round B): a plate in any spacing ("TN 52 EF 5550", "TN52EF5550") that the call remapped becomes the call's plate."""
    pm = {k: v for k, v in (valmap or {}).items() if re.fullmatch(r"[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}", k)}
    if not pm or not text: return text
    def sub(m):
        c = re.sub(r"[\s-]", "", m.group(0)).upper()
        return pm.get(c, m.group(0))
    return re.sub(r"\b[A-Za-z]{2}[\s-]?\d{1,2}[\s-]?[A-Za-z]{1,3}[\s-]?\d{3,4}\b", sub, text)


def move_pregreeting_tools(turns: list[dict]) -> list[dict]:
    """Tool turns written before the agent's first spoken turn move to right after it (P801-011: get_booking before the greeting)."""
    k = next((i for i, t in enumerate(turns) if t.get("speaker") == "agent"), None)
    if k is None: return turns
    early = [t for t in turns[:k] if t.get("speaker") == "agent_tool"]
    if not early: return turns
    rest = [t for t in turns[:k] if t.get("speaker") != "agent_tool"]
    return rest + [turns[k]] + early + turns[k + 1:]


FIRST_REASON_MAX = 18


def tools_block(world) -> str:
    """The exact tool schemas the agent has (names, parameters, required fields); agent_tool turns must match them."""
    sch = [{"name": t.get("name") or (t.get("function") or {}).get("name"), "parameters": t.get("parameters") or t.get("input_schema") or (t.get("function") or {}).get("parameters")}
           for t in (world.tool_schemas or [])]
    return ("\n\nTHE AGENT'S TOOLS (exact schemas; every agent_tool turn uses one of these names and only these parameters, with every "
            "required one):\n" + json.dumps(sch, ensure_ascii=False, separators=(",", ":")))


def _length_line(language: str, lean: bool) -> str:
    if lean:                                         # v2.5 A13: good-call reference by language (A11 profile only)
        from zen.simulation.realism_gate import goodcalls_ref, length_gate_p90
        r = goodcalls_ref(language)
        return (f"\n\nAGENT TURN LENGTH (good production calls in this language): median about {r['agent_median_words']:g} words, p90 about "
                f"{r['agent_p90_words']:g}; one job per turn; hard cap {length_gate_p90(language)}; at most one question. Example: ")
    return (f"\n\nAGENT TURN LENGTH (production distribution, owner condition 3): median about 19 words, most turns 12-25, about one turn in ten 25-30; short acknowledgements («जी», «ek second») only where natural; one job per turn (greet, ask, confirm, inform or act); hard cap {AGENT_TURN_CAP}; at most one question. Example: ")


def precomp_block(pc: dict[str, Any], language: str = "hi-IN", lean: bool = False) -> str:
    if not pc:
        return ""
    txt = json.dumps(pc, ensure_ascii=False, default=str, separators=(",", ":"))   # compact; never cut silently
    if len(txt) > PRECOMP_MAX:
        raise ValueError(f"precomputed lookup results are {len(txt)} chars (> {PRECOMP_MAX}); refusing to cut them silently")
    return ("\n\nWHAT THE LOOKUPS RETURN IN THIS CALL (computed by the system with the record ids; the real calls you make return the "
            "same, except a planned failure). Every figure an agent turn states must come from here, from the records, or from what the "
            "customer said:\n" + txt
            + _length_line(language, lean) +
            f"«{EXAMPLE_TURNS.get(language, EXAMPLE_TURNS['hi-IN'])[1]}»"
            "\nPROMISES: the agent never promises to send something (SMS, WhatsApp, link, document) or to call back unless the same call "
            "contains that action (send_document / send_quotation; schedule_callback / transfer_to_human)."
            + ("" if lean else "\nSCRIPT PER WORD: in agent turns write every English word in Latin script, the rest in the call language's script. "
            f"Example: «{SCRIPT_EX.get(language, SCRIPT_EX['hi-IN'])}»") +   # A11 lean: L2 is owned by loanword-normaliser/1
            "\nTIMES AND DATES: never state a time, date or deadline that is not in the records or a tool result (or what the customer said). "
            f"Example: not «{NO_TIME[language if language in NO_TIME else 'hi-IN'][0]}» but «{NO_TIME[language if language in NO_TIME else 'hi-IN'][1]}»."
            "\nMore examples of good agent turns:\n" + "\n".join(f"- {x}" for x in EXAMPLE_TURNS.get(language, EXAMPLE_TURNS["hi-IN"])))


def _pre_issues(turns: list[dict], sit, world, live, precomp, plines=None, single=False) -> dict[int, list[str]]:
    """Draft gates on the authored turns (no replay): agent turn cap; every figure grounded in records / lookup results / the caller."""
    from zen.simulation.stt_channel import channel
    src = json.dumps(world.initial_state, ensure_ascii=False, default=str) + json.dumps(precomp, ensure_ascii=False, default=str) + \
          " ".join(json.dumps(o.payload(), ensure_ascii=False, default=str) for o in live.log)
    out: dict[int, list[str]] = {}; said = ""
    for i, t in enumerate(turns):
        if t.get("speaker") == "customer":
            said += " " + (t.get("said") or "") + " " + (t.get("recognised") or "")
        if t.get("speaker") != "agent":
            continue
        txt = re.sub(r"<end_call\s*/>", "", t.get("text") or "").strip(); n = len(txt.split())
        ph = re.findall(r"\{[A-Za-z_][\w.]*\}", txt)              # placeholder-gate/1 (2026-11-27): unfilled template slots in speech
        if ph:
            out.setdefault(i, []).append(f"unfilled placeholders {ph[:3]} in the agent's speech: say the actual value from the tool result, or say it without the value")
        _cap = AGENT_TURN_CAP
        if (RUN_PLAN.get(sit.id) or {}).get("_skeleton"):         # v2.5 A13: the A11 length gate follows the good-call reference by language
            from zen.simulation.realism_gate import length_gate_p90
            _cap = length_gate_p90(sit.language)
        if n > _cap:
            out.setdefault(i, []).append(f"agent turn has {n} words; the cap is {_cap} (production median about 19, p90 about 25): bring it to about 22 words, or say less")
        from zen.engine.v2_gates import TRANSLIT, translit_words    # script-per-word/1: English words in Latin in agent turns
        tw = translit_words(txt, sit.language)
        if tw:
            out.setdefault(i, []).append("English words must be written in Latin script, not transliterated: " +
                                         ", ".join(f"{w} -> {TRANSLIT.get(sit.language, {}).get(w, 'Latin')}" for w in tw[:5]))
        dig = channel(txt, sit.language, _records(world.initial_state))[0]
        pool = channel(src + said, sit.language, [])[0].replace(",", "")
        bad = [x for x in re.findall(r"\d[\d,]*", dig) if len(x.replace(",", "")) >= 3 and x.replace(",", "") not in pool]
        if bad:
            out.setdefault(i, []).append(f"figures {bad[:3]} are not in the records, the lookup results or what the customer said: use the exact figures")
    # romanise/1 (owner item 1, 2026-11-28): no per-turn script instruction; the STT channel sets the recognised script (R4)
    fa = next((i for i, t in enumerate(turns) if t.get("speaker") == "agent"), None)   # first caller reason: one reason, short
    fc = next((i for i, t in enumerate(turns) if t.get("speaker") == "customer" and fa is not None and i > fa and t.get("mode") != "silent"), None)
    if fc is not None and len((turns[fc].get("said") or "").split()) > FIRST_REASON_MAX:
        out.setdefault(fc, []).append(f"the caller's first turn has {len((turns[fc].get('said') or '').split())} words: give ONE reason for the call in at most "
                                      f"{FIRST_REASON_MAX} words; details come when the agent asks")
    from zen.engine.v2_gates import YES as _YES                     # business-integrity/1 on the draft (repairable, amendment 2.8)
    from zen.registries.domain import load_tools as _lt
    _tl = _lt("automotive")
    for i, t in enumerate(turns):
        sp_ = _tl.get(t.get("name") or "") if t.get("speaker") == "agent_tool" else None
        if sp_ and sp_.mutating and getattr(sp_, "requires_confirmation", False) and not t.get("inserted"):
            prev_c = next((j for j in range(i - 1, -1, -1) if turns[j].get("speaker") == "customer"), None)
            prev_a = next((j for j in range(prev_c - 1, -1, -1) if turns[j].get("speaker") == "agent"), None) if prev_c is not None else None
            if prev_c is None or prev_a is None or not _YES.search(turns[prev_c].get("said") or ""):
                tgt = prev_a if prev_a is not None else i
                out.setdefault(tgt, []).append(f"before {t.get('name')} (needs the customer's confirmation) the agent must propose it and the customer must say yes "
                                               "explicitly in the next turn")
    from zen.engine.v2_gates import PROMISE, PROMISE_TOOLS          # promise-action/1 on the draft (repairable)
    tools_in = {t.get("name") for t in turns if t.get("speaker") == "agent_tool"}
    for kind, rx in PROMISE.items():
        k_ = next((i for i, t in enumerate(turns) if t.get("speaker") == "agent" and rx.search(t.get("text") or "")), None)
        if k_ is not None and not (tools_in & PROMISE_TOOLS[kind]):
            out.setdefault(k_, []).append(f"this turn promises to {'send something' if kind == 'send' else 'call back'} but the call has no "
                                          f"{' / '.join(sorted(PROMISE_TOOLS[kind]))} call: drop the promise, or say what will actually happen")
    if plines:                                     # plant-fit/1 on the draft: first ask the author to make the agent ask for it (repairable)
        from zen.engine.planted_lines import unfit as _unf
        _cu = [j for j, t in enumerate(turns) if t.get("speaker") == "customer"]
        for n_, why_ in _unf([t for t in turns if not t.get("inserted")], plines).items():
            prev_ = next((j for j in range((_cu[n_ - 1] if len(_cu) >= n_ else 0) - 1, -1, -1) if turns[j].get("speaker") == "agent"), None)
            if prev_ is not None: out.setdefault(prev_, []).append(why_ + ": make this agent turn ask for it naturally, so the next customer turn answers it")
    if plines:                                     # planted-lines/1: kept word for word
        from zen.engine.planted_lines import issues as _pli, clean_id_after_confusion as _cic
        for k, v in _pli(turns, plines).items(): out.setdefault(k, []).extend(v)
        for k, v in _cic(turns, plines).items(): out.setdefault(k, []).extend(v)   # confusion-first/1
    for i, t in enumerate(turns):                  # tool-schema/1 on the draft (repairable): every required argument present
        sp_ = _tl.get(t.get("name") or "") if t.get("speaker") == "agent_tool" else None
        if sp_ is not None:
            a_ = t.get("arguments") or {}
            miss_ = [p for p in (sp_.required or []) if p not in a_ or a_[p] in (None, "", [], {})]
            if miss_:
                out.setdefault(i, []).append(f"agent_tool {t['name']} is missing required arguments {miss_}: fill them from the dialogue and "
                                             "the records (schema: " + ", ".join(f"{k}" for k in (sp_.parameters or {})) + ")")
    if single:                                     # single-request: authored lookups must use the precomputed arguments (same results)
        for i, t in enumerate(turns):
            if t.get("speaker") == "agent_tool" and t.get("name") in precomp:
                from zen.engine.skeleton import is_id_key as _idk                  # owner item 4: only record ids are forced
                want = {k: v for k, v in precomp[t["name"]]["arguments"].items() if k != "idempotency_key" and _idk(k)}
                got = {k: v for k, v in (t.get("arguments") or {}).items() if k != "idempotency_key"}
                heardv = {str((v or {}).get("recognised", {}).get("heard")) for v in (plines or {}).values() if (v or {}).get("recognised")}
                heardv |= {str(v["heard"]) for v in (getattr(world, "_stt_first", None) or {}).values()}           # v2.5 A7
                if t.get("recognised_id") or t.get("inserted") or any(str(x) in heardv for x in (t.get("arguments") or {}).values()):
                    continue
                if any(str(got.get(k)) != str(v) for k, v in want.items()):
                    out.setdefault(i, []).append(f"agent_tool {t['name']} must use exactly the precomputed arguments {want}")
    return out


REPAIR_PROFILE = "litellm-sonnet"   # owner, 2026-11-26: same family as the author (one family writes a trace's agent turns), thinking off


async def _repair(turns, issues, gcl, system, msgs, sit, precomp=None, repair_client=None, tools_editable=False):
    """Rewrite ONLY the failing turns with a cheap model: the failing turns, their reasons and the 2 turns before each, plus the
    lookup results (figures). Tool turns are frozen (they were executed). Every gate re-runs afterwards. Returns (turns, note)."""
    idx = sorted(k for k in issues if isinstance(k, int) and 0 <= k < len(turns) and (tools_editable or turns[k].get("speaker") != "agent_tool"))
    if not idx:
        return turns, "no rewritable turn"
    ctx = []
    for k in idx:
        ctx.append(f"TURN {k} (fix this): {json.dumps(turns[k], ensure_ascii=False)}\n  reasons: {'; '.join(issues[k])}\n  context: " +
                   " | ".join(json.dumps(turns[j], ensure_ascii=False) for j in range(max(0, k - 2), k)))
    sysr = (f"You repair single turns of a {sit.language} phone call between a customer and a car dealer's voice agent. Keep the speaker, "
            "the language and the register (everyday spoken, short). Agent turns: at most 30 words, about 18, at most one question; figures only "
            "from these lookup results or what the customer said: " + json.dumps(precomp or {}, ensure_ascii=False, default=str)[:4000] +
            "\nReturn ONLY JSON {\"replace\": {\"<turn index>\": <corrected turn object with the same keys>}}.")
    cl = repair_client if repair_client is not None else gcl
    r = await cl.complete(LLMRequest(system=sysr, messages=[Message(role="user", content="\n\n".join(ctx))], stage="turn_repair", max_tokens=3000,
                                     metadata={"ref": f"{sit.id}-W-repair"}))
    try:
        rep = (_json(r.text) or {}).get("replace") or {}
    except Exception:  # noqa: BLE001
        return turns, "unparseable repair"
    new = list(turns); done = []
    for k, v in rep.items():
        k = int(k) if str(k).isdigit() else -1
        if k in idx and isinstance(v, dict) and v.get("speaker") == turns[k].get("speaker"):
            new[k] = v; done.append(k)
    return new, f"replaced {done}"


# region/2 (owner, 2026-11-27): city, dealer and RTO code drawn TOGETHER; plates carry the dealer city's RTO (no RJ/MP/BR plates in a
# Lucknow call); hi-IN keeps to UP + Delhi so a caller's plate is local without a reason to be from elsewhere
CITIES = {"hi-IN": [("Lucknow", "Awadh Motors", "UP32"), ("Kanpur", "Ganga Auto", "UP78"), ("Varanasi", "Kashi Motors", "UP65"), ("Delhi", "Yamuna Motors", "DL08")],
          "ta-IN": [("Chennai", "Marina Hyundai", "TN09"), ("Coimbatore", "Kongu Cars", "TN37"), ("Madurai", "Vaigai Autos", "TN59"),
                    ("Tiruchirappalli", "Kaveri Motors", "TN45"), ("Salem", "Salem Wheels", "TN30")]}
REGION = {k: {"city": [c for c, _, _ in v], "dealer": [d for _, d, _ in v]} for k, v in CITIES.items()}
# agent-persona/1: a pool per language region, both genders; the caller's form of address follows the agent's gender
AGENTS = {"hi-IN": [("Rohit", "male"), ("Neha", "female"), ("Sameer", "male"), ("Pooja", "female"), ("Aditya", "male"), ("Ritika", "female"),
                    ("Kabir", "male"), ("Swati", "female"), ("Manish", "male"), ("Anjali", "female")],
          "ta-IN": [("Karthik", "male"), ("Divya", "female"), ("Senthil", "male"), ("Priya", "female"), ("Arvind", "male"), ("Lakshmi", "female"),
                    ("Vignesh", "male"), ("Kavitha", "female"), ("Suresh", "male"), ("Meena", "female")]}
ADDRESS = {"male": {"hi-IN": "sir / भैया", "ta-IN": "sir / சார்"}, "female": {"hi-IN": "ma'am / मैडम / दीदी", "ta-IN": "madam / மேடம்"}}
PLATE_RX = re.compile(r"\b([A-Z]{2})(\d{1,2})([A-Z]{1,3}\d{3,4})\b")
AGENT_RX = re.compile(r"You are ([A-Z][a-z]+),")
CARS = ["Creta", "Venue", "i20", "Verna", "Exter", "Alcazar", "Baleno", "Nexon", "Brezza", "Seltos"]
AMOUNT_KEY = re.compile(r"amount|total|price|paid|balance|refund|estimate|charge|deduction|value|emi|fee|cost|loan|disburs", re.I)   # + loan (B3 002)
FACTORS = [0.75, 0.8, 0.85, 0.9, 0.95, 1.05, 1.1, 1.15, 1.2, 1.25, 1.3, 1.35, 1.4]   # world-diversity/1 (owner review 2026-11-28): 13 factors
MAKE = {"Creta": "Hyundai", "Venue": "Hyundai", "i20": "Hyundai", "Verna": "Hyundai", "Exter": "Hyundai", "Alcazar": "Hyundai",
        "Baleno": "Maruti", "Brezza": "Maruti", "Swift": "Maruti", "Nexon": "Tata", "Seltos": "Kia"}
BRANDS = {"Hyundai": r"Hyundai", "Maruti": r"Maruti|Suzuki|Nexa|Arena", "Tata": r"\bTata\b", "Kia": r"\bKia\b"}


def brand_of(prompt: str) -> str | None:
    """the dealer brand the deployer prompt names (None if it names none)."""
    hits = [b for b, rx in BRANDS.items() if re.search(rx, prompt or "")]
    return hits[0] if len(hits) == 1 else None


def rebalance(st, nums: dict | None = None) -> None:
    """booking-balance/1: balance_due = on_road_price - loan_disbursed - amount_paid (never negative) wherever all three are present."""
    def walk(x):
        if isinstance(x, dict):
            if all(isinstance(x.get(k), int) for k in ("on_road_price", "amount_paid", "balance_due")):
                want = max(0, x["on_road_price"] - (x.get("loan_disbursed") or 0) - x["amount_paid"])
                if want != x["balance_due"]:
                    if nums is not None: nums[str(x["balance_due"])] = str(want)
                    x["balance_due"] = want
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(st)


def vary_records(world, sit, language: str) -> dict[str, str]:
    """record-values/1 (owner, 2026-11-26): each call gets its own city, dealer, car and amounts (code-built situations reuse stored
    records). One mapping per call, applied to the sandbox state; returns the text mapping for the prompt and the caller's view.
    Amounts: one factor per call for every amount field, so totals and their items stay consistent; two-wheelers keep their model."""
    import hashlib
    h = lambda tag: int(hashlib.sha256(f"{tag}|{sit.id}".encode()).hexdigest()[:8], 16)
    st = world.initial_state; ctx = st.get("context") or {}; mp: dict[str, str] = {}
    cities = CITIES.get(language, CITIES["hi-IN"]); city, dealer, rto = cities[h("city") % len(cities)]
    if isinstance(ctx.get("city"), str): mp[ctx["city"]] = city
    if isinstance(ctx.get("dealer"), str): mp[ctx["dealer"]] = dealer
    for cty, dlr, _ in [x for L in CITIES.values() for x in L]:   # a stored prompt may name another city/dealer of the pool
        if cty != city and cty in world.agent_system_prompt: mp.setdefault(cty, city)
        if dlr != dealer and dlr in world.agent_system_prompt: mp.setdefault(dlr, dealer)
    for m_ in set(PLATE_RX.findall(json.dumps(st, ensure_ascii=False) + world.agent_system_prompt)):   # plates: the dealer city's RTO
        old = "".join(m_); new = rto + m_[2]
        if old != new: mp[old] = new
    ags = AGENTS.get(language, AGENTS["hi-IN"]); aname, agender = ags[h("agent") % len(ags)]
    am = AGENT_RX.search(world.agent_system_prompt)
    if am and am.group(1) != aname: mp[am.group(1)] = aname
    world.agent_persona = {"name": aname, "gender": agender}
    cname = (getattr(getattr(sit, "customer", None), "persona", "") or "").split(",")[0].strip()
    if cname:                                    # the customer records carry the persona's name (code-built situations reuse records)
        def nm(x):
            if isinstance(x, dict):
                for k, v in list(x.items()):
                    if k in ("name", "customer_name", "owner_name") and isinstance(v, str) and v and v != cname and v not in mp: mp[v] = cname
                    else: nm(v)
            elif isinstance(x, list):
                for v in x: nm(v)
        nm({k: v for k, v in st.items() if "customer" in k or "owner" in k})
    from zen.simulation.world_check import models as _vm, PRICE_KEYS
    vm = _vm()["models"]; fixed = set()                 # a model whose record carries a variant or a price keeps its model
    def scan(x):
        if isinstance(x, dict):
            if isinstance(x.get("model"), str) and (x.get("variant") or any(k in x for k in PRICE_KEYS)): fixed.add(x["model"])
            for v in x.values(): scan(v)
        elif isinstance(x, list):
            for v in x: scan(v)
    scan(st)
    models = sorted(set(re.findall(r'"model": "([^"]+)"', json.dumps(st, ensure_ascii=False))))
    cars = [c for c in CARS if (vm.get(c) or {}).get("type") == "car" and c not in fixed]
    _br = brand_of(world.agent_system_prompt)                # world-check: the dealer brand matches the vehicle make
    if _br: cars = [c for c in cars if MAKE.get(c) == _br] or cars
    for k, m in enumerate(m for m in models if (vm.get(m) or {}).get("type") == "car" and m not in fixed):
        pool = [c for c in cars if c not in models or c == m]
        if pool: mp[m] = pool[(h("car") + 3 * k) % len(pool)]
    # car archetypes have no two-wheelers: a scooter becomes another car (a model not already in the records), with type car
    for k, m in enumerate(m for m in models if (vm.get(m) or {}).get("type") not in (None, "car")):
        pool = [c for c in cars if c not in models and c not in mp.values()]
        if pool: mp[m] = pool[(h("scooter") + k) % len(pool)]
    if any((vm.get(m) or {}).get("type") not in (None, "car") for m in models):
        def fix_type(x):
            if isinstance(x, dict):
                if isinstance(x.get("model"), str) and (vm.get(x["model"]) or {}).get("type") not in (None, "car") and x.get("type"):
                    x["type"] = "car"
                for v in x.values(): fix_type(v)
            elif isinstance(x, list):
                for v in x: fix_type(v)
        fix_type(st)
    f = FACTORS[(h("amount") + int(getattr(world, "_factor_shift", 0))) % len(FACTORS)]; nums: dict[str, str] = {}
    def walk(x):
        if isinstance(x, dict):
            for k, v in list(x.items()):
                if isinstance(v, int) and not isinstance(v, bool) and v >= 100 and AMOUNT_KEY.search(str(k)) and k not in PRICE_KEYS:
                    nv = int(round(v * f)); nums[str(v)] = str(nv); x[k] = nv
                else: walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    walk(st)
    rebalance(st, nums)                          # world-consistency/2 (owner B3 review 8): booking figures add up after scaling
    if mp:                                       # strings (city, dealer, models) through the whole state, whole words only
        rx = re.compile(r"(?<![\w])(" + "|".join(map(re.escape, sorted(mp, key=len, reverse=True))) + r")(?![\w])")
        world.initial_state = json.loads(rx.sub(lambda m: mp[m.group(0)], json.dumps(world.initial_state, ensure_ascii=False)))
    allm = {**mp, **nums}
    if allm:
        rx2 = re.compile(r"(?<![\w])(" + "|".join(map(re.escape, sorted(allm, key=len, reverse=True))) + r")(?![\w])")
        world.agent_system_prompt = rx2.sub(lambda m: allm[m.group(0)], world.agent_system_prompt)
    if "AGENT PERSONA:" not in world.agent_system_prompt:
        world.agent_system_prompt += (f"\n\nAGENT PERSONA: you are {aname} ({agender}); use {agender} first-person forms. Callers address you as "
                                      f"{ADDRESS[agender].get(language, ADDRESS[agender]['hi-IN'])}, never with the other gender's form.")
    return allm


def _confusable_groups(language: str) -> list[int]:
    """Both sides of every designed spoken-number pair of the language (e.g. 13..19 and 30..90), so a confusable id never
    reveals which side was said or whether a confusion was planted."""
    from zen.simulation.stt_channel import confusions
    pairs = ((confusions().get("languages") or {}).get(language) or {}).get("digit_pairs") or [[15, 50]]
    return sorted({int(x) for p in pairs for x in p if 10 <= int(x) <= 99})


def confusable_call(sit) -> bool:
    """record-ids/2 (owner, 2026-11-26): ~50% of calls get confusable ids, decided by the call alone (never by the plan)."""
    import hashlib
    return int(hashlib.sha256(f"confusable|{sit.id}".encode()).hexdigest()[:8], 16) % 2 == 0


def remap_ids(world, sit, confusable: bool = False) -> dict[str, str]:
    """record-ids/1 (owner, 2026-11-26): each call gets its own record IDs. Every id-like record string (letters + digits) is
    mapped to a new id with the same prefix and digit layout, digits from sha256(situation id | old id). Applied consistently
    to the sandbox state (keys and values) and the agent prompt; returns the mapping (caller-side texts use it too)."""
    import hashlib
    ID_RX = re.compile(r"^[A-Z]{2,5}-?\d{2,}$|^[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}$")      # record ids and plates, never field names
    ids = [x for x in _records(world.initial_state) if ID_RX.match(x)]; used: set[str] = set(); mp: dict[str, str] = {}
    for old in sorted(ids, key=len, reverse=True):
        k = 0
        while True:
            h = hashlib.sha256(f"{sit.id}|{old}|{k}".encode()).hexdigest(); dg = iter(str(int(h, 16)))
            new = re.sub(r"\d", lambda m: next(dg), old)
            if confusable and re.search(r"\d{2}$", new):       # the id ends in a spoken group that has a designed pair
                grp = _confusable_groups(sit.language)
                new = new[:-2] + f"{grp[int(h[-4:], 16) % len(grp)]:02d}"
            if new not in used and new not in ids: break
            k += 1
        mp[old] = new; used.add(new)
    if not mp:
        return mp
    rx = re.compile("|".join(map(re.escape, sorted(mp, key=len, reverse=True))))
    sub = lambda t: rx.sub(lambda m: mp[m.group(0)], t)
    world.initial_state = json.loads(sub(json.dumps(world.initial_state, ensure_ascii=False)))
    world.agent_system_prompt = sub(world.agent_system_prompt)
    return mp


def _records(state: Any) -> list[str]:
    """Every id-like string in the records (letters and digits), for the STT layer's canonical form."""
    out: list[str] = []
    def walk(x: Any) -> None:
        if isinstance(x, dict):
            for k, v in x.items(): walk(k); walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
        elif isinstance(x, str) and len(x) <= 20 and any(c.isdigit() for c in x) and any(c.isalpha() for c in x) and " " not in x:
            out.append(x)
    walk(state); return sorted(set(out))


def _leaks(trace: dict, targets: list[str]) -> list[str]:
    """Target ids or contract vocabulary must never appear in agent-visible text."""
    bad = list(targets) + ["sub_axis", "decision point", "contract", "TARGET"]
    out = []
    for e in trace.get("events", []):
        txt = " ".join(str(e.get(k) or "") for k in ("raw_text", "text", "reference_text"))
        if any(b.lower() in txt.lower() for b in bad):
            out.append(e["id"])
    return out
