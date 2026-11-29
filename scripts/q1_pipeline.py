"""Q1 controlled mechanism qualification: ONE resumable, stage-checkpointed pipeline (2026-11-20).
  plan      qualified coverage (independent families) -> adaptive deficits -> evaluation-aware synthesis plan (no calls)
  synth     autonomous situation synthesis for the planned archetypes (validator-checked; all proposals kept)
  screen    run_screening.py on the predeclared (situation, method) cells, <= 9 attempts, every attempt persisted
  downstream measure_downstream.py: validation -> discovery -> verification -> mutation qualification -> checkpoints
  dual      Deployer and Zen candidate execution on items qualified in both modes, ONE common scoring contract
  coverage  coverage_matrix.py update from qualified evidence
  cost      ledger aggregation per stage / method
Each stage writes STAGE_<name>.json when done and is skipped on resume. Usage:
  python scripts/q1_pipeline.py <out_dir> <stage|all> [--mock]"""
import asyncio, collections, glob, hashlib, json, os, subprocess, sys
from pathlib import Path

import yaml

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
STAGE, MOCK = sys.argv[2], "--mock" in sys.argv
EXP = Path.home() / "zen_experiments"
REPO = Path(__file__).resolve().parents[1]
PY = str(REPO / ".venv/bin/python")
LED = OUT / "api_ledger.jsonl"
CONTROLLED = ["SIT-SALES-01", "SIT-ESTIMATE-01", "SIT-COMPLAINT-01"]
CANDS = ["litellm-deepseek-v4.1-flash", "litellm-gemini-3.7-flash"]
ENV = {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(EXP / "resources/interaction_exemplars_v1.json"),
       "ZEN_DEPLOYER_PROMPT": "2"}


def done(name):
    return (OUT / f"STAGE_{name}.json").exists()


def mark(name, obj):
    (OUT / f"STAGE_{name}.json").write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str))


def stage_plan():
    from zen.evaluation.contracts import contracts
    from zen.simulation.synthesis import plan_synthesis
    rows = [json.loads(l) for l in (EXP / "dual-prompt-v1/dual_results.jsonl").read_text().splitlines() if l.strip()]
    fam = collections.defaultdict(set)
    for r in rows:
        for s in r["sub_axes"]:
            fam[s].add(r["record"].split("/")[1].split("__")[0])
    q = {(s, "hi-IN"): len(f) for s, f in fam.items()}                 # independent situation families, not checkpoints
    targets = {sa: 2 for sa, v in contracts().items() if str(v.get("status", "")).startswith("supported")}
    plan, seen = [], set()
    for p in plan_synthesis(q, targets, "hi-IN", max_situations=8, seed=1):
        if p["archetype"] not in seen and len(plan) < 3:
            seen.add(p["archetype"]); plan.append(p)
    mark("plan", {"qualified_families": {f"{k[0]}": v for k, v in q.items()}, "targets": targets, "plan": plan})


async def stage_synth():
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize
    plan = json.loads((OUT / "STAGE_plan.json").read_text())["plan"]
    log = []
    cl = PrivacyGuardClient(make_client("mock-author" if MOCK else "litellm-sonnet", ledger_path=LED, cache=False), set(), log)
    chosen, allp = [], []
    for p in plan:
        res = await synthesize(p["archetype"], "hi-IN", 2, cl, seed=11, target_sub_axes=p["target_sub_axes"])
        allp += res
        ok = [r for r in res if r.get("situation") and not r["problems"]]
        if ok:
            s = dict(ok[0]["situation"]); s["status"] = "approved"
            s["assumptions"] = list(s.get("assumptions") or []) + ["Q1: auto-approved after validator checks under the Q1 authorisation (2026-11-20); NOT domain-team reviewed"]
            if not MOCK:
                (situations_dir() / f"{s['id']}.yaml").write_text(yaml.safe_dump(s, allow_unicode=True, sort_keys=False))
            chosen.append({"id": s["id"], "archetype": p["archetype"], "target_sub_axes": p["target_sub_axes"]})
    (OUT / "synthesized_all.json").write_text(json.dumps({"privacy_log": log, "proposals": allp}, ensure_ascii=False, indent=1))
    mark("synth", {"proposed": len(allp), "valid": sum(1 for r in allp if not r["problems"]), "chosen": chosen})


