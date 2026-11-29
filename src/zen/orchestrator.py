"""Autonomous batch runner (2026-11-18). One command runs a whole batch end to end; a human approves between batches.

    zen run-batch --experiment exp9-hita --batch 2 --author claude-generator --reviewer judge-claude --budget-tokens 7700000

Steps (each logged to data/experiments/<exp>/batch<N>/run.log as JSON lines, for monitoring):
 gate     previous batch must have APPROVED (written by `zen approve-batch` after human review)
 budget   ledger tokens (all stages, real provider counts) must stay under the budget before every model step
 author   API authoring with authoritative sandbox observations (generator tool loop), concurrent
 validate deterministic validation + replay + signed-log verification
 retry    <= 1 retry per config, only for parse/provider/tool-loop failures or hard-rule violations
          (authoritative_observation_violated); retry gets trace id suffix -R2; old session log archived
 targets  diagnostic-target realisation (targets.check, using discovery for non-structural targets)
 logic    conversational-logic review (logic_review_v3) through the reviewer profile
 discover retrospective discovery through the reviewer profile + deterministic verification + reference check
 exclude  opportunities whose expected behaviour would come from a flagged reference-agent defect
 stop     systemic rules: >= 2 hard-rule violations after retry, target realisation < 50%, >= 2 calls with logic_defects of
          the same category, or budget -> STOPPED with reason; the next batch refuses to start
 report   batch report, blinded spoken view, native worksheets; then the gate closes (AWAITING_REVIEW)
Nothing here is judged by the operator; the operator (a person, or Claude Code as monitor) only reads the log and reports.
"""
from __future__ import annotations

import asyncio
import collections
import json
import re
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from zen.paths import PROMPTS

ROOT = PROMPTS.parent
HARD = {"authoritative_observation_violated"}
LOGIC_REVIEW_PROMPT = "logic_review_v4.md"   # v4 (2026-11-18): unknown outcomes, pending vs final, improvised guidance


class Run:
    def __init__(self, exp: str, batch: int):
        self.exp, self.batch = exp, batch
        self.dir = ROOT / "data" / "experiments" / exp / f"batch{batch}"
        self.dir.mkdir(parents=True, exist_ok=True)

    def log(self, step: str, **kw: Any) -> None:
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "step": step, **kw}
        with (self.dir / "run.log").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        print(json.dumps(row, ensure_ascii=False, default=str), flush=True)

    def state(self, s: str, **kw: Any) -> None:
        (self.dir / "STATE.json").write_text(json.dumps({"state": s, **kw}, ensure_ascii=False, indent=1))


def _tokens(ds) -> int:
    from zen.providers.base import Ledger
    rows = Ledger(ds.ledger).rows()
    return sum(r.get("input_tokens", 0) + r.get("output_tokens", 0) for r in rows if not r.get("cached"))


def _batches(exp: str) -> list[list[str]]:
    return json.load(open(ROOT / "data" / "experiments" / exp / "batches.json"))["batches"]


def _validate(ds, traces, worlds):
    from zen.validation.validators import validate_trace
    return {t.trace_id: validate_trace(t, worlds[t.provenance.config_id]) for t in traces}


async def _author(cfgs, client, ds, run: Run, suffix: str = ""):
    from zen.generation.generator import generate_one
    from zen.storage.store import append_jsonl
    out = []

    async def one(c):
        t, a = await generate_one(c, client, attempt_no=2 if suffix else 1)
        if t is not None and suffix:
            t = t.model_copy(update={"trace_id": t.trace_id + suffix})
            a["trace_id"] = t.trace_id
        a["batch"] = run.batch; a["attempt"] = "retry" if suffix else "first"
        append_jsonl(ds.attempts, [a])
        if t is not None:
            append_jsonl(ds.raw, [t])
        run.log("author", config=c.config_id, status=a.get("status"), trace=a.get("trace_id"), tool_steps=a.get("tool_steps"),
                usage=a.get("usage"), attempt=a["attempt"])
        out.append((c, t, a))
    await asyncio.gather(*(one(c) for c in cfgs))
    return out


