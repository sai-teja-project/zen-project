"""Controlled author x reviewer comparison on ONE frozen, matched-multilingual config set (automotive only).

    zen engine compare-freeze specs/compare_<name>.yaml   # sample + freeze configs (no model calls)
    zen engine compare-run    specs/compare_<name>.yaml   # author with each author profile, review with each arm
    zen engine compare-report specs/compare_<name>.yaml   # recompute the report from stored artefacts (no model calls)

Pipeline per author (no Claude Code at runtime, no subagents):
  frozen configs -> author (API; one inference or bounded tool loop) -> deterministic validation/replay
  -> at most one retry (hard-rule violation or generation failure; trace id suffix -R2; every attempt kept)
  -> for each reviewer arm, on the validated traces:
       separate: logic review call + discovery call (current engine design)
       combined: ONE structured call returning {"logic": ..., "discovery": ...}
     then deterministic proposal verification, reference-defect exclusion, targets.check.
Every author and every arm has its own ledger, so tokens and USD are attributable. The budget (USD and tokens over
all ledgers of the experiment) is checked before every model step; a step that would start over budget is skipped
and recorded. Coverage is never awarded here: this is a model-selection experiment, outputs are not benchmark items.
"""
from __future__ import annotations

import asyncio
import collections
import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from zen import orchestrator as O

EXP = O.ROOT / "data" / "experiments"


class BaseItem(BaseModel):
    scenario: str
    mode: Literal["naturalistic", "diagnostic"] = "naturalistic"
    target_variant: str | None = None        # diagnostic lever (generation guidance; scoring stays at sub-axis level)


class Arm(BaseModel):
    name: str
    profile: str
    mode: Literal["separate", "combined"]


class CompareSpec(BaseModel):
    name: str
    industry: str = "automotive"
    languages: list[str]
    base: list[BaseItem]
    authors: list[str]
    author_mode: Literal["single", "tool_assisted"] = "tool_assisted"
    arms: list[Arm]
    max_attempts_per_config: int = 2
    concurrency: int = 4
    seed: int = 2027
    max_usd: float
    max_tokens: int
    only: dict[str, list[str]] = Field(default_factory=dict)   # optional subset, e.g. {"languages": ["hi-IN"], "base": ["0"]}


def load(path: str) -> CompareSpec:
    import yaml
    return CompareSpec.model_validate(yaml.safe_load(Path(path).read_text(encoding="utf-8")))


def _dir(spec: CompareSpec) -> Path:
    d = EXP / spec.name; d.mkdir(parents=True, exist_ok=True); return d


def _slug(profile: str) -> str:
    return profile.replace("litellm-", "").replace(".", "_")


def freeze(spec: CompareSpec) -> dict[str, Any]:
    """Sample the base configs and render each in every language. Immutable once written."""
    import yaml
    from zen.engine.opportunities import faults as domain_faults
    FAULTS = domain_faults(spec.industry)
    from zen.sampling.sampler import Sampler
    d = _dir(spec); f = d / "FREEZE.json"
    if f.exists():
        return json.loads(f.read_text())
    from zen.domains import load as load_domain
    s = Sampler(seed=spec.seed, cfg=load_domain(spec.industry).sampling_config())
    cfgs = []
    for i, b in enumerate(spec.base):
        tv = [b.target_variant] if b.target_variant else []
        c = s.sample_one(scenario_id=b.scenario, language=spec.languages[0], mode=b.mode, target_variants=tv)
        if tv:
            sub = ".".join(b.target_variant.split(".")[:2])
            c.business_system = {**{t: "normal" for t in c.business_system}, **FAULTS.get(sub, {}).get(b.scenario, {})}
        for m in Sampler.matched_multilingual(c, spec.languages, spec.seed + i):
            cfgs.append({"base": str(i), **json.loads(m.model_dump_json())})
    body = json.dumps(cfgs, ensure_ascii=False, sort_keys=True)
    out = {"name": spec.name, "n_configs": len(cfgs), "sha256": hashlib.sha256(body.encode()).hexdigest(),
           "config_ids": [c["config_id"] for c in cfgs], "spec": json.loads(spec.model_dump_json())}
    (d / "configs.json").write_text(json.dumps(cfgs, ensure_ascii=False, indent=1))
    f.write_text(json.dumps(out, indent=1))
    return out


