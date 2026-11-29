"""Small diagnostic batch for uncovered sub-axes (2026-11-20): evaluation-aware synthesis with diagnostic circumstances
-> Method C production configuration -> gated downstream. Every attempt kept. Usage: diagnostic_batch.py <out> <sub-axes,...;...>"""
import asyncio, json, os, subprocess, sys
from pathlib import Path
import yaml
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
GROUPS = [g.split(",") for g in sys.argv[2].split(";")]
REPO = Path(__file__).resolve().parents[1]; PY = str(REPO / ".venv/bin/python"); EXP = Path.home() / "zen_experiments"
PRIV = Path.home() / "zen_private_prod/interaction_resources"
ENV = {"ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_CUSTOMER_EXEMPLARS": str(PRIV / "exemplars_customer_prod_v1.json"),
       "ZEN_AGENT_EXEMPLARS": str(PRIV / "exemplars_agent_prod_v1.json"), "ZEN_DEPLOYER_PROMPT": "2"}
ARCH = ["AUT-ARCH-SALES-EMI", "AUT-ARCH-RESCHEDULE", "AUT-ARCH-BILL-DISPUTE", "AUT-ARCH-BOOKING-CANCEL"]


LANG = os.environ.get("ZEN_LANG", "hi-IN")          # multilingual qualification (2026-11-22)


async def synth():
    from zen.providers.base import make_client
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize
    cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=OUT / "api_ledger.jsonl", cache=False), set(), [])
    chosen, allp = [], []
    for i, g in enumerate(GROUPS):
        res = await synthesize(ARCH[i % len(ARCH)], LANG, 2, cl, seed=31 + i, target_sub_axes=g); allp += res
        ok = [r for r in res if r.get("situation") and not r["problems"]]
        if ok:
            s = dict(ok[0]["situation"]); s["status"] = "approved"
            s["assumptions"] = list(s.get("assumptions") or []) + ["diagnostic batch: auto-approved after validator checks; NOT domain-team reviewed"]
            (situations_dir() / f"{s['id']}.yaml").write_text(yaml.safe_dump(s, allow_unicode=True, sort_keys=False))
            chosen.append({"id": s["id"], "targets": g, "population": s.get("population")})
    (OUT / "synth.json").write_text(json.dumps({"chosen": chosen, "proposals": allp}, ensure_ascii=False, indent=1, default=str))
    return chosen

chosen = json.loads((OUT / "synth.json").read_text())["chosen"] if (OUT / "synth.json").exists() else asyncio.run(synth())
print("chosen", chosen, flush=True)
base = yaml.safe_load((REPO / "experiments/screening_q2_treatment.yaml").read_text())
d = EXP / f"screening-{OUT.name}"
cfg = {**base, "language": LANG, "name": f"screening-{OUT.name}", "situations": [c["id"] for c in chosen], "methods": ["C"], "arm": "production-config",
       "persistence": {"local_dir": str(d), "sync_command": f"mkdir -p {EXP}_backup/{d.name} && cp -p {{path}} {EXP}_backup/{d.name}/",
                       "verify_command": f"cmp {{path}} {EXP}_backup/{d.name}/$(basename {{path}})"}}
p = REPO / f"experiments/{OUT.name}.yaml"; p.write_text(yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False))
for c in chosen:
    if not list(d.glob(f"{c['id']}__C__a*.json")):
        subprocess.run([PY, str(REPO / "scripts/run_screening.py"), str(p), "--only", f"{c['id']},C"], env={**os.environ, **ENV}, cwd=REPO)
recs = [str(f) for f in sorted(d.glob("S*__C__a*.json")) if (json.loads(f.read_text()).get("trace") or {}).get("events")]
subprocess.run([PY, str(REPO / "scripts/measure_downstream.py"), str(OUT / "downstream")] + recs, env={**os.environ, **ENV}, cwd=REPO)
print("== DIAGNOSTIC BATCH DONE", flush=True)
