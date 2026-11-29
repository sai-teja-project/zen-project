"""Step 1a (2026-11-25): reproducibility of discovery + check writing + qualification. The unchanged scripts/measure_downstream.py is
run twice on the same stored calls into run1/ and run2/ (its clients use cache=False, so nothing is replayed between runs), then the
runs are compared stage by stage. Temperature is 0 in discovery/judge requests; seeds are sent where the provider supports them
(Gemini via the proxy: no seed support -- recorded in the report).
Usage: ZEN_SPEND_CAP_USD=.. ZEN_BUDGET_LEDGER_DIRS=<out> repro_1a.py <out_dir> <call_record.json> [...]   |   repro_1a.py --compare <out_dir>"""
import json, os, subprocess, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation import profiles as P
FLAGS = {"ZEN_CUSTOMER_MODE": "single", "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_JUDGE_MODE": "per_item", "ZEN_REASONING_BUDGET": "1", "ZEN_CACHE_LAYOUT": "1",
         "ZEN_AGENT_VIEW_MODE": "per_step", "ZEN_TTS_PROFILE": "1", "ZEN_CONFORMANCE": "1", "ZEN_MUTATION_MODE": "split", "ZEN_DISCOVERY_VERSION": "discovery/2",
         **P.V1, "ZEN_DESIGN_CHECKS": "1", "ZEN_CHECK_LINT": "1"}


def run(out: Path, recs: list[str]):
    from zen.providers import governor
    if not governor.enabled():
        sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
    env = {**os.environ, **FLAGS}
    for k in ("run1", "run2"):                      # sequential: run2 starts only after run1 finished, no shared cache
        for f in recs:
            d = out / k / Path(f).stem.split("__")[0]; d.mkdir(parents=True, exist_ok=True)
            if (d / "DOWNSTREAM_SUMMARY.json").exists(): continue
            r = subprocess.run([sys.executable, str(REPO / "scripts/measure_downstream.py"), str(d), f], cwd=REPO, env=env, capture_output=True, text=True)
            (d / "run.log").write_text(r.stdout[-20000:] + r.stderr[-20000:]); print(k, d.name, "exit", r.returncode, flush=True)


def _load(d: Path):
    f = next(d.glob("*__downstream.json"), None)
    if f is None: return None
    x = json.loads(f.read_text()); D = x["discovery"]; Hd = x["hardened"]
    K = lambda p: (p.get("boundary_event_id"), p.get("sub_axis_id"))
    items = {}
    q = d / "qualified_checkpoints.jsonl"
    for l in (q.read_text().splitlines() if q.exists() else []):
        if l.strip():
            c = json.loads(l); items[(c["boundary_event_id"], c["hidden"]["qualification"]["sub_axis_id"])] = json.dumps(c["hidden"]["assertions"], sort_keys=True, ensure_ascii=False)
    return {"gate": x["source_gate"].get("eligible"), "proposed": {K(p) for p in D.get("proposed") or []}, "verified": {K(p) for p in D.get("verified") or []},
            "mutation": {(m["boundary"], m["sub_axis"]): m["status"] for m in Hd.get("mutation_log") or []}, "items": items}


def compare(out: Path):
    rep = {"calls": {}, "totals": {"items_run1": 0, "items_run2": 0, "identical": 0, "same_point_different_checks": 0, "only_one_run": 0}}
    for d1 in sorted((out / "run1").iterdir()):
        a, b = _load(d1), _load(out / "run2" / d1.name)
        if a is None or b is None: rep["calls"][d1.name] = {"error": "missing run"}; continue
        stage = None
        for s in ("gate", "proposed", "verified", "mutation", "items"):
            if a[s] != b[s]: stage = s; break
        ka, kb = set(a["items"]), set(b["items"])
        same = sum(a["items"][k] == b["items"][k] for k in ka & kb); diffc = len(ka & kb) - same; one = len(ka ^ kb)
        T = rep["totals"]; T["items_run1"] += len(ka); T["items_run2"] += len(kb); T["identical"] += same; T["same_point_different_checks"] += diffc; T["only_one_run"] += one
        rep["calls"][d1.name] = {"first_divergence": stage or "none", "items": [len(ka), len(kb)], "identical": same, "same_point_different_checks": diffc, "only_one_run": one,
                                 "proposed_overlap": [len(a["proposed"] & b["proposed"]), len(a["proposed"] | b["proposed"])]}
    T = rep["totals"]; union = T["identical"] + T["same_point_different_checks"] + T["only_one_run"]
    T["differ_share"] = round(1 - T["identical"] / union, 3) if union else None; T["pass_le_10pct"] = T["differ_share"] is not None and T["differ_share"] <= 0.10
    (out / "REPRO.json").write_text(json.dumps(rep, indent=1, default=str)); print(json.dumps(rep["totals"]))


if __name__ == "__main__":
    if sys.argv[1] == "--compare": compare(Path(sys.argv[2]))
    else: run(Path(sys.argv[1]), sys.argv[2:])
