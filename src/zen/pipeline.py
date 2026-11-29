"""End-to-end dataset pipeline: generate -> validate (+replay) -> extract checkpoints."""
from __future__ import annotations

import asyncio
from typing import Any

from zen.checkpoints.extract import LeakageError, extract
from zen.generation.generator import generate_many
from zen.generation.world import build_world
from zen.providers.base import make_client
from zen.schemas.checkpoint import Checkpoint
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, append_jsonl, read_jsonl, write_jsonl
from zen.validation.validators import validate_trace


def generate(ds: Dataset, cfgs: list[ScenarioConfig], profile: str, *, dry_run: bool = False, concurrency: int | None = None) -> dict[str, int]:
    done = {a["config_id"] for a in read_jsonl(ds.attempts) if a.get("status") == "generated"}
    known = {c["config_id"] for c in read_jsonl(ds.configs)}
    append_jsonl(ds.configs, [c for c in cfgs if c.config_id not in known])
    client = make_client(profile, ledger_path=ds.ledger, dry_run=dry_run, concurrency=concurrency)

    def on_result(trace: Trace | None, attempt: dict[str, Any]) -> None:  # persisted as each finishes (resumable)
        append_jsonl(ds.attempts, [attempt])
        if trace:
            append_jsonl(ds.raw, [trace])

    results = asyncio.run(generate_many(cfgs, client, done=done, on_result=on_result))
    return {"attempted": len(results), "generated": sum(1 for t, _ in results if t), "skipped_done": len(cfgs) - len(results)}


def validate(ds: Dataset) -> dict[str, Any]:
    cfgs = {c["config_id"]: ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs)}
    traces = read_jsonl(ds.raw, Trace)
    acc, rej, reps = [], [], []
    for t in traces:
        rep = validate_trace(t, build_world(cfgs[t.provenance.config_id]))
        reps.append(rep.as_dict())
        if rep.accepted:
            t.final_state = {**t.final_state, "replayed": rep.replay_final_state}
            acc.append(t)
        else:
            rej.append({"trace_id": t.trace_id, "config_id": t.provenance.config_id, "errors": [i.__dict__ for i in rep.errors]})
    write_jsonl(ds.validated, acc)
    write_jsonl(ds.rejected, rej)
    write_jsonl(ds.reports, reps)
    codes: dict[str, int] = {}
    for r in rej:
        for e in r["errors"]:
            codes[e["code"]] = codes.get(e["code"], 0) + 1
    return {"traces": len(traces), "accepted": len(acc), "rejected": len(rej), "rejection_reasons": codes,
            "warnings": sum(len(r["warnings"]) for r in reps)}


def extract_checkpoints(ds: Dataset) -> dict[str, Any]:
    cfgs = {c["config_id"]: ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs)}
    cps: list[Checkpoint] = []
    logs: list[dict[str, Any]] = []
    leaks = 0
    for t in read_jsonl(ds.validated, Trace):
        try:
            c, log = extract(t, build_world(cfgs[t.provenance.config_id]))
        except LeakageError as e:
            leaks += 1
            logs.append({"trace_id": t.trace_id, "leakage_error": str(e)})
            continue
        cps += c
        logs += [{"trace_id": t.trace_id, **l} for l in log]
    write_jsonl(ds.checkpoints, cps)
    write_jsonl(ds.boundary_log, logs)
    rejected_labels = sum(len(l.get("rejected", {})) for l in logs)
    return {"checkpoints": len(cps), "twins": sum(1 for c in cps if c.twin_of), "traces_with_leakage": leaks,
            "proposed_labels_rejected": rejected_labels}