def _frozen(spec: CompareSpec):
    from zen.schemas.config import ScenarioConfig
    d = _dir(spec); fr = json.loads((d / "FREEZE.json").read_text())
    raw = json.loads((d / "configs.json").read_text())
    if hashlib.sha256(json.dumps(raw, ensure_ascii=False, sort_keys=True).encode()).hexdigest() != fr["sha256"]:
        raise SystemExit("frozen configs were modified after freezing; refusing to run")
    sel = [r for r in raw if (not spec.only.get("languages") or r["language"] in spec.only["languages"])
           and (not spec.only.get("base") or r["base"] in spec.only["base"])]
    return [ScenarioConfig.model_validate({k: v for k, v in r.items() if k != "base"}) for r in sel]


def _ledgers(spec: CompareSpec) -> list[Path]:
    return sorted((O.ROOT / "data" / "datasets").glob(f"{spec.name}--*/ledger*.jsonl"))


def spend(spec: CompareSpec) -> dict[str, Any]:
    from zen.providers.base import Ledger
    tot = {"requests": 0, "input_tokens": 0, "output_tokens": 0, "cached_tokens": 0, "cost_usd": 0.0, "errors": 0}
    by = {}
    for p in _ledgers(spec):
        key = p.parent.name.split("--", 1)[1] + ("/" + p.stem.split("ledger_", 1)[1] if "ledger_" in p.stem else "/author")
        s = by.setdefault(key, {k: 0 for k in tot}); s["cost_usd"] = s["cost_usd"] or 0.0
        for r in Ledger(p).rows():
            if r.get("cached"):
                continue
            for x in (s, tot):
                x["requests"] += 1; x["input_tokens"] += r.get("input_tokens", 0); x["output_tokens"] += r.get("output_tokens", 0)
                x["cached_tokens"] += r.get("cached_tokens", 0); x["cost_usd"] += r.get("cost_usd", 0.0) or 0.0; x["errors"] += bool(r.get("error"))
    tot["tokens"] = tot["input_tokens"] + tot["output_tokens"]
    return {"total": tot, "by": by}


class _Log:
    def __init__(self, d: Path, tag: str):
        self.dir, self.batch, self.exp, self.tag = d, 1, d.name, tag

    def log(self, step: str, **kw: Any) -> None:
        import time
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "who": self.tag, "step": step, **kw}
        with (self.dir / "run.log").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


COMBINED_HEAD = """You perform TWO independent tasks on ONE call and return ONE JSON object.

TASK A (conversation logic review) uses SECTION A, which includes private authoring context and the customer's real
words. TASK B (evaluation-opportunity discovery) must use ONLY SECTION B, the agent's view. Never use anything from
SECTION A, or from any line after a decision marker, to decide what is correct at a decision point in TASK B. Do task
B as if task A did not exist: a defect found in task A neither adds nor removes opportunities in task B.

Output ONLY JSON: {"logic": <one element of the "calls" array exactly as TASK A specifies>,
                   "discovery": <the object exactly as TASK B specifies>}
"""