def stage_screen():
    syn = [c["id"] for c in json.loads((OUT / "STAGE_synth.json").read_text())["chosen"]]
    sits = CONTROLLED + syn
    # predeclared cells (9): optimised C on all controlled + fresh; A baseline on 2 controlled + 1 fresh
    cells = [(s, "C") for s in sits] + [("SIT-SALES-01", "A"), ("SIT-COMPLAINT-01", "A")] + ([(syn[0], "A")] if syn else [])
    cells = cells[:9]
    base = yaml.safe_load((REPO / "experiments/screening_v3.yaml").read_text())
    cfg = {**base, "name": "screening-q1", "situations": sits, "methods": ["A", "C"],
           "realisation": {"customer": "sonnet, conversational framing, interaction exemplars (model-generated, other families), compact context",
                           "agent": "sonnet, existing framing, Deployer prompt components/2, no exemplars", "director": "conditional"},
           "predeclared_cells": [list(c) for c in cells],
           "comparison_criteria": ["acceptance (validator-clean, non-quarantined)", "information integrity", "turn shape vs V3 (median, p90, share<=3 words)",
                                   "qualified items per attempt", "cost per attempt / accepted / qualified item"],
           "persistence": {"local_dir": str(EXP / "screening-q1"),
                           "sync_command": f"mkdir -p {EXP}_backup/screening-q1 && cp -p {{path}} {EXP}_backup/screening-q1/",
                           "verify_command": f"cmp {{path}} {EXP}_backup/screening-q1/$(basename {{path}})"}}
    p = REPO / "experiments/screening_q1.yaml"; p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
    env = {**os.environ, **ENV}
    rcs = []
    for i, (sid, m) in enumerate(cells):          # run_screening --only takes one cell; the manifest is appended per cell
        args = [PY, str(REPO / "scripts/run_screening.py"), str(p), "--only", f"{sid},{m}"] + (["--mock"] if MOCK else [])
        rcs.append(subprocess.run(args, env=env, cwd=REPO).returncode)
    r = type("R", (), {"returncode": max(rcs) if rcs else 0})
    mark("screen", {"cells": cells, "returncode": r.returncode, "config_sha256": hashlib.sha256(p.read_bytes()).hexdigest()})


def stage_downstream():
    d = EXP / ("screening-q1" + ("-mock" if MOCK else ""))
    recs = [f for f in sorted(glob.glob(str(d / "SIT-*__*__a*.json")) + glob.glob(str(d / "SYN-*__*__a*.json")))
            if (json.loads(Path(f).read_text()).get("trace") or {}).get("events")]
    r = subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(OUT / "downstream")] + recs, env={**os.environ, **ENV}, cwd=REPO)
    mark("downstream", {"records": recs, "returncode": r.returncode})


