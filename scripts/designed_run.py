"""Step 1R (2026-11-26): derive designed items for every stored call of a frozen set, twice, and compare. Pure code (no model calls).
Per call: designed_items.derive -> branch calls keep only boundaries after the fork -> verify_proposal (structure) + check_lint ->
checkpoint_for (unchanged extraction). Output: <out>/runN/designed_checkpoints.jsonl, SUMMARY.json; <out>/REPRO.json compares runs.
Usage: designed_run.py <frozen_dir> <out_dir>"""
import hashlib, json, os, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
os.environ.update({"ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2", "ZEN_ANCHOR_FIX": "1", "ZEN_ANCHOR_MODE": "persistent", "ZEN_VALIDATOR_FIX": "1",
                   "ZEN_CHECK_LINT": "1"})
from zen.evaluation import designed_items as DI
from zen.evaluation.check_lint import lint
from zen.evaluation.discovery import candidates, verify_proposal
from zen.evaluation.identity import checkpoint_for
from zen.schemas.trace import Trace
from zen.simulation.situation import build, load, situations_dir


def one_run(frozen: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True); fo = out / "designed_checkpoints.jsonl"; fo.write_text("")
    S = {"calls": 0, "proposals": 0, "items": 0, "dropped": Counter(), "per_sub_axis": Counter(), "per_call": {}}
    for f in sorted((frozen / "traces").glob("*__C__a1.json")):
        rec = json.loads(f.read_text()); t = Trace.model_validate(rec["trace"]); S["calls"] += 1
        sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit); ids = [e.id for e in t.events]
        br = next((d for d in rec.get("runtime_decisions") or [] if d.get("kind") == "branch"), None)
        ps = DI.derive(rec, t); S["proposals"] += len(ps); cs = candidates(t); got = []
        for p in ps:
            if br and ids.index(p["boundary_event_id"]) <= ids.index(br["after"]): S["dropped"]["branch prefix"] += 1; continue
            probs = [x for x in verify_proposal(t, cs, p) if not x.startswith("unknown assertion type")]
            probs += [f"lint: {x}" for x in lint(p["sub_axis_id"], p["assertions"])]
            if probs: S["dropped"]["verify/lint: " + probs[0][:60]] += 1; continue
            try:
                c = checkpoint_for(t, w, p)
            except Exception as e:  # noqa: BLE001
                S["dropped"]["extraction: " + type(e).__name__] += 1; continue
            if c is None: S["dropped"]["extraction: none"] += 1; continue
            c = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-D-{p['boundary_event_id']}-{p['sub_axis_id']}",
                                     "hidden": c.hidden.model_copy(update={"qualification": {"status": "designed", "designed": p["designed"], "sub_axis_id": p["sub_axis_id"],
                                                                                              "boundary_event_id": p["boundary_event_id"]}})})
            got.append(c); S["per_sub_axis"][p["sub_axis_id"]] += 1
        with open(fo, "a", encoding="utf-8") as fh:
            for c in got: fh.write(c.model_dump_json() + "\n")
        S["items"] += len(got); S["per_call"][f.name.split("__C__")[0]] = len(got)
    S["sha256"] = hashlib.sha256(fo.read_bytes()).hexdigest()
    (out / "SUMMARY.json").write_text(json.dumps({**S, "dropped": dict(S["dropped"]), "per_sub_axis": dict(sorted(S["per_sub_axis"].items()))}, indent=1))
    return S


if __name__ == "__main__":
    frozen, out = Path(sys.argv[1]), Path(sys.argv[2])
    a, b = one_run(frozen, out / "run1"), one_run(frozen, out / "run2")
    l1 = (out / "run1/designed_checkpoints.jsonl").read_text().splitlines(); l2 = (out / "run2/designed_checkpoints.jsonl").read_text().splitlines()
    rep = {"items_run1": len(l1), "items_run2": len(l2), "identical_lines": sum(x == y for x, y in zip(l1, l2)), "file_sha256_equal": a["sha256"] == b["sha256"]}
    rep["identical_share"] = round(rep["identical_lines"] / max(len(l1), len(l2), 1), 4)
    (out / "REPRO.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))
    print("items", a["items"], "calls", a["calls"], "per sub-axis", dict(sorted(a["per_sub_axis"].items())))
    print("dropped", dict(a["dropped"].most_common(12)))