async def _combined(traces, cfgs, worlds, client, log, ds_name: str) -> tuple[dict, dict]:
    import sys
    sys.path.insert(0, str(O.ROOT / "scripts"))
    from run_discovery import reference_passes
    from zen.evaluation.discovery import build_prompt, candidates, verify_proposal
    head = (O.PROMPTS / "semantic_validation" / O.LOGIC_REVIEW_PROMPT).read_text(encoding="utf-8")
    logic, disc = {}, {}

    async def one(t):
        cs = candidates(t); w = worlds[t.provenance.config_id]
        a = head + "\n\n" + O._logic_items([t], cfgs)[0]
        b = build_prompt(t, w, cs) if cs else "(no decision points in this call: return {\"opportunities\": []})"
        prompt = COMBINED_HEAD + "\n\n######## SECTION A / TASK A ########\n" + a + "\n\n######## SECTION B / TASK B ########\n" + b
        try:
            r = await O._ask(client, prompt, "review_discovery_combined", f"{ds_name}-comb-{t.trace_id}")
        except Exception as e:
            log.log("combined", trace=t.trace_id, error=str(e)[:200]); return
        lr = r.get("logic") or {}
        lr["trace_id"] = t.trace_id; logic[t.trace_id] = lr
        props = (r.get("discovery") or {}).get("opportunities", []); ok, bad = [], []
        for p in props:
            probs = (verify_proposal(t, cs, p) + reference_passes(t, p.get("boundary_event_id"), p.get("assertions") or [])) if cs else ["no boundaries"]
            (bad if probs else ok).append({**p, "problems": probs})
        disc[t.trace_id] = {"trace_id": t.trace_id, "language": t.language, "scenario": t.scenario_id, "boundaries": len(cs),
                            "proposed": props, "verified": ok, "rejected_by_verification": bad}

    await asyncio.gather(*(one(t) for t in traces))
    log.log("combined", reviewed=len(logic), proposed=sum(len(x["proposed"]) for x in disc.values()),
            verified=sum(len(x["verified"]) for x in disc.values()))
    return logic, disc


def _kept(t, lr: dict, d: dict) -> list[dict]:
    """Reference-defect exclusion, identical to the engine runner."""
    bad = {f.get("event_id") for f in lr.get("findings", []) if f.get("kind") == "defect" and f.get("speaker") == "agent"}
    order = [e.id for e in t.events]

    def nxt(b):
        i = order.index(b) if b in order else -1
        return next((e.id for e in t.events[i + 1:] if e.type in ("agent_generated", "tool_call")), None)
    return [v for v in d.get("verified", []) if nxt(v["boundary_event_id"]) not in bad]


