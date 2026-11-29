"""Final Hindi qualification batch (fresh-batch/2, 2026-11-22). Bounded: one situation per slot (at most 2 proposals per
slot, every proposal kept), one call per situation, no regeneration until calls look good.
Per slot: a catalogue PACKAGE (hand-written archetype or grounded composition / single workflow; independent families),
two target sub-axes from the current deficit that have a FEASIBLE causal design in that package
(zen.simulation.opportunity_design), a per-run seed, the near-duplicate gate, then Method C with realization/4 and
self-check/1, then gated downstream qualification. Afterwards, per call: authoritative eligibility (eligibility/1),
opportunity realisation (intended vs realised, deterministic), and catalogue provenance.
Usage: final_batch.py <out_dir>"""
import asyncio, glob, hashlib, json, os, subprocess, sys
from collections import Counter
from pathlib import Path
import yaml

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
REPO = Path(__file__).resolve().parents[1]; PY = str(REPO / ".venv/bin/python"); EXP = Path.home() / "zen_experiments"
PRIV = Path.home() / "zen_private_prod/interaction_resources"
ENV = {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(PRIV / "exemplars_customer_prod_v1.json"),
       "ZEN_AGENT_EXEMPLARS": str(PRIV / "exemplars_agent_prod_v1.json"), "ZEN_DEPLOYER_PROMPT": "2",
       "ZEN_ACT_MODEL": str(REPO / "registries/behaviour/dialogue_act_model_v1.json"), "ZEN_AGENT_PLAN": "1",
       "ZEN_REALIZE": "4", "ZEN_SELF_CHECK": "1",
       # transcript-format/2 (2026-11-23): digits kept, as production recognisers write them; "1" replays older batches
       "ZEN_TRANSCRIPT_FORMAT": os.environ.get("ZEN_TRANSCRIPT_FORMAT", "2"),
       # realism-control/1 is OFF unless the launch explicitly sets ZEN_REALISM_CONTROL=1 (owner approval required)
       "ZEN_REALISM_CONTROL": os.environ.get("ZEN_REALISM_CONTROL", "0")}
# Independent situation families: one package each; multi-compositional and single-workflow; inbound and outbound.
SLOTS = ["AUT-ARCH-RSA-EXPIRED", "AUT-GRD-C17", "AUT-GRD-C16", "AUT-GRD-C22", "AUT-GRD-AUT-04-S8", "AUT-ARCH-SALES-EMI",
         "AUT-ARCH-RESCHEDULE", "AUT-ARCH-BILL-DISPUTE", "AUT-ARCH-COMPLAINT-REOPEN", "AUT-GRD-AUT-04-S11"]
if os.environ.get("ZEN_SLOTS"):          # smoke test only: restrict to the listed slot indices
    SLOTS = [SLOTS[int(i)] for i in os.environ["ZEN_SLOTS"].split(",")]
RUN_SEED = int(hashlib.sha256(OUT.name.encode()).hexdigest()[:8], 16)
MAXJ = 0.45
SUPPORTED = ("A02.S01 A02.S02 A02.S03 A04.S01 A04.S02 A04.S03 A06.S01 A06.S02 A07.S03 A07.S04 A07.S05 A07.S06 A08.S02 "
             "A09.S01 A01.S02 A01.S01 A08.S01 A07.S02 A03.S01 A03.S02 A03.S04 A03.S05 A05.S01 A05.S02 A05.S03 A05.S04 "
             "A05.S05 A05.S06 A05.S07").split()


def git_sha():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()


def qualified_counts():
    c = Counter()
    for f in glob.glob(str(EXP / "**/qualified_checkpoints.jsonl"), recursive=True):
        if "multiturn" in f or "fresh-hi-r3-20261122/downstream/" in f:      # superseded by downstream-A1
            continue
        for l in open(f):
            if l.strip():
                c[json.loads(l)["hidden"]["qualification"]["sub_axis_id"]] += 1
    return c


