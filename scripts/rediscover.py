"""Re-run discovery on the EXISTING accepted calls of a run (no generation), into an isolated copy, then apply the
current measurement gate via the engine's revalidate path. Original run untouched.
Usage: ZEN_DISCOVERY_VERSION=discovery/2 python scripts/rediscover.py <src_run> <new_run> <spec.yaml>"""
import asyncio, json, os, shutil, sys
from pathlib import Path

src, dst, spec_path = sys.argv[1:4]
D = Path("data")
for sub in ("datasets", "sandbox_sessions"):
    if not (D / sub / dst).exists():
        shutil.copytree(D / sub / src, D / sub / dst)
R0, R = D / "runs" / src, D / "runs" / dst
R.mkdir(parents=True, exist_ok=True)
for f in ("ledger.json", "feasibility.json", "spec.json", "run.log") + tuple(p.name for p in R0.glob("logic_r*.json")):
    shutil.copy(R0 / f, R / f)
lines = sum(1 for _ in open(D / "datasets" / dst / "ledger.jsonl"))
(R / "README.md").write_text(f"# {dst}\nRe-discovery of {src}'s accepted calls with {os.environ.get('ZEN_DISCOVERY_VERSION', 'discovery/1')}, "
                             f"then the current gate (engine revalidate). No generation. Ledger lines before: {lines}.\n")


async def main():
    from zen import orchestrator as O
    from zen.engine.spec import load_spec
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    spec = load_spec(spec_path); ds = Dataset(dst)
    led = json.load(open(R / "ledger.json")); acc = [a["trace_id"] for a in led["accepted"]]
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    traces = {t.trace_id: t for t in read_jsonl(ds.raw, Trace) if t.trace_id in acc}
    worlds = {t.provenance.config_id: build_world(cfgs[t.provenance.config_id]) for t in traces.values()}
    client = make_client(spec.reviewer["profile"], ledger_path=ds.ledger, concurrency=spec.concurrency)

    class _Run:  # minimal logger compatible with orchestrator._discover
        exp = dst
        def log(self, step, **kw):
            with open(R / "run.log", "a") as f:
                f.write(json.dumps({"step": f"rediscover_{step}", **kw}, ensure_ascii=False) + "\n")
    disc = await O._discover(list(traces.values()), worlds, client, _Run(), dst)
    # keep the original round grouping so later reports line up with allocation rounds
    for f in sorted(R0.glob("discovery_r*.json")):
        ids = [x["trace_id"] for x in json.load(open(f))]
        (R / f.name).write_text(json.dumps([disc[i] for i in ids if i in disc], ensure_ascii=False, indent=1))

asyncio.run(main())
from zen.engine.runner import revalidate
from zen.engine.spec import load_spec
print(json.dumps(revalidate(load_spec(spec_path), dst), default=str)[:600])