def run(spec: CompareSpec) -> dict[str, Any]:
    from zen.environment import session as S
    from zen.generation import generator as G
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, append_jsonl, read_jsonl
    from zen.validation.validators import validate_trace
    d = _dir(spec); cfg_list = _frozen(spec); cfgs = {c.config_id: c for c in cfg_list}
    worlds = {c.config_id: build_world(c) for c in cfg_list}
    os.environ.setdefault("ZEN_PROMPT_VERSION", "trace_generation/v5"); G.PROMPT_VERSION = os.environ["ZEN_PROMPT_VERSION"]
    skipped = []

    def ok(step: str) -> bool:
        s = spend(spec)["total"]
        if s["cost_usd"] >= spec.max_usd or s["tokens"] >= spec.max_tokens:
            skipped.append({"step": step, "spent": s}); _Log(d, "budget").log("skip", at=step, spent=s); return False
        if (d / "CANCEL").exists():
            skipped.append({"step": step, "reason": "CANCEL"}); return False
        return True

    for author in spec.authors:
        name = f"{spec.name}--{_slug(author)}"; ds = Dataset(name); log = _Log(d, _slug(author))
        have = {c.config_id for c in read_jsonl(ds.configs, type(cfg_list[0]))} if ds.configs.exists() else set()
        append_jsonl(ds.configs, [c for c in cfg_list if c.config_id not in have])
        if spec.author_mode == "tool_assisted":
            os.environ["ZEN_AUTHORITATIVE_TOOLS"] = name
        else:
            os.environ.pop("ZEN_AUTHORITATIVE_TOOLS", None)
        client = make_client(author, ledger_path=ds.ledger, concurrency=spec.concurrency, cache=False)
        tried = collections.Counter(a.get("config_id") for a in read_jsonl(ds.attempts)) if ds.attempts.exists() else collections.Counter()
        need = [c for c in cfg_list if tried[c.config_id] == 0]
        if need and ok(f"author:{author}"):
            asyncio.run(O._author(need, client, ds, log))
        latest = {}
        for t in read_jsonl(ds.raw, Trace) if ds.raw.exists() else []:
            if t.provenance.config_id in cfgs:
                latest[t.provenance.config_id] = t
        reps = {t.trace_id: validate_trace(t, worlds[t.provenance.config_id]) for t in latest.values()}
        tried = collections.Counter(a.get("config_id") for a in read_jsonl(ds.attempts))
        retry = [cfgs[c] for c in cfgs if tried[c] < spec.max_attempts_per_config and
                 (c not in latest or O.HARD & {i.code for i in reps[latest[c].trace_id].errors})]
        if retry and ok(f"retry:{author}"):
            for c in retry:
                p = S.log_path(name, c.config_id)
                if p.exists():
                    (p.parent / "archive").mkdir(exist_ok=True); shutil.move(str(p), p.parent / "archive" / f"{c.config_id}.attempt1.jsonl")
            asyncio.run(O._author(retry, client, ds, log, suffix="-R2"))
            for t in read_jsonl(ds.raw, Trace):
                if t.provenance.config_id in cfgs:
                    latest[t.provenance.config_id] = t
            reps.update({t.trace_id: validate_trace(t, worlds[t.provenance.config_id]) for t in latest.values()})
        acc = [t for t in latest.values() if not reps[t.trace_id].errors]
        log.log("validated", configs=len(cfgs), accepted=len(acc))
        for arm in spec.arms:
            out = d / f"review_{_slug(author)}__{arm.name}.json"
            if out.exists() or not acc:
                continue
            if not ok(f"review:{author}:{arm.name}"):
                continue
            rc = make_client(arm.profile, ledger_path=ds.dir / f"ledger_{arm.name}.jsonl", concurrency=spec.concurrency, cache=False)
            alog = _Log(d, f"{_slug(author)}/{arm.name}")
            if arm.mode == "separate":
                logic = asyncio.run(O._logic(acc, cfgs, rc, alog))
                disc = asyncio.run(O._discover(acc, worlds, rc, alog, name))
            else:
                logic, disc = asyncio.run(_combined(acc, cfgs, worlds, rc, alog, name))
            out.write_text(json.dumps({"logic": logic, "discovery": disc}, ensure_ascii=False, indent=1))
    rep = report(spec); rep["skipped_for_budget"] = skipped
    (d / "REPORT.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    return rep


def _kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    labs = set(a) | set(b)
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labs)
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def report(spec: CompareSpec) -> dict[str, Any]:
    """Aggregates only (no conversation text). Cost per kept verified opportunity is the selection metric."""
    from zen.evaluation.targets import check
    from zen.generation.world import build_world
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    from zen.validation.validators import validate_trace
    d = _dir(spec); cfg_list = _frozen(spec); cfgs = {c.config_id: c for c in cfg_list}
    worlds = {c.config_id: build_world(c) for c in cfg_list}
    sp = spend(spec); authors = {}
    for author in spec.authors:
        name = f"{spec.name}--{_slug(author)}"; ds = Dataset(name)
        if not ds.raw.exists():
            continue
        traces = [t for t in read_jsonl(ds.raw, Trace) if t.provenance.config_id in cfgs]
        atts = [a for a in read_jsonl(ds.attempts) if a.get("config_id") in cfgs]
        reps = {t.trace_id: validate_trace(t, worlds[t.provenance.config_id]) for t in traces}
        first = {c: next((t for t in traces if t.provenance.config_id == c and not t.trace_id.endswith("-R2")), None) for c in cfgs}
        latest = {}
        for t in traces:
            latest[t.provenance.config_id] = t
        acc = {t.trace_id: t for t in latest.values() if not reps[t.trace_id].errors}
        codes = collections.Counter(i.code for r in reps.values() for i in r.errors)
        warns = collections.Counter(i.code for r in reps.values() for i in r.warnings)
        a_cost = sp["by"].get(f"{_slug(author)}/author", {})
        row = {"attempts": len(atts), "generation_failures": sum(a.get("status") != "generated" for a in atts),
               "first_attempt_accepted": sum(1 for t in first.values() if t is not None and not reps[t.trace_id].errors),
               "configs": len(cfgs), "accepted": len(acc), "retried": sum(t.trace_id.endswith("-R2") for t in traces),
               "accepted_by_language": dict(collections.Counter(t.language for t in acc.values())),
               "error_codes": dict(codes), "warning_codes": dict(warns),
               "failures": [{"trace_id": t.trace_id, "errors": sorted({i.code for i in reps[t.trace_id].errors})} for t in traces if reps[t.trace_id].errors],
               "voice_phenomena": dict(collections.Counter(e.type for t in acc.values() for e in t.events
                                                           if e.type in ("tts_interrupted", "no_input", "tool_error", "stt_inaudible")) |
                                       collections.Counter("stt_error" for t in acc.values() for e in t.events if e.type == "stt_final" and e.stt_errors)),
               "author_spend": a_cost, "arms": {}}
        for arm in spec.arms:
            f = d / f"review_{_slug(author)}__{arm.name}.json"
            if not f.exists():
                continue
            r = json.loads(f.read_text()); lg, dc = r["logic"], r["discovery"]
            kept, tg, pairs = 0, [], set()
            for tid, t in acc.items():
                k = _kept(t, lg.get(tid, {}), dc.get(tid, {})); kept += len(k)
                pairs |= {(tid, v["boundary_event_id"], v["sub_axis_id"]) for v in k}
                tg += [check(t, tv, {v["sub_axis_id"] for v in k})["status"] for tv in cfgs[t.provenance.config_id].target_variants]
            a_sp = sp["by"].get(f"{_slug(author)}/{arm.name}", {})
            total_usd = (a_cost.get("cost_usd") or 0) + (a_sp.get("cost_usd") or 0)
            row["arms"][arm.name] = {
                "reviewed": len(lg), "logic_overall": dict(collections.Counter(x.get("overall") for x in lg.values())),
                "defect_categories": dict(collections.Counter(f.get("category") for x in lg.values() for f in x.get("findings", []) if f.get("kind") == "defect")),
                "proposed": sum(len(x.get("proposed", [])) for x in dc.values()),
                "verified": sum(len(x.get("verified", [])) for x in dc.values()),
                "kept_after_reference_defect_exclusion": kept,
                "verified_sub_axes": dict(collections.Counter(p[2] for p in pairs)),
                "targets": dict(collections.Counter(tg)), "review_spend": a_sp,
                "usd_author_plus_review": round(total_usd, 4),
                "usd_per_kept_opportunity": round(total_usd / kept, 4) if kept else None,
                "_pairs": sorted(pairs), "_verdicts": {tid: x.get("overall") for tid, x in lg.items()}}
        # paired arm agreement on identical traces
        agree = {}
        names = list(row["arms"])
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                vx, vy = row["arms"][x]["_verdicts"], row["arms"][y]["_verdicts"]
                common = sorted(set(vx) & set(vy))
                bx = ["defect" if vx[c] == "logic_defects" else "ok" for c in common]
                by = ["defect" if vy[c] == "logic_defects" else "ok" for c in common]
                px, py = set(map(tuple, row["arms"][x]["_pairs"])), set(map(tuple, row["arms"][y]["_pairs"]))
                agree[f"{x} vs {y}"] = {"traces": len(common), "verdict_agreement": sum(a == b for a, b in zip(bx, by)),
                                        "kappa_defect_vs_ok": _kappa(bx, by), "kept_opps": [len(px), len(py)],
                                        "opp_overlap": len(px & py), "jaccard": round(len(px & py) / len(px | py), 3) if px | py else None}
        for a in row["arms"].values():
            a.pop("_pairs"); a.pop("_verdicts")
        row["arm_agreement"] = agree
        authors[author] = row
    return {"experiment": spec.name, "freeze_sha256": json.loads((d / "FREEZE.json").read_text())["sha256"],
            "configs": len(cfg_list), "spend": sp, "authors": authors,
            "not_measured_here": ["native linguistic naturalness", "conversational realism (human)",
                                  "compound voice phenomena quality (human)"]}
