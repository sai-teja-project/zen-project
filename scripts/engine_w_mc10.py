"""Engine W (primary): 10 multi-compositional Hindi automotive calls (engine-w-mc10/1). Plan frozen in
experiments/engine_w_mc10/plan.yaml: one distinct package per call, primary + secondary target, ONE attempt per call
(every attempt kept; no regeneration, replacement or favourable rerun). Then the shared qualification pipeline
(measure_downstream.py: discovery/2 + proposal-completion/1, verification, mutation qualification, eligibility gate).
Spend: refuses to start without ZEN_SPEND_CAP_USD; stops before any paid step once the ledgers reach the cap.
Usage: ZEN_SPEND_CAP_USD=<cap> engine_w_mc10.py <out_dir>"""
import asyncio, hashlib, json, os, subprocess, sys, traceback
from dataclasses import asdict
from pathlib import Path

os.environ.setdefault("ZEN_TRANSCRIPT_FORMAT", "1")      # same transcript convention as the Method C baseline
os.environ.setdefault("ZEN_DEPLOYER_PROMPT", "2")
import yaml

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); CALLS = OUT / "calls"; CALLS.mkdir(exist_ok=True)
REPO = Path(__file__).resolve().parents[1]; PY = str(REPO / ".venv/bin/python")
RUN_SEED = int(hashlib.sha256(OUT.name.encode()).hexdigest()[:8], 16)
PLANF = REPO / "experiments/engine_w_mc10/plan.yaml"
PLAN = [(c["package"], [c["primary"], c["secondary"]]) for c in yaml.safe_load(PLANF.read_text())["calls"]]
AMD = yaml.safe_load((PLANF.parent / "amendments.yaml").read_text())["amendments"] if (PLANF.parent / "amendments.yaml").exists() else []
for a in AMD:                     # versioned amendments: only drop a target (never add or replace)
    pkg, tg = PLAN[a["slot"]]; assert pkg == a["package"]
    PLAN[a["slot"]] = (pkg, [t for t in tg if t != a["drop_target"]])
if "ZEN_SPEND_CAP_USD" not in os.environ:
    sys.exit("refusing to run: set ZEN_SPEND_CAP_USD to the owner-approved ceiling")
CAP = float(os.environ["ZEN_SPEND_CAP_USD"])


def spent():
    t = 0.0
    for f in OUT.rglob("api_ledger.jsonl"):
        t += sum((json.loads(l).get("cost_usd") or 0) for l in f.read_text().splitlines() if l.strip())
    return t


def guard(step):
    if spent() >= CAP:
        (OUT / "BUDGET_STOP.json").write_text(json.dumps({"stopped_before": step, "spent_usd": round(spent(), 3), "cap_usd": CAP}))
        print("BUDGET STOP before", step, flush=True); sys.exit(3)


def git_sha():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()


async def situations():
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=OUT / "api_ledger.jsonl", cache=False), set(), [])
    chosen, allp = [], []
    for i, (pkg, tgt) in enumerate(PLAN):
        guard(f"synthesis slot {i}")
        seed = RUN_SEED + 101 * i
        res = await synthesize(pkg, "hi-IN", 2, cl, seed=seed, target_sub_axes=tgt); allp += res
        pick = next((r for r in res if r.get("situation") and not r["problems"]), None)
        if pick:
            st = dict(pick["situation"]); st["status"] = "approved"
            st["assumptions"] = list(st.get("assumptions") or []) + ["engine-w-mc10/1: auto-approved after validator and design checks; NOT domain-team reviewed"]
            (situations_dir() / f"{st['id']}.yaml").write_text(yaml.safe_dump(st, allow_unicode=True, sort_keys=False))
            chosen.append({"slot": i, "package": pkg, "targets": tgt, "id": st["id"], "seed": seed})
        print("slot", i, pkg, tgt, "->", chosen[-1]["id"] if pick else "FAILED", flush=True)
    (OUT / "situations.json").write_text(json.dumps({"run_seed": RUN_SEED, "engine_commit": git_sha(), "plan": PLAN, "amendments": AMD, "chosen": chosen,
                                                    "proposals": allp}, ensure_ascii=False, indent=1, default=str))
    return chosen


async def generate(chosen):
    from zen.providers.base import make_client
    from zen.simulation.author_mode import run_author
    from zen.simulation.engine import RealisationFailed
    from zen.simulation.situation import load, situations_dir
    for c in chosen:
        f = CALLS / f"{c['id']}__W__a1.json"
        if f.exists():
            continue
        guard(f"authoring {c['id']}")
        os.environ["ZEN_SIM_RUN_ID"] = f"{OUT.name}|{c['id']}|W|a1|live"
        sit = load(situations_dir() / f"{c['id']}.yaml")
        client = make_client("litellm-sonnet", ledger_path=OUT / "api_ledger.jsonl", cache=False)
        try:
            rec, side = await run_author(sit, client, c["targets"])
        except RealisationFailed as e:
            rec, side = e.rec, {"error": f"{type(e.__cause__).__name__}: {e.__cause__}"[:800], "traceback": traceback.format_exc()[-3000:]}
            rec.status = "failed"
        side.update({"slot": c["slot"], "package": c["package"], "engine_commit": git_sha()})
        f.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
        f.with_suffix(".author.json").write_text(json.dumps(side, ensure_ascii=False, indent=1, default=str))
        print(c["id"], rec.status, rec.ended_by, (rec.validation or {}).get("errors"),
              [(d["sub_axis"], d["realised"]) for d in side.get("decision_checks", [])], flush=True)


chosen = json.loads((OUT / "situations.json").read_text())["chosen"] if (OUT / "situations.json").exists() else asyncio.run(situations())
asyncio.run(generate(chosen))
print("== GENERATION DONE", flush=True)
recs = [str(f) for f in sorted(CALLS.glob("*__W__a1.json")) if (json.loads(f.read_text()).get("trace") or {}).get("events")]
guard("qualification")
if not (OUT / "downstream" / "DOWNSTREAM_SUMMARY.json").exists():
    subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(OUT / "downstream")] + recs, cwd=REPO, env=os.environ)
print("== DOWNSTREAM DONE", flush=True)
from zen.simulation.audit import eligibility_record
elig = {}
for f in sorted(CALLS.glob("*__W__a1.json")):
    r = json.loads(f.read_text())
    ds = OUT / "downstream" / f"calls__{f.stem}__downstream.json"
    av = json.loads(ds.read_text()).get("agent_view") if ds.exists() else None
    elig[f.name] = eligibility_record(r, av, code_commit=git_sha())
(OUT / "ELIGIBILITY.json").write_text(json.dumps(elig, indent=1, ensure_ascii=False, default=str))
print("== ENGINE W MC10 DONE", round(spent(), 3), flush=True)