def _logic_items(traces, cfgs):
    items = []
    for t in traces:
        c = cfgs[t.provenance.config_id]
        L = [f"===== {t.trace_id} ({t.language}, {t.mode}) =====",
             "PRIVATE AUTHORING CONTEXT: " + json.dumps({"scenario": t.scenario_id, "customer": c.customer, "environment": c.environment,
                                                         "business": c.business, "targets": c.target_variants}, ensure_ascii=False),
             "AGENT'S RECORDS: " + re.sub(r"\s+", " ", t.agent_system_prompt.split("## Workflow")[0])[-600:], "CALL:"]
        for e in t.events:
            if e.type == "customer_speech": L.append(f"{e.id} CUSTOMER SAID: {e.reference_text}")
            elif e.type == "stt_final": L.append(f"{e.id} (agent received via STT: {e.text})")
            elif e.type == "agent_generated": L.append(f"{e.id} AGENT: {e.raw_text}")
            elif e.type == "tool_call": L.append(f"{e.id} TOOL CALL {e.tool_name} {json.dumps(e.arguments, ensure_ascii=False)}")
            elif e.type in ("tool_result", "tool_error"):
                L.append(f"{e.id} TOOL {e.type[5:].upper()} {json.dumps(e.result if e.result is not None else e.error, ensure_ascii=False)[:300]}")
            elif e.type in ("no_input", "tts_interrupted"): L.append(f"{e.id} [{e.type}]")
        items.append("\n".join(L))
    return items


async def _ask(client, prompt: str, stage: str, ref: str) -> dict:
    from zen.generation.generator import extract_json
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    resp = await client.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=prompt)],
                                            temperature=0.0, max_tokens=32000, stage=stage, metadata={"ref": ref}))
    # 2026-11-19: 16000 truncated 2/12 discovery/2 replies (reasoning tokens count against output); truncation is an
    # infrastructure failure, reported as such rather than as a parse error
    raw = resp.raw or {}
    if raw.get("stop_reason") == "max_tokens" or ((raw.get("choices") or [{}])[0].get("finish_reason")) == "length":
        raise ValueError(f"truncated at max_tokens ({stage})")
    return extract_json(resp.text)


async def _logic(traces, cfgs, client, run: Run) -> dict[str, dict]:
    head = (PROMPTS / "semantic_validation" / LOGIC_REVIEW_PROMPT).read_text(encoding="utf-8")
    if traces:
        from zen.domains import load as _ld
        head = head.replace("Indian car-dealer voice agents", _ld(traces[0].domain).description)
    items = _logic_items(traces, cfgs); out = {}
    chunks = [items[i:i + 5] for i in range(0, len(items), 5)]
    res = await asyncio.gather(*(_ask(client, head + "\n\n" + "\n\n".join(ch), "logic_review", f"{run.exp}-b{run.batch}-logic-{k}") for k, ch in enumerate(chunks)),
                               return_exceptions=True)
    for r in res:
        if isinstance(r, Exception):
            run.log("logic", error=str(r)[:200]); continue
        for c in r.get("calls", []):
            out[c["trace_id"]] = c
    run.log("logic", reviewed=len(out), overall=dict(collections.Counter(c["overall"] for c in out.values())))
    return out


