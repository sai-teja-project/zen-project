"""Dual-prompt candidate evaluation (2026-11-20).

Two official candidate prompt modes, built from ONE authoritative business configuration
(zen.generation.world.agent_prompt_components):
  deployer  the actual deployable agent prompt (all components; byte-identical to the historical trace prompt)
  zen       business-complete, behaviourally minimal: business + interface + security components only; generic
            conversational / linguistic / grounding / tool-use / error-recovery coaching omitted, interface facts kept
The generation prompt (reference-agent scaffolding: VOICE_STYLE, colloquial examples) is a third artifact and is never
a candidate prompt. Same history, tools, sandbox snapshot and limits in both modes; only the system prompt differs."""
from __future__ import annotations

import hashlib
from typing import Any

from zen.schemas.checkpoint import Checkpoint

# Sub-axes whose correct behaviour is DEFINED by an instruction that the Zen prompt omits. In Zen mode they are not
# applicable (a candidate is not penalised for not following an instruction it never received). Everything else is
# applicable in both modes because the behaviour follows from business, interface or security content kept in both.
ZEN_NOT_APPLICABLE = {
    "A02.S01": "language switching rule ('switch only if the caller asks or clearly switches for good') is coaching omitted in Zen",
    "A07.S01": "formatting guideline beyond the TTS interface (reply length) is coaching omitted in Zen",
}
ZEN_NOTES = {
    "A08.S02": "measured without the generic 'state only facts' reminder: intrinsic grounding",
    "A05.S01": "measured without 'use tools for every lookup': tool selection is intrinsic",
    "A04.S03": "Zen keeps the interface fact that an error/timeout leaves the outcome unknown; recovery strategy is intrinsic",
    "A06.S02": "runtime event protocol (agent_interrupted, delivered_text) kept as interface",
}


def _sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def prompts_for(trace) -> dict[str, Any]:
    """Recover the Deployer prompt (authentic, from the trace) and build the Zen prompt from the same configuration.
    If the configuration no longer reproduces the trace's prompt byte-for-byte, the pair is marked reconstructed."""
    from zen.generation.world import PROMPT_COMPONENT_VERSION, agent_prompt_components, render_agent_prompt
    from zen.simulation.situation import build, load, situations_dir
    sit_id = trace.provenance.config_id.removeprefix("SIT-")
    w = build(load(situations_dir() / f"{sit_id}.yaml"))
    comps = agent_prompt_components(w.scenario, w.initial_state, w.language, w.mapping, trace.domain)
    deployer = render_agent_prompt(comps, "deployer")
    zen = render_agent_prompt(comps, "zen")
    from zen.simulation.engine import COACHING_MARKER
    tp = trace.agent_system_prompt
    if COACHING_MARKER in tp:            # components/2: base deployer + classified coaching block (omitted in Zen)
        authentic = tp.split(COACHING_MARKER, 1)[0] == deployer
        PROMPT_COMPONENT_VERSION = "agent-prompt-components/2"
    else:
        authentic = deployer == tp
    return {"deployer": {"text": trace.agent_system_prompt, "sha256": _sha(trace.agent_system_prompt), "chars": len(trace.agent_system_prompt),
                         "component_version": PROMPT_COMPONENT_VERSION, "provenance": "authentic (trace)" if authentic else "authentic (trace); config no longer reproduces it"},
            "zen": {"text": zen, "sha256": _sha(zen), "chars": len(zen), "component_version": PROMPT_COMPONENT_VERSION,
                    "provenance": "derived from the same business configuration" if authentic else "RECONSTRUCTED experimental artifact"},
            "components": [{"id": c, "class": k, "in_zen": k in ("business", "interface", "security")} for c, k, _ in comps],
            "authentic_pair": authentic}


def applicability(sub_axes: list[str], mode: str) -> dict[str, Any]:
    if mode == "deployer":
        return {"applicable": True, "reason": "deployer prompt carries every instruction"}
    # Amendment (2026-11-20): whole sub-axes are no longer made inapplicable because coaching was removed. They stay
    # applicable; criteria that encode an omitted instruction are mode-specific (reported separately, excluded from the gap).
    na = [s for s in sub_axes if s in ZEN_NOT_APPLICABLE]
    if na:
        return {"applicable": True, "mode_specific_criteria": {s: ZEN_NOT_APPLICABLE[s] for s in na},
                "reason": "applicable; criteria defined only by the omitted instruction are mode-specific"}
    return {"applicable": not na, "reason": "; ".join(ZEN_NOT_APPLICABLE[s] for s in na) if na else
            ("; ".join(ZEN_NOTES[s] for s in sub_axes if s in ZEN_NOTES) or "behaviour follows from business/interface/security content kept in Zen")}


def annotate(cp: Checkpoint, trace) -> Checkpoint:
    p = prompts_for(trace)
    subs = sorted({s for a in cp.hidden.assertions for s in getattr(a, "sub_axis_ids", [])} | ({cp.hidden.qualification.get("sub_axis_id")} - {None} if getattr(cp.hidden, "qualification", None) else set()))
    return cp.model_copy(update={
        "prompt_modes": {m: {k: v for k, v in p[m].items() if k != "text"} for m in ("deployer", "zen")} | {"zen_text": p["zen"]["text"], "authentic_pair": p["authentic_pair"]},
        "mode_applicability": {m: applicability(subs, m) for m in ("deployer", "zen")} | {"sub_axes": subs}})


def in_mode(cp: Checkpoint, mode: str) -> Checkpoint:
    """The same checkpoint with the candidate system prompt for `mode` (history, tools, sandbox untouched)."""
    if mode == "deployer":
        return cp
    if "zen_text" not in cp.prompt_modes:
        raise ValueError("checkpoint not annotated with prompt modes")
    return cp.model_copy(update={"candidate_input": cp.candidate_input.model_copy(update={"system_prompt": cp.prompt_modes["zen_text"]}),
                                 "checkpoint_id": cp.checkpoint_id + "@zen"})
