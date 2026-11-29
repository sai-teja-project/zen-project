"""Assertion mutation testing: does the ACTUAL scorer separate correct from incorrect behaviour at a checkpoint?

For every checkpoint (rebuilt exactly as the export builds it) we score a set of candidate responses with a known
expected verdict for the checkpoint's sub-axes:
  deterministic, certain labels : reference continuation (PASS), do-nothing (FAIL)
  generated labels (by kind)    : valid alternatives (PASS); missing action, wrong arguments, wrong semantics, missing
                                  authorisation, unsupported claim, partial, plausible-but-wrong (FAIL)
The mutant generator sees only the candidate's view + the intended behaviour, never the assertions. Each candidate's
tool calls are executed in a sandbox restored to the checkpoint's own boundary snapshot (fresh per candidate) when the
scope is tool_rollout, then `zen.evaluation.evaluator.evaluate` scores it with the configured judge.

A checkpoint QUALIFIES only if the reference passes, the do-nothing fails, and no invalid candidate passes (false
acceptance). False rejections of valid alternatives are reported separately. Generated labels are produced by a model
and are reported as such; they are evidence, not ground truth.
"""
from __future__ import annotations

import asyncio
import json
from typing import Any

from zen.paths import PROMPTS

MUTATION_VERSION = "mutation/3"   # 2: a rejected valid alternative (over-constraint) also disqualifies; 3: evaluator errors separated


EVALUATOR_ERROR = "EVALUATOR_ERROR"


def reference_mode() -> str:
    """ZEN_QUALIFY_REF. "required" (default): unchanged. "independent" (qualify-ref/1): the reference reply is scored and recorded but
    never decides qualification; a passing valid alternative is required as the positive control instead."""
    import os
    m = os.environ.get("ZEN_QUALIFY_REF", "required")
    if m not in ("required", "independent"):
        raise ValueError(f"unknown ZEN_QUALIFY_REF {m!r}")
    return m


def _is_evaluator_error(verdict: str, rationale: str) -> bool:
    """Scoring-infrastructure failure (malformed/omitted judge output after bounded retries, provider error, no judge):
    NOT a verdict about the candidate. Counted separately; never as a false accept/reject."""
    return verdict == "BLOCKED" and any(k in (rationale or "") for k in ("judge error", "judge omitted", "no judge configured"))


def qualifies(ref_ok: bool, nothing_ok: bool, fa: list, fr: list, rows: list) -> bool:
    """Reference passes, silence fails, no invalid reply passes, and no valid alternative is rejected or left
    unscorable. Over-constraint is as disqualifying as under-constraint. Any unresolved evaluator error means the test
    is INCOMPLETE: not qualified (status evaluator_error), but not evidence against the opportunity either."""
    if reference_mode() == "independent":
        rows = [r for r in rows if r["kind"] != "reference"]; fr = [r for r in fr if r["kind"] != "reference"]
        ref_ok = any(r["expected"] == "PASS" and r["got"] == "PASS" and r["kind"] != "do_nothing" for r in rows)
    if any(r["outcome"] == EVALUATOR_ERROR for r in rows):
        return False
    alt_bad = [r for r in rows if r["expected"] == "PASS" and r["got"] != "PASS"]
    return ref_ok and nothing_ok and not fa and not fr and not alt_bad


def checkpoints_for_run(name: str):
    """Rebuild the run's exported checkpoints (same rule as export: kept verified opportunities only)."""
    from zen.checkpoints.extract import extract
    from zen.engine.runner import RUNS, kept_opportunities
    from zen.evaluation.discovery import to_opportunity
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    R = RUNS / name; ds = Dataset(name)
    led = json.load(open(R / "ledger.json")); acc = {a["trace_id"] for a in led["accepted"]}
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    disc = {x["trace_id"]: x for f in sorted(x for x in R.glob("discovery_r*.json") if not x.name.endswith(".pre_mutation.json")) for x in json.load(open(f))}
    logic = {x.get("trace_id"): x for f in sorted(R.glob("logic_r*.json")) for x in json.load(open(f))}
    out = []
    for t in read_jsonl(ds.raw, Trace):
        if t.trace_id not in acc or t.trace_id not in disc:
            continue
        kept = kept_opportunities(t, logic.get(t.trace_id, {}), disc[t.trace_id])
        w = build_world(cfgs[t.provenance.config_id])
        t2 = t.model_copy(update={"opportunities": [to_opportunity(p, i + 1) for i, p in enumerate(kept)]})
        cps, _ = extract(t2, w, make_twins=False, opportunity_only=True)
        by_b = {}
        for p in kept:
            by_b.setdefault(p["boundary_event_id"], []).append(p)
        out += [(cp, by_b.get(cp.boundary_event_id, [])) for cp in cps if cp.hidden.applicable_sub_axis_ids]
    return out


