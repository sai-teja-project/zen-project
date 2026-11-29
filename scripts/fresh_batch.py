"""Fresh qualification batch (fresh-batch/1, 2026-11-22): N genuinely new Hindi automotive situations -> Method C
production configuration (realization/3, transcript-format/1, outbound opening skill) -> gated downstream qualification.
Diversity guarantees (replacing the fixed synthesis seed that made Q5/Q6 'fresh' situations repeat Q4's):
  - run seed = sha of the run name (recorded); each slot gets its own seed -> new situation ids every run;
  - independent families: slots rotate over ALL scenario archetypes (no archetype used twice before all are used once);
  - coverage targeting: each slot targets 2 sub-axes from the current deficit list (zero, then 1-2 qualified items),
    computed from all qualified checkpoints so far; targets are hidden author intent, never candidate-visible;
  - near-duplicate gate: a proposal is rejected if its objectives/beliefs/constraints token-Jaccard with ANY existing
    situation or earlier slot is > 0.45 (kept as a rejected proposal; next proposal tried).
Every proposal and attempt is kept. Usage: fresh_batch.py <out_dir> <n>"""
import asyncio, glob, hashlib, json, os, subprocess, sys
from collections import Counter
from pathlib import Path
import yaml

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); N = int(sys.argv[2])
REPO = Path(__file__).resolve().parents[1]; PY = str(REPO / ".venv/bin/python"); EXP = Path.home() / "zen_experiments"
PRIV = Path.home() / "zen_private_prod/interaction_resources"
ENV = {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(PRIV / "exemplars_customer_prod_v1.json"),
       "ZEN_AGENT_EXEMPLARS": str(PRIV / "exemplars_agent_prod_v1.json"), "ZEN_DEPLOYER_PROMPT": "2",
       "ZEN_ACT_MODEL": str(REPO / "registries/behaviour/dialogue_act_model_v1.json"), "ZEN_AGENT_PLAN": "1",
       "ZEN_REALIZE": "3", "ZEN_TRANSCRIPT_FORMAT": "1"}
ARCH = ["AUT-ARCH-ESTIMATE", "AUT-ARCH-SALES-EMI", "AUT-ARCH-COMPLAINT-REOPEN", "AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-RESCHEDULE",
        "AUT-ARCH-RSA-EXPIRED", "AUT-ARCH-BILL-DISPUTE", "AUT-ARCH-DELIVERY-BLOCKED"]
SUPPORTED = ("A02.S01 A02.S02 A02.S03 A02.S04 A04.S01 A04.S02 A04.S03 A06.S01 A06.S02 A07.S03 A07.S04 A07.S05 A07.S06 A08.S02 "
             "A09.S01 A01.S02 A01.S01 A07.S01 A08.S01 A07.S02 A03.S01 A03.S02 A03.S04 A03.S05 A05.S01 A05.S02 A05.S03 A05.S04 "
             "A05.S05 A05.S06 A05.S07").split()
RUN_SEED = int(hashlib.sha256(OUT.name.encode()).hexdigest()[:8], 16)
MAXJ = 0.45


def qualified_counts():
    c = Counter()
    for f in glob.glob(str(EXP / "**/qualified_checkpoints.jsonl"), recursive=True):
        if "multiturn" in f:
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


async def synth():
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=OUT / "api_ledger.jsonl", cache=False), set(), [])
    q = qualified_counts()
    deficit = [s for s in SUPPORTED if q[s] == 0] + sorted([s for s in SUPPORTED if 0 < q[s] <= 2], key=lambda s: q[s])
    existing = []
    for f in situations_dir().glob("*.yaml"):
        try:
            existing.append(bag(yaml.safe_load(f.read_text())))
        except Exception:  # noqa: BLE001
            pass
    chosen, allp, rejected = [], [], []
    for i in range(N):
        arch = os.environ.get("ZEN_FRESH_ARCH") or ARCH[i % len(ARCH)]          # replacement slot (recorded in synth.json)
        tg = os.environ["ZEN_FRESH_TARGETS"].split(",") if os.environ.get("ZEN_FRESH_TARGETS") else [deficit[(2 * i) % len(deficit)], deficit[(2 * i + 1) % len(deficit)]]
        seed = RUN_SEED + 101 * i
        res = await synthesize(arch, "hi-IN", 2, cl, seed=seed, target_sub_axes=tg); allp += res
        pick = None
        for r in res:
            if not r.get("situation") or r["problems"]:
                continue
            b = bag(r["situation"]); mj = max([jac(b, e) for e in existing] or [0])
            if mj > MAXJ:
                rejected.append({"id": r["situation"]["id"], "reason": f"near-duplicate (max Jaccard {mj:.2f})"}); continue
            pick = r; existing.append(b); break
        if pick:
            s = dict(pick["situation"]); s["status"] = "approved"
            s["assumptions"] = list(s.get("assumptions") or []) + ["fresh-batch/1: auto-approved after validator + near-duplicate checks; NOT domain-team reviewed"]
            (situations_dir() / f"{s['id']}.yaml").write_text(yaml.safe_dump(s, allow_unicode=True, sort_keys=False))
            chosen.append({"id": s["id"], "archetype": arch, "targets": tg, "seed": seed, "population": s.get("population")})
        print("slot", i, arch, tg, "->", chosen[-1]["id"] if pick else "NONE", flush=True)
    (OUT / "synth.json").write_text(json.dumps({"run_seed": RUN_SEED, "deficit_at_start": deficit, "qualified_at_start": dict(q),
                                                "chosen": chosen, "rejected": rejected, "proposals": allp}, ensure_ascii=False, indent=1, default=str))
    return chosen


chosen = json.loads((OUT / "synth.json").read_text())["chosen"] if (OUT / "synth.json").exists() else asyncio.run(synth())
print("chosen", [(c["id"], c["archetype"]) for c in chosen], flush=True)
base = yaml.safe_load((REPO / "experiments/screening_q6_structural.yaml").read_text())
d = EXP / f"screening-{OUT.name}"
cfg = {**base, "name": f"screening-{OUT.name}", "situations": [c["id"] for c in chosen], "methods": ["C"],
       "persistence": {"local_dir": str(d), "sync_command": f"mkdir -p {EXP}_backup/{d.name} && cp -p {{path}} {EXP}_backup/{d.name}/",
                       "verify_command": f"cmp {{path}} {EXP}_backup/{d.name}/$(basename {{path}})"}}
p = REPO / f"experiments/{OUT.name}.yaml"; p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
for c in chosen:
    if not list(d.glob(f"{c['id']}__C__a*.json")):
        subprocess.run([PY, str(REPO / "scripts/run_screening.py"), str(p), "--only", f"{c['id']},C"], env={**os.environ, **ENV}, cwd=REPO)
print("== GENERATION DONE", flush=True)
recs = [str(f) for f in sorted(d.glob("S*__C__a*.json")) if (json.loads(f.read_text()).get("trace") or {}).get("events")]
subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(OUT / "downstream")] + recs, env={**os.environ, **ENV}, cwd=REPO)
print("== FRESH BATCH DONE", flush=True)
