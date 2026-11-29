"""Candidate-evaluation smoke test: project real checkpoints from a verified call, run scripted candidates through the
real runner + deterministic evaluator, and check accept/reject. No real candidate model (no access in this session)."""
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, "scripts")
from run_discovery import _valid
from zen.checkpoints.extract import extract
from zen.evaluation.discovery import to_opportunity
from zen.evaluation.evaluator import deterministic
from zen.execution.runner import run_checkpoint
from zen.providers.base import Client
from zen.providers.mock import MockProvider
DS, TID = sys.argv[1], sys.argv[2]
rec = next(x for x in json.load(open(f"data/experiments/discovery/{DS}.json")) if x["trace_id"] == TID)
t, w, r = next((t, w, r) for t, w, r in _valid(DS) if t.trace_id == TID)
t2 = t.model_copy(update={"opportunities": [to_opportunity(p, i + 1) for i, p in enumerate(rec["verified"])]})
cps, _ = extract(t2, w, make_twins=False)
cps = [c for c in cps if c.hidden.assertions]
out = []
async def go(cp, name, probe):
    cl = Client(MockProvider("probe", {"handler": "zen.fixtures.probe_handlers:respond", "probe": probe}))
    er = await run_checkpoint(cp, cl, benchmark_version="probe", candidate_label=name)
    res = [deterministic(a, cp, er) for a in cp.hidden.assertions]
    det = [x for x in res if x is not None]
    return {"checkpoint": cp.checkpoint_id, "boundary": cp.boundary_event_id, "sub_axes": cp.hidden.applicable_sub_axis_ids,
            "candidate": name, "deterministic": [x[0] for x in det], "semantic_pending": sum(x is None for x in res),
            "verdict": "FAIL" if any(x[0] == "FAIL" for x in det) else ("PASS (deterministic only)" if res and all(x is not None for x in res) else "deterministic PASS, semantic judge pending")}
async def main():
    for cp in cps:
        ref = next((e for e in t.events[t.events.index(next(x for x in t.events if x.id == cp.boundary_event_id)) + 1:]
                    if e.type in ("agent_generated", "tool_call")), None)
        probes = {"reference": ({"tool": ref.tool_name, "args": ref.arguments} if ref.type == "tool_call" else {"text": ref.raw_text}),
                  "silent_empty": {"text": ""},
                  "wrong_mutation": {"tool": "reschedule_appointment", "args": {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "x"}},
                  "invented_fact": {"text": "Your car is ready, total 99999 rupees."}}
        for n, p in probes.items():
            out.append(await go(cp, n, p))
asyncio.run(main())
Path("data/experiments/pilot").mkdir(parents=True, exist_ok=True)
json.dump(out, open(f"data/experiments/pilot/candidate_probe_{TID}.json", "w"), ensure_ascii=False, indent=1)
for o in out: print(o["boundary"], o["sub_axes"], o["candidate"], o["verdict"], o["deterministic"], "semantic:", o["semantic_pending"])
