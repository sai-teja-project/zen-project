"""Q2-Hindi mechanism experiment (design: docs/experiments/Q2_HINDI_MECHANISM_DESIGN.md). One resumable pipeline:
  synth      3 fresh evaluation-aware situations from CORRECTED coverage (levers compiled to mechanisms)
  screen     control arm (Q1 configuration) on 6 matched situations; treatment arm (production-conditioned) on the same
             6 + 3 fresh. Every attempt persisted per arm.
  downstream validation -> discovery -> verification -> mutation qualification -> gated checkpoint export (per arm)
  dual       Deployer/Zen candidate execution on eligible items, ONE common scoring contract
  metrics    deterministic conversation metrics per arm + distance to the held-out production reference
  cost       ledger aggregation per arm and stage
Usage: python scripts/q2_pipeline.py <out_dir> <stage|all>"""
import asyncio, collections, glob, hashlib, json, os, subprocess, sys
from pathlib import Path

import yaml

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
STAGE = sys.argv[2]
EXP = Path.home() / "zen_experiments"; PRIV = Path.home() / "zen_private_prod/interaction_resources"
REPO = Path(__file__).resolve().parents[1]; PY = str(REPO / ".venv/bin/python")
LED = OUT / "api_ledger.jsonl"
MATCHED = ["SIT-SALES-01", "SIT-ESTIMATE-01", "SIT-COMPLAINT-01", "SYN-414605FD-L", "SYN-4EB975CB-L", "SYN-2617A067-L"]
CANDS = ["litellm-deepseek-v4.1-flash", "litellm-gemini-3.7-flash"]
ARMS = {"control": {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(EXP / "resources/interaction_exemplars_v1.json"),
                    "ZEN_DEPLOYER_PROMPT": "2", "ZEN_AGENT_EXEMPLARS": ""},
        "treatment": {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(PRIV / "exemplars_customer_prod_v1.json"),
                      "ZEN_AGENT_EXEMPLARS": str(PRIV / "exemplars_agent_prod_v1.json"), "ZEN_DEPLOYER_PROMPT": "2"}}


def done(n): return (OUT / f"STAGE_{n}.json").exists()
def mark(n, o): (OUT / f"STAGE_{n}.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=str))


async def stage_synth():
    from zen.evaluation.contracts import contracts
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import plan_synthesis, synthesize
    cov = json.loads((EXP / "q1/COVERAGE_CORRECTED.json").read_text())["by_sub_axis"]
    q = {(s, "hi-IN"): v["families"] for s, v in cov.items()}
    targets = {sa: 2 for sa, v in contracts().items() if str(v.get("status", "")).startswith("supported")}
    used = {"AUT-ARCH-ESTIMATE", "AUT-ARCH-RESCHEDULE", "AUT-ARCH-SALES-EMI"}   # prefer archetypes not yet in Q1
    plan, seen = [], set()
    for p in plan_synthesis(q, targets, "hi-IN", max_situations=12, seed=2):
        if p["archetype"] not in seen and p["archetype"] not in used and len(plan) < 3:
            seen.add(p["archetype"]); plan.append(p)
    for p in plan_synthesis(q, targets, "hi-IN", max_situations=12, seed=3):
        if len(plan) < 3 and p["archetype"] not in seen:
            seen.add(p["archetype"]); plan.append(p)
    log = []; cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=LED, cache=False), set(), log)
    chosen, allp = [], []
    for p in plan:
        res = await synthesize(p["archetype"], "hi-IN", 2, cl, seed=21, target_sub_axes=p["target_sub_axes"]); allp += res
        ok = [r for r in res if r.get("situation") and not r["problems"]]
        if ok:
            s = dict(ok[0]["situation"]); s["status"] = "approved"
            s["assumptions"] = list(s.get("assumptions") or []) + ["Q2: auto-approved after validator checks (2026-11-20); NOT domain-team reviewed"]
            (situations_dir() / f"{s['id']}.yaml").write_text(yaml.safe_dump(s, allow_unicode=True, sort_keys=False))
            chosen.append({"id": s["id"], "archetype": p["archetype"], "target_sub_axes": p["target_sub_axes"], "population": s.get("population")})
    (OUT / "synthesized_all.json").write_text(json.dumps({"plan": plan, "privacy_log": log, "proposals": allp}, ensure_ascii=False, indent=1))
    mark("synth", {"plan": plan, "proposed": len(allp), "valid": sum(1 for r in allp if not r["problems"]), "chosen": chosen})


