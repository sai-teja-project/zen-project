"""Reproducibility test of discovery (2026-11-23): run discovery/3 (exhaustive, chunked, temperature 0) N times on the
SAME stored canonical calls and compare stage outcomes pair by pair. No record is modified. Usage:
  discovery_repeat.py <out_dir> <n_runs> <record.json> ..."""
import asyncio, json, os, sys, types
from pathlib import Path

os.environ["ZEN_DISCOVERY_VERSION"] = "discovery/2"; os.environ["ZEN_DISCOVERY_EXHAUSTIVE"] = "1"


async def main():
    from zen import orchestrator as O
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build, load, situations_dir
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); N = int(sys.argv[2]); res = {}
    for f in sys.argv[3:]:
        rec = json.loads(Path(f).read_text()); sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
        t = Trace.model_validate(rec["trace"])
        cl = PrivacyGuardClient(make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False),
                                allowed_from(w.initial_state) | set(sit.synthetic_identifiers), [])
        runs = []
        for k in range(N):
            stub = types.SimpleNamespace(exp=f"repeat-{k}", batch=0, log=lambda step, **kw: None)
            d = await O._discover([t], {t.provenance.config_id: w}, cl, stub, "repeat")
            runs.append(d.get(t.trace_id, {}))
        res[rec["situation_id"]] = runs
        print(rec["situation_id"], [(r.get("enumeration") or {}).get("n") for r in runs], [len(r.get("assessments", [])) for r in runs],
              [len(r.get("proposed", [])) for r in runs], flush=True)
    (out / "REPEAT.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
    print("== REPEAT DONE", flush=True)

asyncio.run(main())
