"""Freeze a validated dataset into an immutable, versioned benchmark with family-level splits.

Output (data/benchmark_versions/<version>/):
  checkpoints_public.jsonl  candidate-visible payload only (zen-checkpoint/1)
  checkpoints_full.jsonl    full checkpoints incl. hidden assertions (evaluator-only)
  traces_private.jsonl      validated reference traces (evaluator-only)
  splits.json, manifest.json
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from zen.paths import benchmark_dir
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import Checkpoint
from zen.storage.store import Dataset, read_jsonl, sha256_file, write_jsonl

PUBLIC_SCHEMA = "zen-checkpoint/1"
DEFAULT_SPLITS = {"dev": 0.2, "calibration": 0.1, "validation": 0.2, "test": 0.5}


class FreezeError(RuntimeError):
    pass


def assign_split(family_id: str, version: str, splits: dict[str, float]) -> str:
    h = int(hashlib.sha256(f"{version}|{family_id}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    acc = 0.0
    for name, frac in splits.items():
        acc += frac
        if h <= acc:
            return name
    return list(splits)[-1]


def public_payload(cp: Checkpoint) -> dict[str, Any]:
    return {"schema": PUBLIC_SCHEMA, "checkpoint_id": cp.checkpoint_id, "language": cp.language, "domain": cp.domain,
            "execution_scope": cp.execution_scope, "max_rollout_steps": cp.max_rollout_steps,
            "candidate_input": cp.candidate_input.model_dump()}


def freeze(ds: Dataset, version: str, *, splits: dict[str, float] | None = None, allow_provisional: bool = False,
           allow_unqualified: bool = False) -> dict[str, Any]:
    out = benchmark_dir(version)
    if out.exists():
        raise FreezeError(f"benchmark {version} already exists; versions are immutable — choose a new version")
    splits = splits or DEFAULT_SPLITS
    cps = read_jsonl(ds.checkpoints, Checkpoint)
    if not cps:
        raise FreezeError("no checkpoints to freeze")
    # qualification integrity (2026-11-19): no extraction path may bypass the measurement gate
    unq = [c.checkpoint_id for c in cps if not (c.hidden.qualification or {}).get("item_key")]
    if unq and not allow_unqualified:
        raise FreezeError(f"{len(unq)} checkpoints carry no qualification record (e.g. {unq[:3]}); only gate-qualified items "
                          "can be frozen. Pass --allow-unqualified to freeze a development set marked NOT valid for measurement.")
    tax = load_taxonomy()
    unapproved = sorted({v for cp in cps for v in cp.hidden.applicable_sub_axis_ids if tax.sub_axis(v).rubric.validation_status != "approved"})
    if unapproved and not allow_provisional:
        raise FreezeError(f"{len(unapproved)} applicable sub-axes have rubrics that are not human-approved "
                          f"(e.g. {unapproved[:5]}). Approve them or pass --allow-provisional.")
    out.mkdir(parents=True)
    assign = {cp.family_id: assign_split(cp.family_id, version, splits) for cp in cps}
    for cp in cps:
        cp.version = f"{version}"
    write_jsonl(out / "checkpoints_public.jsonl", [public_payload(c) for c in cps])
    write_jsonl(out / "checkpoints_full.jsonl", cps)
    write_jsonl(out / "traces_private.jsonl", read_jsonl(ds.validated))
    split_map = {cp.checkpoint_id: assign[cp.family_id] for cp in cps}
    (out / "splits.json").write_text(json.dumps(split_map, indent=1))
    # integrity: one trace / family never spans two splits
    trace_split: dict[str, set[str]] = {}
    for cp in cps:
        trace_split.setdefault(cp.parent_trace_id, set()).add(split_map[cp.checkpoint_id])
    assert all(len(s) == 1 for s in trace_split.values()), "trace spans multiple splits"
    manifest = {
        "benchmark_version": version, "source_dataset": ds.name, "purpose": "evaluation-only (never training)",
        "provisional": bool(unapproved), "unapproved_rubric_sub_axes": unapproved,
        "valid_for_measurement": not unq, "unqualified_checkpoints": len(unq),
        "taxonomy_sha256": tax.source_sha256, "split_unit": "scenario family",
        "splits": {s: sum(1 for v in split_map.values() if v == s) for s in splits},
        "families": len(assign), "checkpoints": len(cps), "traces": len(trace_split),
        "languages": sorted({c.language for c in cps}), "modes": sorted({c.mode for c in cps}),
        "files": {f.name: sha256_file(f) for f in sorted(out.glob("*.jsonl"))},
        "generator_provenance": sorted({t["provenance"]["generator"] for t in read_jsonl(ds.validated)}),
        "prompt_versions": sorted({t["provenance"]["prompt_version"] for t in read_jsonl(ds.validated)}),
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    return manifest


def load_benchmark(version: str, split: str | None = None) -> list[Checkpoint]:
    d = benchmark_dir(version)
    cps = read_jsonl(d / "checkpoints_full.jsonl", Checkpoint)
    if split:
        sm = json.loads((d / "splits.json").read_text())
        cps = [c for c in cps if sm[c.checkpoint_id] == split]
    return cps