def bag(s):
    c = s["customer"]
    txt = " ".join([o["text"] for o in c.get("objectives", [])] + [b["text"] for b in c.get("beliefs", [])] + list(c.get("constraints", [])))
    return {w for w in txt.lower().split() if len(w) > 3}


def jac(a, b):
    u = a | b
    return len(a & b) / len(u) if u else 0.0


def plan(q):
    """Two feasible deficit targets per slot; zero-coverage first, spread across slots (no target twice until needed)."""
    from zen.registries.domain import load_scenarios
    from zen.simulation.opportunity_design import designs_for
    arch = load_scenarios("automotive")
    deficit = sorted([s for s in SUPPORTED if q[s] <= 2], key=lambda s: (q[s], s))
    if os.environ.get("ZEN_PLAN"):              # fixed verification plan: [{"package": ..., "targets": [...], "purpose": ...}]
        plan_ = json.loads(os.environ["ZEN_PLAN"])
        return deficit, [{"slot": i, "package": p["package"], "targets": p["targets"], "purpose": p.get("purpose", ""),
                          "feasible": [d["sub_axis"] for d in designs_for(p["targets"], arch[p["package"]], arch[p["package"]].direction)[0]]}
                         for i, p in enumerate(plan_)]
    used, out = Counter(), []
    for i, a in enumerate(SLOTS):
        sd = arch[a]
        feas = [d["sub_axis"] for d in designs_for(deficit, sd, sd.direction)[0]]
        feas.sort(key=lambda s: (used[s], q[s], hashlib.sha256(f"{s}|{RUN_SEED}|{i}".encode()).hexdigest()))
        tg = feas[:2]
        used.update(tg)
        out.append({"slot": i, "package": a, "targets": tg, "feasible": feas})
    return deficit, out


async def synth(q):
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=OUT / "api_ledger.jsonl", cache=False), set(), [])
    deficit, slots = plan(q)
    existing = []
    for f in situations_dir().glob("*.yaml"):
        try:
            existing.append(bag(yaml.safe_load(f.read_text())))
        except Exception:  # noqa: BLE001
            pass
    chosen, allp, rejected = [], [], []
    for s in slots:
        seed = RUN_SEED + 101 * s["slot"]
        res = await synthesize(s["package"], "hi-IN", 2, cl, seed=seed, target_sub_axes=s["targets"]); allp += res
        pick = None
        for r in res:
            if not r.get("situation") or r["problems"]:
                rejected.append({"slot": s["slot"], "package": s["package"], "id": (r.get("situation") or {}).get("id"), "problems": r["problems"]})
                continue
            b = bag(r["situation"]); mj = max([jac(b, e) for e in existing] or [0])
            if mj > MAXJ:
                rejected.append({"slot": s["slot"], "package": s["package"], "id": r["situation"]["id"], "problems": [f"near-duplicate (Jaccard {mj:.2f})"]}); continue
            pick = r; existing.append(b); break
        if pick:
            st = dict(pick["situation"]); st["status"] = "approved"
            st["assumptions"] = list(st.get("assumptions") or []) + ["fresh-batch/2: auto-approved after validator, design and near-duplicate checks; NOT domain-team reviewed"]
            (situations_dir() / f"{st['id']}.yaml").write_text(yaml.safe_dump(st, allow_unicode=True, sort_keys=False))
            chosen.append({**s, "id": st["id"], "seed": seed})
        print("slot", s["slot"], s["package"], s["targets"], "->", chosen[-1]["id"] if pick else "FAILED (proposals kept)", flush=True)
    (OUT / "synth.json").write_text(json.dumps({"run_seed": RUN_SEED, "engine_commit": git_sha(), "deficit_at_start": deficit,
                                                "qualified_at_start": dict(q), "slots": slots, "chosen": chosen, "rejected": rejected,
                                                "proposals": allp}, ensure_ascii=False, indent=1, default=str))
    return chosen


if (OUT / "synth.json").exists():
    chosen = json.loads((OUT / "synth.json").read_text())["chosen"]
else:
    chosen = asyncio.run(synth(qualified_counts()))
