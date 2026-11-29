"""Causal suffix repair: regenerate a call from the first event whose observation was wrong, keeping the prefix.

  python scripts/repair_suffix.py render  <dataset> <trace_id> <event_id>   # writes data/handoff/repair/<trace>.prompt.md
  python scripts/repair_suffix.py collect <dataset> <trace_id> <event_id> <new_dataset>

The prefix up to and including the corrected tool result is fixed (with the REAL observation from the sandbox); the
author continues the same call. The repaired trace keeps provenance (regeneration_of, repaired_from_event) and is
written to a new dataset; the original stays untouched.
"""
from __future__ import annotations

import json
import shutil
import sys

from zen.generation.generator import extract_json, to_trace
from zen.generation.world import build_world
from zen.paths import DATA
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

HANDOFF = DATA / "handoff" / "repair"


def _load(dataset: str, trace_id: str):
    ds = Dataset(dataset)
    t = next(x for x in read_jsonl(ds.raw, Trace) if x.trace_id == trace_id)
    cfg = next(ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs) if c["config_id"] == t.provenance.config_id)
    return t, cfg, build_world(cfg)


def _prefix(t: Trace, world, event_id: str) -> list[dict]:
    sb = world.sandbox(t.initial_state, t.fault_plan)
    calls, out = {}, []
    for e in t.events:
        d = e.model_dump(mode="json", exclude_none=True, exclude={"seq", "visibility", "annotations"})
        if e.type == "tool_call":
            calls[e.tool_call_id] = e
        elif e.type in ("tool_result", "tool_error") and e.tool_call_id in calls:
            res = sb.execute(calls[e.tool_call_id].tool_name, calls[e.tool_call_id].arguments or {})
            if e.id == event_id:  # the corrected observation: exactly what the tool returns
                d.pop("result", None), d.pop("error", None)
                if res.error is not None:
                    d.update(type="tool_error", error=res.error)
                else:
                    d.update(type="tool_result", result=res.result)
        out.append(d)
        if e.id == event_id:
            return out
    raise KeyError(event_id)


def render(dataset: str, trace_id: str, event_id: str) -> None:
    t, cfg, w = _load(dataset, trace_id)
    gen_prompt = (DATA / "handoff" / "subagent-v4" / f"{cfg.config_id}.prompt.md").read_text(encoding="utf-8")
    prefix = _prefix(t, w, event_id)
    nxt = max(int(e["id"][1:]) for e in prefix if e["id"][1:].isdigit()) + 1
    task = f"""

# CONTINUATION TASK (overrides the output instructions above where they conflict)
The call below already happened up to and including {event_id}. That tool result is the REAL system response — the
agent now knows everything in it. Continue the SAME call from the next event: same people, same language, same
conditions, consistent with everything said so far. Do not repeat or change earlier events. Number new events from
E{nxt}. Output ONLY JSON: {{"events": [ ...new events only... ], "terminal_state": ..., "unresolved_objectives": [...],
"opportunities": [...]}} (opportunities may refer to any event id).

EVENTS SO FAR:
{json.dumps(prefix, ensure_ascii=False, indent=0)}
"""
    HANDOFF.mkdir(parents=True, exist_ok=True)
    (HANDOFF / f"{trace_id}.prompt.md").write_text(gen_prompt + task, encoding="utf-8")
    print(f"rendered {trace_id} from {event_id}: prefix {len(prefix)} events, continue at E{nxt}")


def collect(dataset: str, trace_id: str, event_id: str, new_dataset: str) -> None:
    t, cfg, w = _load(dataset, trace_id)
    prefix = _prefix(t, w, event_id)
    cont = extract_json((HANDOFF / f"{trace_id}.response.json").read_text(encoding="utf-8"))
    data = {"events": prefix + cont["events"], "terminal_state": cont.get("terminal_state"),
            "unresolved_objectives": cont.get("unresolved_objectives", []), "opportunities": cont.get("opportunities", [])}
    new = to_trace(data, w, "subagent-v4:repair")
    new = new.model_copy(update={"trace_id": trace_id + "-R1"})
    new.provenance.regeneration_of = trace_id
    new.provenance.notes.append(f"suffix regenerated from {event_id} with the real tool observation (observation invariant)")
    dst = Dataset(new_dataset)
    dst.raw.parent.mkdir(parents=True, exist_ok=True)
    if not dst.configs.exists():
        shutil.copy(Dataset(dataset).configs, dst.configs)
    rows = [x for x in read_jsonl(dst.raw, Trace) if x.trace_id not in (trace_id, new.trace_id)] if dst.raw.exists() else []
    if not rows:  # start from the originals, then replace the repaired one
        rows = [x for x in read_jsonl(Dataset(dataset).raw, Trace) if x.trace_id != trace_id]
    rows.append(new)
    dst.raw.write_text("\n".join(x.model_dump_json() for x in rows) + "\n", encoding="utf-8")
    print(f"{new.trace_id}: {len(prefix)} kept + {len(cont['events'])} regenerated events -> {new_dataset}")


if __name__ == "__main__":
    {"render": render, "collect": collect}[sys.argv[1]](*sys.argv[2:])