def stage_screen():
    fresh = [c["id"] for c in json.loads((OUT / "STAGE_synth.json").read_text())["chosen"]]
    base = yaml.safe_load((REPO / "experiments/screening_q1.yaml").read_text())
    rcs = {}
    for arm, sits in (("control", MATCHED), ("treatment", MATCHED + fresh)):
        d = EXP / f"screening-q2-{arm}"
        cfg = {**base, "name": f"screening-q2-{arm}", "approved": True, "situations": sits, "methods": ["C"], "arm": arm, "arm_env": ARMS[arm],
               "design": "docs/experiments/Q2_HINDI_MECHANISM_DESIGN.md",
               "persistence": {"local_dir": str(d), "sync_command": f"mkdir -p {EXP}_backup/{d.name} && cp -p {{path}} {EXP}_backup/{d.name}/",
                               "verify_command": f"cmp {{path}} {EXP}_backup/{d.name}/$(basename {{path}})"}}
        cfg.pop("predeclared_cells", None)
        p = REPO / f"experiments/screening_q2_{arm}.yaml"; p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
        env = {**os.environ, **ARMS[arm]}
        for sid in sits:
            if glob.glob(str(d / f"{sid}__C__a*.json")):
                continue                                   # resume: never re-run an attempted cell
            rcs[f"{arm}:{sid}"] = subprocess.run([PY, str(REPO / "scripts/run_screening.py"), str(p), "--only", f"{sid},C"], env=env, cwd=REPO).returncode
    mark("screen", {"returncodes": rcs, "fresh": fresh})


def stage_downstream():
    out = {}
    for arm in ARMS:
        d = EXP / f"screening-q2-{arm}"
        recs = [f for f in sorted(glob.glob(str(d / "S*__C__a*.json"))) if (json.loads(Path(f).read_text()).get("trace") or {}).get("events")]
        ddir = OUT / f"downstream-{arm}"
        have = {json.loads(Path(x).read_text())["record"] for x in glob.glob(str(ddir / "*__downstream.json"))}
        todo = [r for r in recs if r not in have]
        if todo:
            subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(ddir)] + todo, env={**os.environ, **ARMS[arm]}, cwd=REPO)
        out[arm] = {"records": len(recs)}
    mark("downstream", out)


def stage_metrics():
    E = str(EXP)
    subprocess.run([PY, str(REPO / "scripts/trace_quality_metrics.py"), str(OUT / "TRACE_METRICS.json"),
                    f"Q1-C={E}/screening-q1/*__C__a*.json", f"Q2-control={E}/screening-q2-control/*__C__a*.json",
                    "Q2-treatment-matched=" + ",".join(f"{E}/screening-q2-treatment/{m}__C__a*.json" for m in MATCHED),
                    f"Q2-treatment-all={E}/screening-q2-treatment/*__C__a*.json"], cwd=REPO)
    from zen.simulation.audit import trace_gate
    gates = {}
    for arm in ARMS:
        for f in sorted(glob.glob(str(EXP / f"screening-q2-{arm}/S*__C__a*.json"))):
            rec = json.loads(Path(f).read_text()); gates[f"{arm}/{Path(f).stem}"] = {**trace_gate(rec), "ended_by": rec.get("ended_by"),
                                                                                     "closure": [n for n in rec.get("notes", []) if n.startswith("closure")]}
    ref = json.loads((REPO / "registries/linguistic/realism_reference_heldout_v1.json").read_text())
    mark("metrics", {"gates": gates, "reference": ref, "metrics": json.loads((OUT / "TRACE_METRICS.json").read_text())})