print("chosen", [(c["id"], c["package"]) for c in chosen], flush=True)
base = yaml.safe_load((REPO / "experiments/screening_q6_structural.yaml").read_text())
d = EXP / f"screening-{OUT.name}"
cfg = {**base, "name": f"screening-{OUT.name}", "situations": [c["id"] for c in chosen], "methods": ["C"],
       "profiles": {**base["profiles"], "agent_view_verifier": "litellm-gemini-3.7-flash"},
       "persistence": {"local_dir": str(d), "sync_command": f"mkdir -p {EXP}_backup/{d.name} && cp -p {{path}} {EXP}_backup/{d.name}/",
                       "verify_command": f"cmp {{path}} {EXP}_backup/{d.name}/$(basename {{path}})"}}
p = REPO / f"experiments/{OUT.name}.yaml"; p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
for c in chosen:
    if not list(d.glob(f"{c['id']}__C__a*.json")):
        subprocess.run([PY, str(REPO / "scripts/run_screening.py"), str(p), "--only", f"{c['id']},C"], env={**os.environ, **ENV}, cwd=REPO)
print("== GENERATION DONE", flush=True)
recs = [str(f) for f in sorted(d.glob("S*__C__a*.json")) if (json.loads(f.read_text()).get("trace") or {}).get("events")]
if not (OUT / "downstream" / "DOWNSTREAM_SUMMARY.json").exists():
    subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(OUT / "downstream")] + recs, env={**os.environ, **ENV}, cwd=REPO)
print("== DOWNSTREAM DONE", flush=True)

# authoritative eligibility + realisation + provenance (no model calls)
from zen.schemas.trace import Trace
from zen.simulation.audit import eligibility_record
from zen.simulation.opportunity_design import realised
from zen.simulation.situation import load, situations_dir
elig, real = {}, {}
for f in sorted(d.glob("S*__C__a*.json")):
    r = json.loads(f.read_text()); sid = r["situation_id"]
    ds = OUT / "downstream" / f"{d.name}__{f.stem}__downstream.json"
    av = json.loads(ds.read_text()).get("agent_view") if ds.exists() else None
    elig[f.name] = eligibility_record(r, av, code_commit=git_sha())
    sit = load(situations_dir() / f"{sid}.yaml")
    if (r.get("trace") or {}).get("events"):
        real[f.name] = {"situation": sid, "intended": [x["sub_axis"] for x in sit.opportunity_designs],
                        "designs": realised(Trace.model_validate(r["trace"]), sit, r.get("runtime_decisions") or [],
                                            r.get("customer_state"), r.get("requests")),
                        "catalog_provenance": sit.catalog_provenance, "composition_branch": sit.composition_branch}
# execution-reliability ledgers (2026-11-22): preflight, executed transitions, intention chain
from zen.evaluation.composition_ledger import ledger as _ledger
from zen.simulation.grounding_preflight import preflight as _preflight
from zen.simulation.opportunity_design import intention_ledger as _il
LED = {}
for f in sorted(d.glob("S*__C__a*.json")):
    r = json.loads(f.read_text()); sit = load(situations_dir() / f"{r['situation_id']}.yaml")
    ds = OUT / "downstream" / f"{d.name}__{f.stem}__downstream.json"
    dsd = json.loads(ds.read_text()) if ds.exists() else None
    LED[f.name] = {"preflight": _preflight(sit), "status": r.get("status"),
                   "composition": _ledger(r, sit) if (r.get("trace") or {}).get("events") else None,
                   "intentions": _il(r, sit, dsd) if (r.get("trace") or {}).get("events") else None}
(OUT / "LEDGERS.json").write_text(json.dumps(LED, indent=1, ensure_ascii=False, default=str))
(OUT / "ELIGIBILITY.json").write_text(json.dumps(elig, indent=1, ensure_ascii=False, default=str))
(OUT / "REALISATION.json").write_text(json.dumps(real, indent=1, ensure_ascii=False, default=str))
print("== FINAL BATCH DONE", flush=True)
