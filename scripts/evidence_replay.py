"""POST-HOC evidence replay for checkpoints rejected by the mutation gate (harden/2 stores only per-attempt summaries).
For every rejected opportunity, re-runs zen.evaluation.mutation.test_checkpoint (unchanged gate code, same generator and
judge profiles as the run) on the ORIGINAL and, if present, the REPAIRED assertions, and stores every candidate reply,
its assigned label and kind, the evaluator verdict per sub-axis and the judge rationale.
This is NOT the original gate evidence: mutants are freshly generated. It never changes qualification or coverage.
Usage: python scripts/evidence_replay.py <run>"""
import asyncio, json, sys
from pathlib import Path

name = sys.argv[1]; R = Path("data/runs") / name


async def main():
    from zen.evaluation.harden import _single_cp
    import zen.evaluation.mutation as M
    from zen.evaluation.mutation import test_checkpoint, _reference
    captured = {}
    _orig = M.mutants
    async def recording(cp, opps, g):            # record the exact candidate replies (text + tool calls); gate logic unchanged
        cands, meta = await _orig(cp, opps, g)
        captured[(cp.checkpoint_id, opps[0].get("_replay_which"))] = cands
        return cands, meta
    M.mutants = recording
    from zen.generation.world import build_world
    from zen.providers.base import make_client
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    spec = json.load(open(R / "spec.json"))
    ledger = R / "export" / "evidence_replay_ledger.jsonl"
    gen = make_client(spec["reviewer"].get("mutation_generator", spec["author"]["profile"]), ledger_path=ledger, cache=False)
    judge = make_client(spec["reviewer"].get("judge", spec["reviewer"]["profile"]), ledger_path=ledger, cache=False)
    ds = Dataset(name); traces = {t.trace_id: t for t in read_jsonl(ds.raw, Trace)}
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    disc = {x["trace_id"]: x for f in sorted(R.glob("discovery_r*.json")) if not f.name.endswith(".pre_mutation.json") for x in json.load(open(f))}
    jobs = []
    for tid, d in disc.items():
        t = traces[tid]; w = build_world(cfgs[t.provenance.config_id])
        for r in d.get("rejected_by_mutation", []):
            for which, p in (("original", r["opportunity"]), ("repaired", r.get("repaired"))):
                if p:
                    jobs.append((tid, which, p, t, w))

    async def one(tid, which, p, t, w):
        cp = _single_cp(t, w, p)
        if cp is None:
            return {"trace": tid, "which": which, "sub_axis": p["sub_axis_id"], "boundary": p["boundary_event_id"], "error": "no applicable checkpoint"}
        try:
            res = await test_checkpoint(cp, [{**p, "_replay_which": which}], gen, judge)
        except Exception as e:  # noqa: BLE001
            return {"trace": tid, "which": which, "sub_axis": p["sub_axis_id"], "boundary": p["boundary_event_id"], "error": f"{type(e).__name__}: {e}"[:300]}
        cands = captured.get((cp.checkpoint_id, which), [])
        return {"trace": tid, "which": which, "sub_axis": p["sub_axis_id"], "boundary": p["boundary_event_id"],
                "assertions": p.get("assertions"), "required": p.get("required"), "prohibited": p.get("prohibited"),
                "reference": _reference(cp), **{k: res[k] for k in ("qualifies", "false_accepts", "false_rejects", "reference_passes",
                                                                    "do_nothing_fails", "reference_disputed", "generator", "rows")},
                "candidate_replies": cands}
    out = await asyncio.gather(*(one(*j) for j in jobs))
    (R / "export" / "EVIDENCE_REPLAY.json").write_text(json.dumps(
        {"label": "POST-HOC replay with freshly generated mutants; not the original gate evidence; does not change qualification",
         "gate": "mutation/2 (unchanged code)", "items": out}, indent=1, ensure_ascii=False, default=str))
    print(len(out), "replayed")

asyncio.run(main())
