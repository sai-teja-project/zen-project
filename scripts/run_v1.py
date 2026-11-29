"""One command, end to end: situations -> generate -> qualify -> end-state checks -> golden sample (20%) -> gate report. Freezing is a separate, explicit step.
Usage: ZEN_SPEND_CAP_USD=<cap> ZEN_BUDGET_LEDGER_DIRS=<dirs> run_v1.py <plan.yaml> <out_dir> [--dry-run]"""
import hashlib, json, os, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
plan, out = Path(sys.argv[1]), Path(sys.argv[2]); dry = "--dry-run" in sys.argv
import yaml
from zen.simulation import profiles as P
pl = yaml.safe_load(plan.read_text()); prof = P.profile_of(pl)
env = {**os.environ, **P.flags(pl), "ZEN_ARM": os.environ.get("ZEN_ARM", "")}
steps = [[sys.executable, str(REPO / "scripts/cplus_batch.py"), str(plan), str(out), s] for s in ("situations", "generate", "qualify")]
print(json.dumps({"plan": pl["name"], "profile": prof, "calls": len(pl["calls"]), "steps": ["situations", "generate", "qualify", "end_state", "golden_sample", "report"]}))
if dry:
    sys.exit(0)
for s in steps:
    r = subprocess.run(s, cwd=REPO, env=env)
    if r.returncode:
        sys.exit(f"step failed: {s[-1]}")
os.environ.update(env)
from zen.evaluation import end_state as ES
from zen.simulation.situation import load, situations_dir
rep, pick = {}, []
for f in sorted(out.glob("calls/*/*__C__a1.json")):
    rec = json.loads(f.read_text()); d = next(f.parent.glob("downstream/*__downstream.json"), None)
    rep[rec["situation_id"]] = {"end_state": ES.check_call(rec["trace"]["events"], ES.expected(load(situations_dir() / f"{rec['situation_id']}.yaml"))),
                                "eligible": json.loads(d.read_text())["source_gate"].get("eligible") if d else None}
    if rep[rec["situation_id"]]["eligible"] and int(hashlib.sha256(f"golden20|{rec['situation_id']}".encode()).hexdigest(), 16) % 5 == 0:
        pick.append(f"{rec['situation_id']}={f}")
(out / "END_STATE.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1))
if pick:
    subprocess.run([sys.executable, str(REPO / "scripts/golden_annotate.py"), str(out / "golden"), *pick], cwd=REPO, env=env)
print("eligible", sum(bool(v["eligible"]) for v in rep.values()), "end state pass", sum(v["end_state"]["pass"] for v in rep.values()), "of", len(rep), "golden sample", len(pick))
