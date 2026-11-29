"""Run discovery ONLY for accepted calls of <run> that have no discovery record in <run>/DISCOVERY2_r*.proposals.json
(e.g. truncated replies). Completed records are never re-requested. Appends to the same round files.
Usage: ZEN_DISCOVERY_VERSION=discovery/2 python scripts/discover_missing.py <run> <spec.yaml>"""
import asyncio, json, sys
from pathlib import Path
name, spec_path = sys.argv[1:3]; R = Path("data/runs") / name; SRC = Path("data/runs") / json.load(open(R / "spec.json"))["name"]

async def main():
    from zen import orchestrator as O
    from zen.engine.spec import load_spec
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    spec = load_spec(spec_path); ds = Dataset(name)
    files = sorted(R.glob("DISCOVERY2_r*.proposals.json")); have = {x["trace_id"] for f in files for x in json.load(open(f))}
    acc = [a["trace_id"] for a in json.load(open(R / "ledger.json"))["accepted"]]
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    todo = {t.trace_id: t for t in read_jsonl(ds.raw, Trace) if t.trace_id in acc and t.trace_id not in have}
    print("missing:", list(todo))
    worlds = {t.provenance.config_id: build_world(cfgs[t.provenance.config_id]) for t in todo.values()}
    client = make_client(spec.reviewer["profile"], ledger_path=ds.ledger, concurrency=spec.concurrency)
    class _Run:
        exp = name
        def log(self, step, **kw):
            with open(R / "run.log", "a") as f: f.write(json.dumps({"step": f"discover_missing_{step}", **kw}, ensure_ascii=False) + "\n")
    disc = await O._discover(list(todo.values()), worlds, client, _Run(), name)
    for f in files:
        r = f.name.split("_r")[1].split(".")[0]
        ids = [x["trace_id"] for x in json.load(open(SRC / f"discovery_r{r}.json"))]
        cur = json.load(open(f)); cur += [disc[i] for i in ids if i in disc and i not in have]
        f.write_text(json.dumps(cur, ensure_ascii=False, indent=1))
    print({k: len(v["proposed"]) for k, v in disc.items()})
asyncio.run(main())