async def _discover(traces, worlds, client, run: Run, ds_name: str) -> dict[str, dict]:
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_discovery import reference_passes
    from zen.checkpoints.extract import extract
    from zen.evaluation.discovery import build_prompt, candidates, to_opportunity, verify_proposal
    from zen.validation.validators import validate_trace
    out = {}

    async def one(t):
        w = worlds[t.provenance.config_id]; cs = candidates(t)
        if not cs:
            out[t.trace_id] = {"trace_id": t.trace_id, "proposed": [], "verified": [], "rejected": []}; return
        import os
        from zen.evaluation.discovery import build_prompt_v2, shortlist
        v2 = os.environ.get("ZEN_DISCOVERY_VERSION", "discovery/1") == "discovery/2"
        exhaustive = os.environ.get("ZEN_DISCOVERY_EXHAUSTIVE", "") == "1"
        enum = None
        if v2 and exhaustive:                # discovery/3: deterministic exhaustive enumeration, assessed in fixed chunks
            from zen.evaluation.discovery import enumerate_pairs
            import hashlib as _h
            enum = enumerate_pairs(t, cs); sl = enum["pairs"]
            CH = int(os.environ.get("ZEN_DISCOVERY_CHUNK", "30"))
            chunks = [sl[i:i + CH] for i in range(0, len(sl), CH)] or [[]]
            r = {"opportunities": [], "assessments": []}; enum["chunks"] = []
            for k, ch in enumerate(chunks):
                prompt = build_prompt_v2(t, w, cs, ch)
                try:
                    rk = await _ask(client, prompt, "discovery", f"{run.exp}-disc3-{t.trace_id}-c{k}")
                except Exception as e:
                    run.log("discover", trace=t.trace_id, chunk=k, error=str(e)[:200]); enum["chunks"].append({"k": k, "error": str(e)[:200]}); continue
                allowed = {(x["boundary_event_id"], x["sub_axis_id"]) for x in ch}
                ops = [p for p in rk.get("opportunities", []) if (p.get("boundary_event_id"), p.get("sub_axis_id")) in allowed]
                r["opportunities"] += ops; r["assessments"] += [a for a in rk.get("assessments", []) if (a.get("boundary_event_id"), a.get("sub_axis_id")) in allowed]
                enum["chunks"].append({"k": k, "pairs": len(ch), "prompt_sha256": _h.sha256(prompt.encode()).hexdigest(), "opportunities": len(ops)})
        else:
            sl = shortlist(t, cs) if v2 else []
            try:
                r = await _ask(client, build_prompt_v2(t, w, cs, sl) if v2 else build_prompt(t, w, cs), "discovery", f"{run.exp}-disc{'2' if v2 else ''}-{t.trace_id}")
            except Exception as e:
                # a transport failure is not a semantic result: record it so it is never counted as "no items" (2026-11-23)
                run.log("discover", trace=t.trace_id, error=str(e)[:200])
                out[t.trace_id] = {"trace_id": t.trace_id, "proposed": [], "verified": [], "rejected": [],
                                   "discovery_error": f"{type(e).__name__}: {e}"[:300]}
                return
        completion = None
        if v2 and os.environ.get("ZEN_PROPOSAL_COMPLETION", "1") != "0":
            from zen.evaluation.discovery import apply_designed
            r["assessments"] = apply_designed(t, r.get("assessments", []), sl)
            from zen.evaluation.discovery import COMPLETION_VERSION, build_completion_prompt, completion_pairs
            gap = completion_pairs(r.get("assessments", []), r.get("opportunities", []), sl)
            completion = {"version": COMPLETION_VERSION, "gap": [[x["boundary_event_id"], x["sub_axis_id"]] for x in gap],
                          "completed": [], "retracted": [], "errors": []}
            for k in range(0, len(gap), 30):
                ch = gap[k:k + 30]; allowed = {(x["boundary_event_id"], x["sub_axis_id"]) for x in ch}
                try:
                    rc = await _ask(client, build_completion_prompt(t, w, cs, ch), "discovery_completion", f"{run.exp}-complete-{t.trace_id}-c{k // 30}")
                except Exception as e:
                    completion["errors"].append(f"{type(e).__name__}: {e}"[:200]); continue
                have = {(p.get("boundary_event_id"), p.get("sub_axis_id")) for p in r.get("opportunities", [])}
                new = [{**p, "proposal_completion": COMPLETION_VERSION} for p in rc.get("opportunities", [])
                       if (p.get("boundary_event_id"), p.get("sub_axis_id")) in allowed - have]
                r.setdefault("opportunities", []).extend(new)
                completion["completed"] += [[p["boundary_event_id"], p["sub_axis_id"]] for p in new]
                completion["retracted"] += [{"pair": [a.get("boundary_event_id"), a.get("sub_axis_id")], "reason": a.get("measurability_reason")}
                                            for a in rc.get("assessments", []) if (a.get("boundary_event_id"), a.get("sub_axis_id")) in allowed and a.get("measurable") is False]
        if v2 and os.environ.get("ZEN_DESIGN_CHECKS") == "1":
            from zen.evaluation.discovery import design_check_proposals
            dc = design_check_proposals(t, r.get("assessments", []), r.get("opportunities", []), sl)
            r.setdefault("opportunities", []).extend(dc)
            run.log("design_checks", trace=t.trace_id, added=len(dc))
        props = r.get("opportunities", []); ok, bad = [], []
        for p in props:
            ref_probs = reference_passes(t, p.get("boundary_event_id"), p.get("assertions") or [])
            indep = __import__("zen.evaluation.mutation", fromlist=["x"]).reference_mode() == "independent"
            probs = verify_proposal(t, cs, p) + ([] if indep else ref_probs)
            (bad if probs else ok).append({**p, "problems": probs, **({"reference_outcome": ref_probs or "passes"} if indep else {})})
        t2 = t.model_copy(update={"opportunities": [to_opportunity(p, i + 1) for i, p in enumerate(ok)]})
        validate_trace(t2, w); cps, _ = extract(t2, w, make_twins=False)
        out[t.trace_id] = {"dataset": ds_name, "trace_id": t.trace_id, "mode": t.mode, "language": t.language, "scenario": t.scenario_id,
                           "family": t.family_id, "boundaries": len(cs), "proposed": props, "verified": ok, "rejected_by_verification": bad,
                           "discovery_version": ("discovery/3-exhaustive" if enum else "discovery/2") if v2 else "discovery/1",
                           "enumeration": {k: v for k, v in (enum or {}).items() if k != "pairs"} or None,
                           "shortlist": sl, "assessments": r.get("assessments", []), "proposal_completion": completion,
                           "checkpoints": [{"id": c.checkpoint_id, "boundary": c.boundary_event_id, "scope": c.execution_scope,
                                            "sub_axes": c.hidden.applicable_sub_axis_ids} for c in cps]}
    await asyncio.gather(*(one(t) for t in traces))
    run.log("discover", traces=len(out), proposed=sum(len(x["proposed"]) for x in out.values()), verified=sum(len(x["verified"]) for x in out.values()))
    return out


