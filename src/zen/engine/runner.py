"""Autonomous, resumable, budget-bounded run loop driven by a DatasetSpec. No Claude Code, no subagents.

round: plan (adaptive) -> sample configs -> author (API; single or tool_assisted) -> validate/replay -> bounded retry
       -> logic review (API) -> discovery (API) + deterministic verification -> reference-defect exclusion
       -> target realisation -> ledger update -> stop check -> persist
Stops: coverage satisfied | max accepted | max attempts | token/usd budget | only infeasible deficits remain | CANCEL
file | repeated systemic hard-rule violations. State lives in <run_dir>/ledger.json; resume continues mid-round."""
from __future__ import annotations

import asyncio
import json
import os
import random
import shutil
from pathlib import Path
from typing import Any

from zen import orchestrator as O
from zen.engine.feasibility import feasibility
from zen.engine.ledger import RunLedger
from zen.engine.opportunities import LEVERS, faults as domain_faults
from zen.engine.planner import deficits, plan_round
from zen.engine.spec import DatasetSpec

RUNS = O.ROOT / "data" / "runs"


class _Log:
    def __init__(self, d: Path, rnd: int):
        self.dir, self.batch, self.exp = d, rnd, d.name

    def log(self, step: str, **kw: Any) -> None:
        import time
        row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "round": self.batch, "step": step, **kw}
        with (self.dir / "run.log").open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")


def _cost(ds) -> dict[str, Any]:
    from zen.providers.base import Ledger
    rows = [r for r in Ledger(ds.ledger).rows() if not r.get("cached")]
    by = {}
    for r in rows:
        s = by.setdefault(r.get("stage", "?"), {"requests": 0, "input_tokens": 0, "output_tokens": 0, "cached_tokens": 0, "cost_usd": 0.0, "errors": 0})
        s["requests"] += 1; s["input_tokens"] += r.get("input_tokens", 0); s["output_tokens"] += r.get("output_tokens", 0)
        s["cached_tokens"] += r.get("cached_tokens", 0); s["cost_usd"] += r.get("cost_usd", 0.0) or 0.0; s["errors"] += bool(r.get("error"))
    tot = {k: sum(v[k] for v in by.values()) for k in ("requests", "input_tokens", "output_tokens", "cached_tokens", "cost_usd")}
    return {"by_stage": by, "total": tot, "tokens": tot["input_tokens"] + tot["output_tokens"]}


def _mutation_clients(spec: DatasetSpec, ds):
    from zen.providers.base import make_client
    gen = make_client(spec.reviewer.get("mutation_generator", spec.author["profile"]), ledger_path=ds.ledger, cache=False)
    judge = make_client(spec.reviewer.get("judge", spec.reviewer["profile"]), ledger_path=ds.ledger, cache=False)
    rep = make_client(spec.reviewer.get("repairer", spec.reviewer["profile"]), ledger_path=ds.ledger, cache=False)
    if spec.budget.max_usd is not None:
        g = lambda worst: _cost(ds)["total"]["cost_usd"] + worst <= spec.budget.max_usd
        gen.guard = judge.guard = rep.guard = g
    return gen, judge, rep


async def _harden(disc: dict, acc: dict, worlds: dict, spec: DatasetSpec, ds, log, all_proposals: bool = False) -> dict:
    from zen.evaluation.harden import harden_entry
    gen, judge, rep = _mutation_clients(spec, ds)
    by_id = {t.trace_id: t for t in acc.values()}
    out = dict(disc)
    for tid, entry in disc.items():
        t = by_id.get(tid)
        if t is None or not entry.get("proposed" if all_proposals else "verified"):
            continue
        from zen.evaluation.harden import requalify
        out[tid] = requalify(await harden_entry(t, worlds[t.provenance.config_id], entry, gen, judge, rep, all_proposals=all_proposals))
    log.log("mutation_gate", before=sum(len(e.get("verified_before_mutation", e.get("verified", []))) for e in out.values()),
            after=sum(len(e.get("verified", [])) for e in out.values()))
    return out