async def stage_dual():
    from zen.evaluation.evaluator import evaluate
    from zen.evaluation.harden import harden_entry
    from zen.evaluation.prompt_modes import annotate, in_mode, prompts_for
    from zen.execution.runner import run_checkpoint
    from zen.providers.base import make_client
    from zen.schemas.checkpoint import Checkpoint
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build, load, situations_dir
    ds = OUT / "downstream"
    cps = [Checkpoint.model_validate_json(l) for l in (ds / "qualified_checkpoints.jsonl").read_text().splitlines() if l.strip()] \
        if (ds / "qualified_checkpoints.jsonl").exists() else []
    gen = make_client("litellm-sonnet", ledger_path=LED, cache=False); gem = make_client("litellm-gemini-3.7-flash", ledger_path=LED, cache=False)
    judge = make_client("litellm-sonnet", ledger_path=LED, cache=False)
    cands = {c: make_client(c, ledger_path=LED, cache=False) for c in CANDS}
    have = {json.loads(l)["checkpoint_id"] for l in (OUT / "dual_results.jsonl").read_text().splitlines()} if (OUT / "dual_results.jsonl").exists() else set()
    sem = asyncio.Semaphore(4)
    SRC = {}
    for f in glob.glob(str(ds / "*__downstream.json")):
        d = json.loads(Path(f).read_text())
        for o in d["hardened"].get("verified", []):
            k = (o.get("qualification") or {}).get("item_key")
            if k:
                from zen.simulation.audit import trace_gate
                g = trace_gate(json.loads(Path(d["record"]).read_text()))
                SRC[k] = {"record": d["record"], "validation_errors": d["validation_errors"] + g["reasons"],
                          "opp": {x: y for x, y in o.items() if x not in ("qualification", "problems")}}

    async def one(cp):
        if cp.checkpoint_id in have:
            return
        async with sem:
            q = cp.hidden.qualification or {}
            src = SRC.get(q.get("item_key"))
            t = opp = None
            if src:
                t = Trace.model_validate(json.loads(Path(src["record"]).read_text())["trace"]); opp = src["opp"]
            row = {"checkpoint_id": cp.checkpoint_id, "item_key": q.get("item_key"), "sub_axes": cp.hidden.applicable_sub_axis_ids,
                   "contract_sha256": hashlib.sha256(json.dumps([a.model_dump() for a in cp.hidden.assertions], sort_keys=True, ensure_ascii=False).encode()).hexdigest(),
                   "runs": []}
            if t is None:
                row["zen_qualified"] = None; row["note"] = "source trace not resolvable from qualification record"
            else:
                sit = load(situations_dir() / f"{t.provenance.config_id.removeprefix('SIT-')}.yaml"); w = build(sit)
                pm = prompts_for(t); cpa = annotate(cp, t); row["applicability"] = cpa.mode_applicability
                row["prompt_identity"] = {m: {k: v for k, v in pm[m].items() if k != "text"} for m in ("deployer", "zen")}
                if src and src["validation_errors"]:
                    row["zen_qualified"] = None; row["excluded"] = f"source trace not validator-clean: {src['validation_errors']}"
                    opp = None
                if opp:
                    hz = await harden_entry(t.model_copy(update={"agent_system_prompt": pm["zen"]["text"]}), w, {"verified": [opp]}, gen, gem, gem)
                    row["zen_qualified"] = bool(hz["verified"]); row["zen_qualification_log"] = hz.get("mutation_log")
                else:
                    row["zen_qualified"] = None
                for cname, cl in (cands.items() if opp else []):
                    for mode in ("deployer", "zen"):
                        if mode == "zen" and not row["zen_qualified"]:
                            row["runs"].append({"candidate": cname, "mode": mode, "skipped": "not qualified in zen"}); continue
                        ck = cpa if mode == "deployer" else in_mode(cpa, "zen")      # SAME contract, prompt swapped
                        er = await run_checkpoint(ck, cl, benchmark_version="q1", candidate_label=cname)
                        ev = await evaluate(ck, er, judge)
                        row["runs"].append({"candidate": cname, "mode": mode, "system_prompt_sha256": er.system_prompt_sha256, "error": er.error,
                                            "served": (er.steps[-1].get("model") if er.steps else None), "cost_usd": er.usage.cost_usd,
                                            "verdicts": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict} for r in ev.results]})
            with open(OUT / "dual_results.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    await asyncio.gather(*(one(c) for c in cps))
    mark("dual", {"checkpoints": len(cps)})


def stage_coverage():
    r = subprocess.run([PY, str(REPO / "scripts/coverage_matrix.py"), str(OUT / "downstream"), str(OUT / "coverage"), "2"], cwd=REPO)
    mark("coverage", {"returncode": r.returncode})


def stage_cost():
    rows = []
    for f in [LED, *glob.glob(str(EXP / "screening-q1/**/api_ledger*.jsonl"), recursive=True), *glob.glob(str(OUT / "downstream/api_ledger.jsonl"))]:
        if Path(f).exists():
            rows += [json.loads(l) for l in Path(f).read_text().splitlines() if l.strip()]
    by = collections.defaultdict(lambda: [0, 0.0])
    for r in rows:
        k = r.get("stage") or "?"; by[k][0] += 1; by[k][1] += r.get("cost_usd") or 0
    mark("cost", {"total_usd": round(sum(v[1] for v in by.values()), 4), "by_stage": {k: {"requests": v[0], "usd": round(v[1], 4)} for k, v in sorted(by.items())}})


ORDER = [("plan", stage_plan), ("synth", stage_synth), ("screen", stage_screen), ("downstream", stage_downstream),
         ("dual", stage_dual), ("coverage", stage_coverage), ("cost", stage_cost)]
for name, fn in ORDER:
    if STAGE not in ("all", name) or (done(name) and name != "cost"):
        continue
    print("== stage", name, flush=True)
    res = fn()
    if asyncio.iscoroutine(res):
        asyncio.run(res)