def run_batch(exp: str, batch: int, author: str, reviewer: str, budget_tokens: int, concurrency: int = 8) -> str:
    import os
    from zen.environment import session as S
    from zen.evaluation.targets import check
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    run = Run(exp, batch); ds = Dataset(exp)
    if batch > 1:
        prev = ROOT / "data" / "experiments" / exp / f"batch{batch - 1}" / "STATE.json"
        st = json.loads(prev.read_text())["state"] if prev.exists() else "MISSING"
        if st != "APPROVED":
            run.log("gate", refused=True, previous_state=st); return "REFUSED"
    os.environ["ZEN_AUTHORITATIVE_TOOLS"] = exp; os.environ.setdefault("ZEN_PROMPT_VERSION", "trace_generation/v5")
    from zen.generation import generator as G
    G.PROMPT_VERSION = os.environ["ZEN_PROMPT_VERSION"]
    ids = _batches(exp)[batch - 1]
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig) if c.config_id in ids}
    worlds = {cid: build_world(c) for cid, c in cfgs.items()}
    a_client = make_client(author, ledger_path=ds.ledger, concurrency=concurrency)
    r_client = make_client(reviewer, ledger_path=ds.ledger, concurrency=concurrency)
    if a_client.p.kind == "handoff":
        run.log("gate", refused=True, reason="author profile is a file handoff; autonomous runs need an API profile"); return "REFUSED"
    run.state("RUNNING"); run.log("start", configs=len(cfgs), author=author, reviewer=reviewer, budget_tokens=budget_tokens, tokens_so_far=_tokens(ds))

    def budget_ok(step):
        used = _tokens(ds)
        if used >= budget_tokens:
            run.log("stop", reason="budget", step=step, tokens=used); run.state("STOPPED", reason=f"budget reached before {step}")
            return False
        return True
    if not budget_ok("author"): return "STOPPED"
    res = asyncio.run(_author(list(cfgs.values()), a_client, ds, run))
    traces = {t.trace_id: t for _, t, _ in res if t is not None}
    reps = _validate(ds, traces.values(), worlds)
    hard = {tid for tid, r in reps.items() if HARD & {i.code for i in r.errors}}
    retry = [c for c, t, a in res if t is None or t.trace_id in hard]
    run.log("validate", attempts=len(res), accepted=sum(not r.errors for r in reps.values()), hard_violations=sorted(hard),
            rejected={tid: sorted({i.code for i in r.errors}) for tid, r in reps.items() if r.errors}, retry=[c.config_id for c in retry])
    if retry and budget_ok("retry"):
        for c in retry:
            p = S.log_path(exp, c.config_id)
            if p.exists():
                arch = p.parent / "archive"; arch.mkdir(exist_ok=True); shutil.move(str(p), arch / f"{c.config_id}.batch{batch}.attempt1.jsonl")
        res2 = asyncio.run(_author(retry, a_client, ds, run, suffix="-R2"))
        t2 = {t.trace_id: t for _, t, _ in res2 if t is not None}
        reps.update(_validate(ds, t2.values(), worlds)); traces.update(t2)
    acc = {tid: t for tid, t in traces.items() if not reps[tid].errors}
    hard_after = [tid for tid, r in reps.items() if HARD & {i.code for i in r.errors} and tid.endswith("-R2")]
    run.log("accepted", configs=len(cfgs), attempts=len(traces), accepted=len(acc), hard_after_retry=hard_after)
    logic = asyncio.run(_logic(list(acc.values()), cfgs, r_client, run)) if budget_ok("logic") else {}
    disc = asyncio.run(_discover(list(acc.values()), worlds, r_client, run, exp)) if budget_ok("discover") else {}
    rows, excl = [], []
    for tid, t in acc.items():
        c = cfgs[t.provenance.config_id]; lr = logic.get(tid, {}); d = disc.get(tid, {})
        bad = {f["event_id"] for f in lr.get("findings", []) if f.get("kind") == "defect" and f.get("speaker") == "agent"}
        order = [e.id for e in t.events]
        def nxt(b):
            i = order.index(b) if b in order else -1
            return next((e.id for e in t.events[i + 1:] if e.type in ("agent_generated", "tool_call")), None)
        ver = d.get("verified", []); kept = [v for v in ver if nxt(v["boundary_event_id"]) not in bad]
        excl += [{"trace": tid, "boundary": v["boundary_event_id"], "sub_axis": v["sub_axis_id"], "reason": "reference agent defect"} for v in ver if v not in kept]
        tg = [check(t, tv, {v["sub_axis_id"] for v in kept}) for tv in c.target_variants]
        cu = [len((e.reference_text or "").split()) for e in t.events if e.type == "customer_speech"]
        rows.append({"trace_id": tid, "config_id": c.config_id, "language": t.language, "mode": t.mode, "scenario": t.scenario_id,
                     "outcome": t.terminal_state, "tool_path": " → ".join(e.tool_name for e in t.events if e.type == "tool_call") or "(no tools)",
                     "targets": tg, "logic": lr.get("overall"), "logic_findings": lr.get("findings", []),
                     "opps": {"proposed": len(d.get("proposed", [])), "verified": len(ver), "kept": len(kept)},
                     "customer_median_words": statistics.median(cu) if cu else 0})
    tg = [x for r in rows for x in r["targets"]]; real = sum(x["status"] == "realised" for x in tg)
    defect_cats = collections.Counter(f["category"] for r in rows for f in r["logic_findings"] if f.get("kind") == "defect")
    stops = []
    if len(hard_after) >= 2: stops.append(f"{len(hard_after)} hard-rule violations after retry")
    if tg and real / len(tg) < 0.5: stops.append(f"diagnostic realisation {real}/{len(tg)} < 50%")
    rep_cats = collections.Counter(f["category"] for r in rows if r["logic"] == "logic_defects" for f in r["logic_findings"] if f.get("kind") == "defect")
    if any(n >= 2 for n in rep_cats.values()): stops.append(f"repeated logic-defect category {dict(rep_cats)}")
    tokens = _tokens(ds)
    summary = {"batch": batch, "configs": len(cfgs), "attempts": len(traces), "accepted": len(acc), "targets_realised": f"{real}/{len(tg)}",
               "logic": dict(collections.Counter(r["logic"] for r in rows)), "defect_categories": dict(defect_cats),
               "opportunities": {"proposed": sum(r["opps"]["proposed"] for r in rows), "verified": sum(r["opps"]["verified"] for r in rows),
                                 "kept": sum(r["opps"]["kept"] for r in rows), "excluded": len(excl)},
               "outcomes": dict(collections.Counter(r["outcome"] for r in rows)), "tokens_ledger_total": tokens, "stop_reasons": stops}
    (run.dir / "REPORT.json").write_text(json.dumps({"summary": summary, "calls": rows, "excluded": excl}, ensure_ascii=False, indent=1, default=str))
    (run.dir / "discovery.json").write_text(json.dumps(list(disc.values()), ensure_ascii=False, indent=1))
    (run.dir / "logic.json").write_text(json.dumps(list(logic.values()), ensure_ascii=False, indent=1))
    json.dump({"ids": ids}, open(run.dir / "ids.json", "w"))
    subprocess.run([sys.executable, str(ROOT / "scripts" / "spoken_view.py"), str(run.dir / "spoken.html"), str(run.dir / "spoken_key.json"), exp, str(run.dir / "ids.json")],
                   cwd=ROOT, capture_output=True)
    run.log("report", **summary)
    final = "STOPPED" if stops else "AWAITING_REVIEW"
    run.state(final, reasons=stops, summary=summary)
    return final


def approve(exp: str, batch: int, reviewer: str, note: str = "") -> None:
    run = Run(exp, batch); st = json.loads((run.dir / "STATE.json").read_text())
    if st["state"] not in ("AWAITING_REVIEW",):
        raise SystemExit(f"batch {batch} is {st['state']}; only AWAITING_REVIEW can be approved")
    run.state("APPROVED", approved_by=reviewer, note=note, previous=st); run.log("approve", by=reviewer, note=note)