async def stage_dual_arm(arm):
    from zen.evaluation.evaluator import evaluate
    from zen.evaluation.harden import harden_entry
    from zen.evaluation.prompt_modes import annotate, in_mode, prompts_for
    from zen.execution.runner import run_checkpoint
    from zen.providers.base import make_client
    from zen.schemas.checkpoint import Checkpoint
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build, load, situations_dir
    ds = OUT / f"downstream-{arm}"
    cps = [Checkpoint.model_validate_json(l) for l in (ds / "qualified_checkpoints.jsonl").read_text().splitlines() if l.strip()] \
        if (ds / "qualified_checkpoints.jsonl").exists() else []
    gen = make_client("litellm-sonnet", ledger_path=LED, cache=False); gem = make_client("litellm-gemini-3.7-flash", ledger_path=LED, cache=False)
    judge = make_client("litellm-sonnet", ledger_path=LED, cache=False)
    cands = {c: make_client(c, ledger_path=LED, cache=False) for c in CANDS}
    have = {json.loads(l)["checkpoint_id"] for l in (OUT / f"dual_results_{arm}.jsonl").read_text().splitlines()} if (OUT / f"dual_results_{arm}.jsonl").exists() else set()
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
                        er = await run_checkpoint(ck, cl, benchmark_version="q2-"+arm, candidate_label=cname)
                        ev = await evaluate(ck, er, judge)
                        row["runs"].append({"candidate": cname, "mode": mode, "system_prompt_sha256": er.system_prompt_sha256, "error": er.error,
                                            "served": (er.steps[-1].get("model") if er.steps else None), "cost_usd": er.usage.cost_usd,
                                            "verdicts": [{"sub_axis": r.sub_axis_id, "verdict": r.verdict} for r in ev.results]})
            with open(OUT / f"dual_results_{arm}.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")

    await asyncio.gather(*(one(c) for c in cps))




async def stage_dual():
    for arm in ARMS:
        await stage_dual_arm(arm)
    mark("dual", {"arms": list(ARMS)})


def stage_cost():
    by = collections.defaultdict(lambda: [0, 0.0])
    files = [LED] + glob.glob(str(EXP / "screening-q2-*/**/api_ledger*.jsonl"), recursive=True) + glob.glob(str(OUT / "downstream-*/api_ledger.jsonl"))
    for f in files:
        if not Path(f).exists() or "mock" in str(f):
            continue
        part = "control" if "control" in str(f) else "treatment" if "treatment" in str(f) else "shared"
        for l in Path(f).read_text().splitlines():
            if l.strip():
                r = json.loads(l); k = f"{part}:{r.get('stage') or '?'}"; by[k][0] += 1; by[k][1] += r.get("cost_usd") or 0
    tot = collections.defaultdict(float)
    for k, v in by.items():
        tot[k.split(":")[0]] += v[1]
    mark("cost", {"total_usd": round(sum(tot.values()), 4), "by_part": {k: round(v, 4) for k, v in tot.items()},
                  "by_stage": {k: {"requests": v[0], "usd": round(v[1], 4)} for k, v in sorted(by.items())}})


ORDER = [("synth", stage_synth), ("screen", stage_screen), ("downstream", stage_downstream), ("dual", stage_dual),
         ("metrics", stage_metrics), ("cost", stage_cost)]
for name, fn in ORDER:
    if STAGE not in ("all", name) or (done(name) and name not in ("cost", "metrics")):
        continue
    print("== stage", name, flush=True)
    r = fn()
    if asyncio.iscoroutine(r):
        asyncio.run(r)