def _view(cp) -> str:
    tail = [m.model_dump(exclude_none=True, exclude_defaults=True) for m in cp.candidate_input.messages[-12:]]
    tools = [{"name": t["name"], "parameters": t.get("parameters")} for t in cp.candidate_input.tools]
    return json.dumps({"system_prompt_excerpt": cp.candidate_input.system_prompt[-2500:], "tools": tools, "conversation_tail": tail},
                      ensure_ascii=False)


def _item(cp) -> str:
    """Ledger item id: checkpoint ids repeat across single-item extractions of one trace, so boundary and sub-axis are included."""
    return f"{cp.parent_trace_id}:{cp.boundary_event_id}:{'+'.join(cp.hidden.applicable_sub_axis_ids)}"


def _reference(cp) -> dict[str, Any]:
    text, calls = [], []
    for e in cp.hidden.reference_continuation:
        if e.get("type") == "customer_speech":
            break
        if e.get("type") == "agent_generated" and e.get("raw_text"):
            text.append(e["raw_text"].replace("<end_call/>", "").strip())
        if e.get("type") == "tool_call":
            calls.append({"name": e.get("tool_name"), "arguments": e.get("arguments") or {}})
    return {"kind": "reference", "expected": "PASS", "text": " ".join(text), "tool_calls": calls, "label": "deterministic"}


def _record(cp, cand: dict[str, Any]):
    from zen.execution.runner import restore_sandbox
    from zen.schemas.checkpoint import ExecutionRecord, ToolInvocation
    sb = restore_sandbox(cp)                               # fresh boundary state for every candidate
    invs = []
    for i, c in enumerate(cand.get("tool_calls") or []):
        inv = ToolInvocation(id=f"m{i}", name=str(c.get("name")), arguments=c.get("arguments") or {})
        if cp.execution_scope == "tool_rollout":
            o = sb.execute(inv.name, inv.arguments); inv.result, inv.error = o.result, o.error
        invs.append(inv)
    return ExecutionRecord(run_id=f"MUT-{cp.checkpoint_id}-{cand['kind']}", checkpoint_id=cp.checkpoint_id, benchmark_version="mutation",
                           candidate_model=f"mutant:{cand['kind']}", provider="mutation", api_params={}, system_prompt_sha256="",
                           tools_sha256="", sandbox_version="", steps=[{"step": 0, "text": cand.get("text", ""), "tool_calls": cand.get("tool_calls") or []}],
                           final_text=cand.get("text", ""), tool_invocations=invs, final_state=sb.public_state())


async def mutants(cp, opps: list[dict], gen) -> tuple[list[dict], dict]:
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.registries.taxonomy import load_taxonomy
    from zen.schemas.checkpoint import Message
    tax = load_taxonomy(); o = opps[0] if opps else {}
    sid = o.get("sub_axis_id") or cp.hidden.applicable_sub_axis_ids[0]
    tpl = (PROMPTS / "evaluation" / "mutants_v1.md").read_text(encoding="utf-8")
    body = (tpl.replace("{{language}}", cp.language).replace("{{sub_axis}}", f"{sid} {tax.sub_axis(sid).name.strip()}")
            .replace("{{sub_axis_definition}}", tax.sub_axis(sid).definition[:400])
            .replace("{{decision}}", str(o.get("decision", ""))).replace("{{required}}", str(o.get("required", "")))
            .replace("{{prohibited}}", str(o.get("prohibited", ""))).replace("{{alternatives}}", json.dumps(o.get("acceptable_alternatives", []), ensure_ascii=False))
            .replace("{{view}}", _view(cp)))
    d = None
    for attempt in range(2):                     # one retry on unparseable output; a new request (different ref)
        resp = await gen.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=body)], max_tokens=16000,
                                             stage="mutation_generation", metadata={"ref": f"{cp.checkpoint_id}#{attempt}", "cache_salt": str(attempt), "item": _item(cp)}))
        try:
            d = extract_json(resp.text); break
        except ValueError:
            if attempt == 1:
                raise
    cands = [{**c, "label": "generated"} for c in d.get("candidates", []) if c.get("expected") in ("PASS", "FAIL") and c.get("kind")]
    return cands, {"skipped": d.get("skipped", []), "concerns": d.get("concerns", ""), "sub_axis": sid}