def revalidate(spec: DatasetSpec, name: str | None = None) -> dict:
    """Apply the mutation gate to an existing run's discovery results; recompute coverage and export. Originals kept."""
    import shutil
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    name = name or spec.name; run_dir = RUNS / name; ds = Dataset(name); led = RunLedger(run_dir / "ledger.json")
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    acc_ids = {a["trace_id"] for a in led.d["accepted"]}
    traces = {t.trace_id: t for t in read_jsonl(ds.raw, Trace) if t.trace_id in acc_ids}
    worlds = {t.provenance.config_id: build_world(cfgs[t.provenance.config_id]) for t in traces.values()}
    logic = {x.get("trace_id"): x for f in sorted(run_dir.glob("logic_r*.json")) for x in json.load(open(f))}
    log = _Log(run_dir, led.d["rounds"])
    for f in sorted(run_dir.glob("discovery_r*.json")):
        if f.name.endswith(".pre_mutation.json"):
            continue
        orig = f.with_name(f.stem + ".pre_mutation.json")
        if not orig.exists():
            shutil.copy(f, orig)
        disc = {x["trace_id"]: x for x in json.load(open(orig))}
        hard = asyncio.run(_harden(disc, traces, worlds, spec, ds, log, all_proposals=True))
        f.write_text(json.dumps(list(hard.values()), ensure_ascii=False, indent=1))
        for a in led.d["accepted"]:
            if a["trace_id"] in hard:
                kept = kept_opportunities(traces[a["trace_id"]], logic.get(a["trace_id"], {}), hard[a["trace_id"]])
                a["verified_sub_axes_pre_mutation"] = a.get("verified_sub_axes_pre_mutation", a["verified_sub_axes"])
                a["verified_sub_axes"] = sorted({v["sub_axis_id"] for v in kept})
    led.save()
    from zen.engine.export import export
    export(spec, name)
    return {"accepted": len(led.d["accepted"]),
            "verified_sub_axes_before": sum(len(a.get("verified_sub_axes_pre_mutation", [])) for a in led.d["accepted"]),
            "verified_sub_axes_after": sum(len(a["verified_sub_axes"]) for a in led.d["accepted"]), "cost": _cost(ds)["total"]}


def kept_opportunities(t, logic_result: dict, disc_result: dict) -> list[dict]:
    """Verified opportunities minus those whose expected behaviour would come from a reference-agent defect flagged by
    semantic review. The single definition used by coverage accounting AND export."""
    bad = {f.get("event_id") for f in (logic_result or {}).get("findings", []) if f.get("kind") == "defect" and f.get("speaker") == "agent"}
    order = [e.id for e in t.events]

    def nxt(b):
        i = order.index(b) if b in order else -1
        return next((e.id for e in t.events[i + 1:] if e.type in ("agent_generated", "tool_call")), None)
    # integrity (2026-11-19): coverage, like export, counts only opportunities with a qualification record from the gate
    return [v for v in (disc_result or {}).get("verified", []) if (nxt(v["boundary_event_id"]) not in bad or __import__("zen.evaluation.mutation", fromlist=["x"]).reference_mode() == "independent") and v.get("qualification")]


def _stop(spec: DatasetSpec, led: RunLedger, feas, ds, run_dir: Path) -> str | None:
    c = _cost(ds); acc = len(led.d["accepted"]); att = len(led.d["attempts"])
    if (run_dir / "CANCEL").exists(): return "cancelled"
    if c["tokens"] >= spec.budget.max_tokens: return "budget_tokens"
    if spec.budget.max_usd is not None and c["total"]["cost_usd"] >= spec.budget.max_usd: return "budget_usd"
    if acc >= spec.budget.max_calls_accepted: return "max_accepted"
    if att >= spec.budget.max_attempts: return "max_attempts"
    bus = led.business(); scs = feas["business"]["scenarios"]
    from zen.engine.planner import business_deficits
    bd = business_deficits(spec, led, scs)      # realised scenarios / transitions / full compositions, not planned calls
    bmet = all(bd[s]["total"] == 0 and len(bus["outcomes_per_scenario"].get(s, [])) >= spec.business.get("min_distinct_outcomes_per_scenario", 1)
               for s in scs)
    if bmet and not deficits(spec, led, feas): return "coverage_satisfied"
    if not deficits(spec, led, feas) and all(bd[s]["stalled"] or bd[s]["total"] == 0 for s in scs) and any(bd[s]["stalled"] for s in scs):
        led.d["stalled_business"] = {s: {k: bd[s][k] for k in ("total", "attempted", "full")} for s in scs if bd[s]["stalled"]}
        return "only_stalled_business_deficits"
    return None


