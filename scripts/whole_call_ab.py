"""Method W arm of the W vs C+ A/B. Usage: whole_call_ab.py <situations.json of the C+ batch> <out_dir> generate"""
import asyncio, json, os, sys, traceback, types
from dataclasses import asdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.simulation import profiles as P
BASE = {"ZEN_CUSTOMER_MODE": "single", "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_JUDGE_MODE": "per_item", "ZEN_REASONING_BUDGET": "1", "ZEN_CACHE_LAYOUT": "1", "ZEN_TTS_PROFILE": "1", "ZEN_CONFORMANCE": "1",
        "ZEN_MUTATION_MODE": "split", "ZEN_DEPLOYER_PROMPT": "2"}
os.environ.update({**BASE, **P.V1})
from zen import orchestrator as O
from zen.providers import governor
from zen.providers.base import make_client
from zen.schemas.trace import Trace
from zen.simulation import whole_call as W
from zen.simulation.engine import RealisationFailed
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.situation import build, customer_view, load, situations_dir
if not governor.enabled(): sys.exit("refusing to run without the governor")
src, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]); sem = asyncio.Semaphore(3)
os.environ["ZEN_SIM_RUN_ID"] = out.name


async def one(c):
    d = out / "calls" / f"{c['id']}__W"; f = d / f"{c['id']}__W__a1.json"
    if f.exists(): return
    async with sem:
        d.mkdir(parents=True, exist_ok=True); sit = load(situations_dir() / f"{c['id']}.yaml"); mk = lambda p: make_client(p, ledger_path=d / "api_ledger.jsonl", cache=False); err = None
        try:
            rec = await W.run(sit, mk("litellm-sonnet"))
        except RealisationFailed as e:
            rec = e.rec; rec.status = "failed"; err = "".join(traceback.format_exception(e.__cause__))[-2000:]
        if rec.trace and rec.status == "realised":
            try:
                t = Trace.model_validate(rec.trace); cv = types.SimpleNamespace(customer=customer_view(sit), environment=sit.channel, business={"legitimate_outcomes": sit.legitimate_outcomes}, target_variants=[])
                rv = PrivacyGuardClient(mk("litellm-gemini-3.7-flash"), allowed_from(build(sit).initial_state) | set(sit.synthetic_identifiers), rec.privacy_log, rec.payloads)
                rec.validation["semantic_review"] = (await O._logic([t], {t.provenance.config_id: cv}, rv, types.SimpleNamespace(exp=out.name, batch=0, log=lambda *a, **k: None))).get(t.trace_id, {"note": "no verdict"})
            except Exception as e:  # noqa: BLE001
                rec.validation["semantic_review"] = {"error": f"{type(e).__name__}: {e}"[:200]}
        f.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
        if err: (d / "ERROR.txt").write_text(err)
        print("W", c["id"], c["package"], rec.status, rec.ended_by, (rec.validation or {}).get("errors"), [x["whole_call"] for x in rec.director_log if "whole_call" in x], (err or "").strip().splitlines()[-1:][0][:140] if err else "", flush=True)


async def main(): await asyncio.gather(*(one(c) for c in src["chosen"] if c.get("id")))
asyncio.run(main())
if "qualify" in sys.argv:
    import subprocess
    ps = []
    for f in sorted(out.glob("calls/*/*__W__a1.json")):
        if json.loads(f.read_text()).get("status") != "realised": continue
        ps.append(subprocess.Popen([sys.executable, "scripts/measure_downstream.py", str(f.parent / "downstream"), str(f)], stdout=open(f.parent / "downstream.log", "w"), stderr=subprocess.STDOUT))
        while sum(p.poll() is None for p in ps) >= 4: ps[[p.poll() is None for p in ps].index(True)].wait()
    for p in ps: p.wait()
print("SPENT", round(governor.spent(), 3))
