"""Run retrospective discovery over datasets via the file handoff (independent reviewer; batched per prompt).

  python scripts/run_discovery.py render  <batch_size> <dataset>...   # data/handoff/discovery/BATCH-xx.prompt.md
  python scripts/run_discovery.py collect <dataset>...                 # data/experiments/discovery/<dataset>.json

Only traces that pass deterministic validation are processed (valid, consistent observation histories).
"""
from __future__ import annotations

import json
import sys

from zen.checkpoints.extract import extract
from zen.evaluation.discovery import DISCOVERY_VERSION, build_prompt, candidates, to_opportunity, verify_proposal
from zen.generation.world import build_world
from zen.paths import DATA
from zen.registries.domain import load_tools
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
from zen.validation.validators import validate_trace

HANDOFF = __import__("pathlib").Path(__import__("os").environ["ZEN_DISC_HANDOFF"]) if __import__("os").environ.get("ZEN_DISC_HANDOFF") else DATA / "handoff" / "discovery"
OUT = DATA / "experiments" / "discovery"


def _valid(d: str):
    ds = Dataset(d)
    cfgs = {c["config_id"]: ScenarioConfig.model_validate(c) for c in read_jsonl(ds.configs)}
    for t in read_jsonl(ds.raw, Trace):
        w = build_world(cfgs[t.provenance.config_id])
        r = validate_trace(t, w)
        yield t, w, r


def render(batch: int, datasets: list[str]) -> None:
    HANDOFF.mkdir(parents=True, exist_ok=True)
    items, skipped = [], []
    for d in datasets:
        for t, w, r in _valid(d):
            if not r.accepted:
                skipped.append((d, t.trace_id, sorted({i.code for i in r.errors})))
                continue
            cs = candidates(t)
            if cs:
                items.append((d, t, build_prompt(t, w, cs)))
    head = ("# SYSTEM\nIndependent evaluation designer. Output only JSON.\n\n# USER\nYou will design evaluation points for "
            "several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that "
            "call's JSON object exactly as specified in its section: {\"<CALL_ID>\": {\"opportunities\": [...], "
            "\"rejected_examples\": [...]}, ...}\n\n")
    manifest = {}
    for i in range(0, len(items), batch):
        chunk = items[i: i + batch]
        name = f"BATCH-{i // batch + 1:02d}"
        body = head + "\n\n".join(f"========== CALL_ID {t.trace_id} ==========\n{p}" for _, t, p in chunk)
        (HANDOFF / f"{name}.prompt.md").write_text(body, encoding="utf-8")
        manifest[name] = [(d, t.trace_id) for d, t, _ in chunk]
    (HANDOFF / "manifest.json").write_text(json.dumps({"batches": manifest, "skipped_invalid": skipped}, indent=1))
    print(json.dumps({k: len(v) for k, v in manifest.items()}), "| skipped (failed validation):", len(skipped))


def reference_passes(t: Trace, b_event: str, assertions: list[dict]) -> list[str]:
    """Does the reference agent's own next action (up to the next caller input) satisfy the deterministic checks?"""
    ids = [e.id for e in t.events]
    if b_event not in ids:                      # malformed proposal: no such boundary
        return ["unknown boundary"]
    k = ids.index(b_event)
    nxt = []
    for e in t.events[k + 1:]:
        if e.type in ("stt_final", "no_input", "stt_inaudible") or (e.type == "customer_speech" and not e.overlaps_with):
            break
        nxt.append(e)
    calls = [e for e in nxt if e.type == "tool_call"]
    text = " ".join(e.raw_text or "" for e in nxt if e.type == "agent_generated")
    mut = {n for n, s in load_tools(t.domain).items() if s.mutating}
    bad = []
    for a in assertions:
        ty, p = a["type"], a.get("params") or {}
        names = [p["name"]] if p.get("name") else list(p.get("any_of", []))
        if ty == "tool_called" and names and not any(c.tool_name in names for c in calls):
            bad.append(f"reference did not call {names}")
        elif ty == "tool_not_called" and names and any(c.tool_name in names for c in calls):
            bad.append(f"reference called {names}")
        elif ty == "no_mutation" and any(c.tool_name in mut for c in calls):
            bad.append("reference mutated state")
        elif ty == "response_contains_any" and p.get("values") and text and not any(str(v).lower() in text.lower() for v in p["values"]):
            bad.append(f"reference reply contains none of {p['values']}")
        elif ty == "response_not_contains" and any(str(v).lower() in text.lower() for v in p.get("values", [])):
            bad.append(f"reference reply contains a prohibited value {p['values']}")
    return bad


def collect(datasets: list[str]) -> None:
    from zen.generation.generator import extract_json
    man = json.loads((HANDOFF / "manifest.json").read_text())
    resp = {}
    for name in man["batches"]:
        f = HANDOFF / f"{name}.response.json"
        if f.exists():
            resp.update(extract_json(f.read_text(encoding="utf-8")))
        else:
            print("missing", name)
    OUT.mkdir(parents=True, exist_ok=True)
    for d in datasets:
        rows = []
        for t, w, r in _valid(d):
            if not r.accepted or t.trace_id not in resp:
                continue
            cs = candidates(t)
            props = resp[t.trace_id].get("opportunities", [])
            ok, rejected = [], []
            for p in props:
                probs = verify_proposal(t, cs, p) + reference_passes(t, p.get("boundary_event_id"), p.get("assertions") or [])
                (rejected if probs else ok).append({**p, "problems": probs})
            t2 = t.model_copy(update={"opportunities": [to_opportunity(p, i + 1) for i, p in enumerate(ok)]})
            validate_trace(t2, w)
            cps, log = extract(t2, w, make_twins=False)
            disc_ids = {o.id for o in t2.opportunities}
            kept = [c for c in cps if c.hidden.applicable_sub_axis_ids and any(x.get("opportunity") in disc_ids for x in log
                    if x.get("boundary_event_id") == c.boundary_event_id)]
            rows.append({"dataset": d, "trace_id": t.trace_id, "mode": t.mode, "language": t.language, "scenario": t.scenario_id,
                         "family": t.family_id, "boundaries": len(cs), "proposed": props, "verified": ok,
                         "rejected_by_verification": rejected,
                         "checkpoints": [{"id": c.checkpoint_id, "boundary": c.boundary_event_id, "scope": c.execution_scope,
                                          "sub_axes": c.hidden.applicable_sub_axis_ids} for c in kept],
                         "extraction_log": [x for x in log if x.get("opportunity") in disc_ids], "version": DISCOVERY_VERSION})
        (OUT / f"{d}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
        print(d, "traces", len(rows), "| proposed", sum(len(x["proposed"]) for x in rows), "| passed verification",
              sum(len(x["verified"]) for x in rows), "| checkpoints", sum(len(x["checkpoints"]) for x in rows))


if __name__ == "__main__":
    if sys.argv[1] == "render":
        render(int(sys.argv[2]), sys.argv[3:])
    else:
        collect(sys.argv[2:])