def run(spec: DatasetSpec, name: str | None = None, max_rounds: int | None = None) -> dict[str, Any]:
    from zen.environment import session as S
    from zen.evaluation.targets import check
    from zen.generation import generator as G
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.sampling.sampler import Sampler
    from zen.schemas.config import ScenarioConfig
    from zen.storage.store import Dataset, append_jsonl, read_jsonl
    import yaml
    name = name or spec.name; run_dir = RUNS / name; run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "spec.json").write_text(spec.model_dump_json(indent=1))
    ds = Dataset(name); led = RunLedger(run_dir / "ledger.json"); feas = feasibility(spec)
    (run_dir / "feasibility.json").write_text(json.dumps(feas, ensure_ascii=False, indent=1))
    os.environ["ZEN_AUTHORITATIVE_TOOLS"] = name; os.environ.setdefault("ZEN_PROMPT_VERSION", "trace_generation/v5")
    G.PROMPT_VERSION = os.environ["ZEN_PROMPT_VERSION"]
    a_client = make_client(spec.author["profile"], ledger_path=ds.ledger, concurrency=spec.concurrency)
    r_client = make_client(spec.reviewer["profile"], ledger_path=ds.ledger, concurrency=spec.concurrency)
    if a_client.p.kind == "handoff":
        raise SystemExit("author profile is a file handoff; the engine needs an API (or mock) provider")
    if spec.budget.max_usd is not None:              # refuse any request whose worst case would exceed the budget
        guard = lambda worst: _cost(ds)["total"]["cost_usd"] + worst <= spec.budget.max_usd
        a_client.guard = r_client.guard = guard
    if spec.author["mode"] == "single":
        os.environ.pop("ZEN_AUTHORITATIVE_TOOLS")   # one inference, tool results written by the author, verified by replay
    from zen.domains import load as load_domain
    sampler = Sampler(seed=spec.seed + led.d["rounds"], cfg=load_domain(spec.industry).sampling_config())
    rng = random.Random(spec.seed + led.d["rounds"])
    led.d["status"] = "running"; led.save(); rounds = 0
    while True:
        reason = _stop(spec, led, feas, ds, run_dir)
        if reason or (max_rounds is not None and rounds >= max_rounds):
            break
        log = _Log(run_dir, led.d["rounds"] + 1)
        cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
        if not led.d["inflight"]:                         # plan a new round
            picks = plan_round(spec, led, spec.round_size, rng); new = []
            for p in picks:
                tv = []
                if p["target"]:
                    lv = LEVERS[p["target"]]; tv = [lv[led.d["rounds"] % len(lv)]]
                c = sampler.sample_one(scenario_id=p["scenario"], language=p["language"], mode="diagnostic" if tv else "naturalistic", target_variants=tv,
                                      customer_reason=p.get("customer_reason"), circumstance=p.get("circumstance"))
                if tv:
                    c.business_system = {**{t: "normal" for t in c.business_system}, **domain_faults(spec.industry).get(p["target"], {}).get(p["scenario"], {})}
                c.selection = {"kind": "diagnostic_lever" if tv else "coverage_reconfigured" if (p.get("customer_reason") or p.get("circumstance")) else
                               "exploration" if p.get("why") == "exploration" else "natural_population", "why": p.get("why")}
                new.append(c); led.d.setdefault("plans", []).append({**p, "config_id": c.config_id, "round": led.d["rounds"] + 1})
            append_jsonl(ds.configs, new); cfgs.update({c.config_id: c for c in new})
            led.d["inflight"] = [c.config_id for c in new]; led.save(); log.log("plan", picks=[led.d["plans"][-len(new):]])
        todo = [cfgs[i] for i in led.d["inflight"]]
        worlds = {c.config_id: build_world(c) for c in todo}
        authored = {a.get("config_id") for a in read_jsonl(ds.attempts) if a.get("config_id") in led.d["inflight"]}
        need = [c for c in todo if c.config_id not in authored]
        if need:
            asyncio.run(O._author(need, a_client, ds, log))
        if os.environ.get("ZEN_ENGINE_CRASH_AFTER") == "author":   # test hook: simulate an interruption
            raise RuntimeError("simulated crash after authoring")
        from zen.schemas.trace import Trace
        raw = [t for t in read_jsonl(ds.raw, Trace) if t.provenance.config_id in led.d["inflight"]]
        latest = {}
        for t in raw:
            latest[t.provenance.config_id] = t
        reps = O._validate(ds, latest.values(), worlds)
        hard = [c for c, t in latest.items() if O.HARD & {i.code for i in reps[t.trace_id].errors}]
        failed = [c for c in led.d["inflight"] if c not in latest]
        retry = [cfgs[c] for c in hard + failed
                 if sum(a.get("config_id") == c for a in read_jsonl(ds.attempts)) < spec.retry["max_generation_attempts_per_config"]]
        if retry and not _stop(spec, led, feas, ds, run_dir):
            for c in retry:
                p = S.log_path(name, c.config_id)
                if p.exists():
                    (p.parent / "archive").mkdir(exist_ok=True); shutil.move(str(p), p.parent / "archive" / f"{c.config_id}.r{led.d['rounds'] + 1}.jsonl")
            asyncio.run(O._author(retry, a_client, ds, log, suffix="-R2"))
            raw = [t for t in read_jsonl(ds.raw, Trace) if t.provenance.config_id in led.d["inflight"]]
            for t in raw:
                latest[t.provenance.config_id] = t
            reps.update(O._validate(ds, latest.values(), worlds))
        acc = {t.trace_id: t for t in latest.values() if not reps[t.trace_id].errors}
        logic = asyncio.run(O._logic(list(acc.values()), cfgs, r_client, log)) if acc else {}
        disc = asyncio.run(O._discover(list(acc.values()), worlds, r_client, log, name)) if acc else {}
        if disc and spec.reviewer.get("mutation_gate", "on") == "on":   # verified only if assertions survive mutation testing
            disc = asyncio.run(_harden(disc, acc, worlds, spec, ds, log))
        tokens_now = _cost(ds)["tokens"]
        for c in led.d["inflight"]:
            t = latest.get(c); ok = t is not None and t.trace_id in acc
            led.d["attempts"].append({"config_id": c, "scenario": cfgs[c].scenario_id, "trace_id": t.trace_id if t else None, "accepted": ok,
                                      "errors": sorted({i.code for i in reps[t.trace_id].errors}) if t else ["generation_failed"], "round": led.d["rounds"] + 1})
            if not ok:
                continue
            lr = logic.get(t.trace_id, {}); d = disc.get(t.trace_id, {})
            kept = kept_opportunities(t, lr, d)
            subs = sorted({v["sub_axis_id"] for v in kept})
            tg = [check(t, tv, set(subs)) for tv in cfgs[c].target_variants]
            # a diagnostic target's sub-axis counts only if realised; other verified sub-axes count as observed
            subs = [s for s in subs if not any(x["target"].startswith(s + ".") and x["status"] != "realised" for x in tg)]
            phen = sorted({e.type for e in t.events if e.type in ("tts_interrupted", "no_input", "tool_error", "stt_inaudible")} |
                          ({"stt_error"} if any(e.stt_errors for e in t.events if e.type == "stt_final") else set()))
            from zen.registries.domain import load_scenarios
            from zen.evaluation.business_path import analyse
            sdef = load_scenarios(spec.industry)[t.scenario_id]
            receipts, _ = S.read_log(name, c)
            from zen.domain.composition import contract as _contract
            bpath = analyse(spec.industry, sdef.catalog_scenarios, sdef.composite, receipts, t.terminal_state, _contract(sdef))
            led.d["accepted"].append({"business_path": bpath, "customer_reason": cfgs[c].customer.get("reason"),
                                      "selection": (cfgs[c].selection or {}).get("kind", "natural_population"), "trace_id": t.trace_id, "config_id": c, "scenario": t.scenario_id, "language": t.language, "mode": t.mode,
                                      "direction": sdef.direction, "family": t.family_id,
                                      "outcome": t.terminal_state, "tool_path": " → ".join(e.tool_name for e in t.events if e.type == "tool_call") or "-",
                                      "verified_sub_axes": subs, "targets": [{k: x[k] for k in ("target", "status")} for x in tg],
                                      "logic": lr.get("overall"), "excluded": len(d.get("verified", [])) - len(kept), "phenomena": phen})
        (run_dir / f"discovery_r{led.d['rounds'] + 1}.json").write_text(json.dumps(list(disc.values()), ensure_ascii=False, indent=1))
        (run_dir / f"logic_r{led.d['rounds'] + 1}.json").write_text(json.dumps(list(logic.values()), ensure_ascii=False, indent=1))
        led.d["rounds"] += 1; led.d["inflight"] = []; rounds += 1
        led.d["tokens"] = tokens_now; led.save()
        log.log("round_done", accepted=len(led.d["accepted"]), attempts=len(led.d["attempts"]), tokens=tokens_now,
                evaluation=led.evaluation()["parents_per_sub_axis"])
        hard_recent = [a for a in led.d["attempts"][-spec.round_size:] if "authoritative_observation_violated" in a["errors"]]
        if len(hard_recent) >= 2:
            reason = "systemic_hard_rule_violations"; break
    reason = reason or ("paused_after_max_rounds" if max_rounds is not None else None)
    remaining = deficits(spec, led, feas)
    led.d["status"] = reason or "stopped"; led.d["remaining_deficits"] = {f"{k[0]}{'/' + k[1] if k[1] else ''}": v for k, v in remaining.items()}
    led.d["infeasible"] = [t for t in feas["targets"] if t["status"] == "infeasible"]; led.save()
    from zen.engine.export import export
    export(spec, name)
    return {"status": led.d["status"], "accepted": len(led.d["accepted"]), "attempts": len(led.d["attempts"]), "rounds": led.d["rounds"],
            "remaining_deficits": led.d["remaining_deficits"], "infeasible": [t["sub_axis"] for t in led.d["infeasible"]], "cost": _cost(ds)["total"]}
