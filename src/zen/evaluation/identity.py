"""Evaluation-item identity and scoring-instrument version (2026-11-19).

An evaluation item is ONE opportunity at ONE boundary of ONE immutable trace, for ONE sub-axis. Its identity binds
everything that determines what is measured and how:
  trace_id, opportunity_id, boundary_event_id, sub_axis_id, execution_scope,
  sha256(candidate payload: system prompt + rendered messages + tool schemas),
  sha256(sandbox snapshot + remaining fault plan), sha256(assertions), rubric versions.
Discovery, qualification, evaluation, coverage and export all build the checkpoint through `checkpoint_for` and
compare `item_key`; nothing selects a checkpoint by list position.

The scoring version binds the instrument: mutation/harden/evaluator versions, the judge and mutant prompt texts and the
judge/mutant profiles. Qualification evidence is valid only for the exact (item_key, scoring_version) it was produced
for; any change to either invalidates it (stale)."""
from __future__ import annotations

import hashlib
import json
from typing import Any

from zen.paths import PROMPTS



def _h(x: Any) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()


def opportunity_id(trace_id: str, p: dict) -> str:
    """Stable id of a proposed opportunity: what is claimed, where, measured how (assertions)."""
    return "OPP-" + _h([trace_id, p.get("boundary_event_id"), p.get("sub_axis_id"), p.get("execution_scope"),
                        p.get("assertions"), p.get("required")])[:16]


def item_key(cp, p: dict) -> str:
    ci = cp.candidate_input
    return "ITEM-" + _h({
        "trace": cp.parent_trace_id, "opportunity": p.get("opportunity_id") or opportunity_id(cp.parent_trace_id, p),
        "boundary": cp.boundary_event_id, "sub_axis": p.get("sub_axis_id"), "scope": cp.execution_scope,
        "payload": _h([ci.system_prompt, [m.model_dump(exclude_none=True) for m in ci.messages], ci.tools]),
        "sandbox": _h([cp.sandbox_snapshot, cp.fault_plan_remaining]),
        "assertions": _h([a.model_dump() for a in cp.hidden.assertions]),
        "rubric_versions": cp.hidden.rubric_versions})[:24]


def scoring_version(gen_profile: str, judge_profile: str) -> str:
    from zen.evaluation.evaluator import EVALUATOR_VERSION
    from zen.evaluation.harden import HARDEN_VERSION
    from zen.evaluation.mutation import MUTATION_VERSION
    prompts = [(PROMPTS / "evaluation" / f).read_text(encoding="utf-8") for f in ("judge_v1.md", "mutants_v1.md")]
    return f"{MUTATION_VERSION}|{HARDEN_VERSION}|{EVALUATOR_VERSION}|prompts:{_h(prompts)[:12]}|gen:{gen_profile}|judge:{judge_profile}" + _instrument_flags()


def _instrument_flags() -> str:
    """Flags that change the measuring instrument are part of the scoring version; defaults add nothing (old keys unchanged)."""
    import os
    from zen.evaluation.evaluator import judge_mode
    out = "" if judge_mode() == "per_candidate" else f"|judge_mode:{judge_mode()}"
    from zen.evaluation.mutation_split import VERSION, mode
    out += f"|{VERSION}" if mode() == "split" else ""
    from zen.evaluation.mutation import reference_mode
    from zen.evaluation.applicability import anchor_mode
    from zen.evaluation.contracts import version
    out += ("|anchor/2" if anchor_mode() == "persistent" else "") + ("|contracts/2" if version() == "2" else "")
    out += "|qualify-ref/1" if reference_mode() == "independent" else ""
    return out + ("|reasoning-budget/1" if os.environ.get("ZEN_REASONING_BUDGET", "0") == "1" else "")


class IdentityError(RuntimeError):
    pass


def checkpoint_for(trace, world, p: dict):
    """The ONE checkpoint for opportunity p. Built from a trace carrying only this opportunity and extracted with
    opportunity_only=True; exactly one checkpoint must result and it must sit at p's boundary with p's sub-axis.
    Anything else is an identity error (never a silent fallback to another checkpoint)."""
    from zen.checkpoints.extract import extract
    from zen.evaluation.discovery import to_opportunity
    t2 = trace.model_copy(update={"opportunities": [to_opportunity(p, 1)]})
    cps, _ = extract(t2, world, make_twins=False, opportunity_only=True)
    cps = [c for c in cps if c.hidden.applicable_sub_axis_ids]
    if not cps:
        return None
    if len(cps) != 1 or cps[0].boundary_event_id != p.get("boundary_event_id") or p.get("sub_axis_id") not in cps[0].hidden.applicable_sub_axis_ids:
        raise IdentityError(f"{trace.trace_id}: opportunity at {p.get('boundary_event_id')}/{p.get('sub_axis_id')} produced "
                            f"{[(c.boundary_event_id, c.hidden.applicable_sub_axis_ids) for c in cps]}")
    return cps[0]