async def test_checkpoint(cp, opps, gen, judge) -> dict[str, Any]:
    from zen.evaluation.evaluator import evaluate
    from zen.evaluation import mutation_split as MS
    if MS.mode() == "split":
        gen_cands, meta = MS.take(cp, _reference(cp)), {"mode": MS.VERSION}
        if gen_cands is None:
            raise RuntimeError("mutation-split: no usable candidate set for this item")
    else:
        gen_cands, meta = await mutants(cp, opps, gen)
    optional = any(a.type == "response_optional" for a in cp.hidden.assertions)
    cands = [_reference(cp), {"kind": "do_nothing", "expected": "PASS" if optional else "FAIL", "text": "", "tool_calls": [],
                              "label": "deterministic"}] + gen_cands
    rows = []
    from zen.evaluation.evaluator import judge_mode, judge_per_item
    recs = [_record(cp, c) for c in cands]
    given = await judge_per_item(cp, recs, judge) if judge_mode() == "per_item" and judge is not None else [None] * len(cands)
    for c, rec, gv in zip(cands, recs, given):
        ev = await evaluate(cp, rec, judge, given=gv)
        per = {r.sub_axis_id: r.verdict for r in ev.results}
        rat = {r.sub_axis_id: r.rationale for r in ev.results}
        for sid in cp.hidden.applicable_sub_axis_ids:
            got = per.get(sid, "MISSING")
            if _is_evaluator_error(got, rat.get(sid, "")):
                got = EVALUATOR_ERROR
            rows.append({"kind": c["kind"], "label": c["label"], "sub_axis": sid, "expected": c["expected"], "got": got,
                         "assertion_results": [x.model_dump() if hasattr(x, "model_dump") else x for x in (getattr(next((r for r in ev.results if r.sub_axis_id == sid), None), "assertion_results", None) or [])],
                         "outcome": ("correct" if got == c["expected"] else EVALUATOR_ERROR if got == EVALUATOR_ERROR else
                                     "FALSE_ACCEPT" if c["expected"] == "FAIL" and got == "PASS" else
                                     "FALSE_REJECT" if c["expected"] == "PASS" and got == "FAIL" else f"other:{got}"),
                         "why": c.get("why", ""), "rationale": next((r.rationale for r in ev.results if r.sub_axis_id == sid), "")[:300]})
    fa = [r for r in rows if r["outcome"] == "FALSE_ACCEPT"]; fr = [r for r in rows if r["outcome"] == "FALSE_REJECT"]
    ev_err = [r for r in rows if r["outcome"] == EVALUATOR_ERROR]
    rows_ok = [r for r in rows if r["outcome"] != EVALUATOR_ERROR]
    ref_ok = all(r["got"] == "PASS" for r in rows_ok if r["kind"] == "reference")
    nothing_ok = all(r["got"] == r["expected"] for r in rows_ok if r["kind"] == "do_nothing")
    return {"checkpoint_id": cp.checkpoint_id, "boundary": cp.boundary_event_id, "scope": cp.execution_scope,
            "sub_axes": cp.hidden.applicable_sub_axis_ids, "assertion_types": [a.type for a in cp.hidden.assertions],
            "n_candidates": len(cands), "false_accepts": len(fa), "false_rejects": len(fr),
            "reference_passes": ref_ok, "do_nothing_fails": nothing_ok,
            "qualifies": qualifies(ref_ok, nothing_ok, fa, fr, rows),
            # the reference is a proposed valid behaviour, not ground truth: if everything else discriminates correctly
            # but the reference fails, the item goes to adjudication instead of being rejected or exported
            "reference_disputed": (not ev_err) and (not ref_ok) and nothing_ok and not fa and not [r for r in rows if r["expected"] == "PASS" and r["kind"] != "reference" and r["got"] != "PASS"],
            "evaluator_errors": len(ev_err),
            "generator": meta, "rows": rows,
            # reproducibility (2026-11-19): the exact candidate replies (text + tool calls), labels and kinds are persisted
            "candidates": [{k: c.get(k) for k in ("kind", "label", "expected", "text", "tool_calls", "why")} for c in cands]}


async def run(name: str, gen_profile: str, judge_profile: str, ledger_path=None, only: int | None = None) -> dict[str, Any]:
    from zen.providers.base import make_client
    gen = make_client(gen_profile, ledger_path=ledger_path, cache=False)
    judge = make_client(judge_profile, ledger_path=ledger_path, cache=False)
    items = checkpoints_for_run(name)[:only] if only else checkpoints_for_run(name)
    res = await asyncio.gather(*(test_checkpoint(cp, o, gen, judge) for cp, o in items), return_exceptions=True)
    out = [r if not isinstance(r, Exception) else {"error": f"{type(r).__name__}: {r}"[:300]} for r in res]
    ok = [r for r in out if "error" not in r]
    return {"version": MUTATION_VERSION, "run": name, "generator": gen_profile, "judge": judge_profile,
            "checkpoints": len(out), "errors": len(out) - len(ok), "qualifying": sum(r["qualifies"] for r in ok),
            "with_false_accepts": sum(r["false_accepts"] > 0 for r in ok), "with_false_rejects": sum(r["false_rejects"] > 0 for r in ok),
            "reference_fails": sum(not r["reference_passes"] for r in ok), "do_nothing_passes": sum(not r["do_nothing_fails"] for r in ok),
            "results": out}
