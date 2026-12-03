"""Screening preflight (owner 2026-12-02; no spend, no model call). Records run-level fingerprints BEFORE any generation and refuses on a defect:
clean committed tree; engine-generated openings pass the opening gate in both languages; caller-view sync for every planned plan; per-setting model-config
hashes; prompt/rule/registry hashes. Writes <out>/PREFLIGHT.json (read by the monitor). Does not change generation.
Usage: screen_preflight.py --out DIR [--phase 1] [--settings a,b] [--allow-dirty]"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))


def h(o) -> str: return hashlib.sha256((o if isinstance(o, str) else json.dumps(o, sort_keys=True, ensure_ascii=False, default=str)).encode()).hexdigest()[:16]


def tree() -> dict:
    run = lambda *a: subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.strip()      # noqa: E731
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"), "dirty_files": [l for l in run("status", "--porcelain").splitlines() if l.strip()]}


def tracked_hash(prefixes) -> str:
    files = subprocess.run(["git", "ls-files", "-z", *prefixes], cwd=REPO, capture_output=True, text=True).stdout.split("\0")
    d = hashlib.sha256()
    for f in sorted(x for x in files if x):
        p = REPO / f
        if p.is_file() and not p.is_symlink(): d.update(f.encode()); d.update(p.read_bytes())
    return d.hexdigest()[:16]


def opening_preflight() -> list[dict]:
    """every pickup line the engine can produce, as the opening gate sees it: outbound = pickup then agent greeting; inbound = agent greeting first."""
    from zen.engine import v3 as V3
    from zen.simulation.opening import order_issues
    out = []
    for lang, lines in V3.PICKUP.items():
        for line in lines:
            ev = [{"type": "customer_speech", "id": "E1", "reference_text": line}, {"type": "stt_final", "text": line}, {"type": "agent_generated", "id": "E2", "raw_text": "namaste"}]
            out.append({"language": lang, "line": line, "direction": "outbound", "issues": order_issues(ev, "outbound")})
    return out


def caller_sync_preflight(plans: list[dict]) -> list[dict]:
    from zen.engine import caller_sync as CS, v3 as V3
    import v2_run as R
    res = []
    for p in plans:
        sit = R.feasible_situation(p)
        if sit is None: res.append({"plan": p["plan_id"], "error": "no feasible situation"}); continue
        world, vmap = V3.prepare_world(p, sit); cview = CS.synced_view(sit, world, vmap)
        from zen.engine import figure_check as FC
        res.append({"plan": p["plan_id"], "mismatches": CS.mismatches(cview, world.initial_state, sit, orig=world._orig_state) + FC.blocking(cview, world.initial_state, sit)})
    return res


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--phase", type=int, default=1); ap.add_argument("--settings"); ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--plans-file"); ap.add_argument("--plan-range"); a = ap.parse_args()
    import screen_stage1 as S
    from zen.engine import adjudicator as AJ, audit_gate as AG, caller_guard as CG, gate_suite as GS, turn_budget as TB, v3 as V3
    import yaml
    only = a.settings.split(",") if a.settings else None; rng = tuple(int(x) for x in a.plan_range.split(":")) if a.plan_range else None; pf = Path(a.plans_file).expanduser() if a.plans_file else S.PLAN_SOURCE
    jobs = S.jobs_for(a.phase, only, pf, rng); t = tree()
    prof = yaml.safe_load((REPO / "configs/providers/profiles.yaml").read_text())["profiles"]; prof.update(yaml.safe_load((REPO / "configs/providers/screening.yaml").read_text())["profiles"])
    strip = lambda d: {k: v for k, v in d.items() if k not in ("project", "base_url", "base_url_env", "api_key_env")}      # noqa: E731
    per_setting = {}
    for j in jobs:
        roles = j["roles"]; per_setting[j["setting"]] = {"profile": j.get("profile"), "roles": roles, "role_config_hash": {r: h(strip(prof[p])) for r, p in roles.items()}, "factor": j["factor"]}
    base = per_setting.get("baseline", {}).get("role_config_hash", {}); iso = {}
    for s, v in per_setting.items():
        iso[s] = sorted(r for r in v["role_config_hash"] if base and v["role_config_hash"].get(r) != base.get(r))
    plans = json.loads(pf.read_text()); wanted = set(S.PHASE_PLANS[a.phase]) if a.phase in S.PHASE_PLANS else {j["plan"]["plan_id"] for j in jobs}; src_plans = [p for p in (plans if isinstance(plans, list) else plans.get("plans", [])) if p.get("plan_id") in wanted]
    problems = []
    if t["dirty_files"] and not a.allow_dirty: problems.append(f"tree has {len(t['dirty_files'])} uncommitted file(s)")
    op = opening_preflight(); bad = [o for o in op if o["issues"]]
    if bad: problems.append(f"{len(bad)} engine pickup line(s) fail the opening gate: " + "; ".join(f"{o['language']} {o['line']!r}" for o in bad))
    try: cs = caller_sync_preflight([dict(p, plan_id=p["plan_id"]) for p in src_plans]); badc = [c for c in cs if c.get("mismatches") or c.get("error")]
    except Exception as e:  # noqa: BLE001
        cs = [{"error": f"{type(e).__name__}: {str(e)[:160]}"}]; badc = cs
    if badc: problems.append("caller-view sync preflight: " + json.dumps(badc)[:300])
    for s, rs in iso.items():
        want = {"-": [], "caller": ["caller"], "agent": ["agent"], "combo": ["agent", "audit", "caller"], "prompt": []}.get(per_setting[s]["factor"], None)
        if s != "baseline" and want is not None and sorted(rs) != sorted(want): problems.append(f"setting {s} changes roles {rs}, expected {want}")
    rec = {"version": "screen-preflight/1", "tree": t, "registries_sha": {"domain_automotive": tracked_hash(["registries/domains/automotive"]), "evaluation": tracked_hash(["registries/evaluation"]), "linguistic_aggregates": tracked_hash(["registries/linguistic/production_aggregates"])},
           "gate_suite_version": GS.version(), "gate_versions": {"adjudicator": AJ.VERSION, "audit_gate": getattr(AG, "VERSION", None), "caller_guard": CG.VERSION, "turn_budget": TB.VERSION, "v3": getattr(V3, "VERSION", None)},
           "prompt_hashes": {"CALLER_SYS": h(V3.CALLER_SYS), "AGENT_NOTES": h(V3.AGENT_NOTES), "audit_SYSTEM": h(AG.SYSTEM), "adjudicator_SYSTEM": h(AJ.SYSTEM), "pickup_lines": h(V3.PICKUP)},
           "settings": per_setting, "roles_changed_vs_baseline": iso, "opening_preflight": op, "caller_view_sync": cs, "problems": problems, "ok": not problems, "plans": [p["plan_id"] for p in src_plans]}
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True); (out / "PREFLIGHT.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(json.dumps({"ok": rec["ok"], "problems": problems, "commit": t["commit"][:8], "dirty": len(t["dirty_files"]), "openings_checked": len(op), "plans_synced": len(cs)}, ensure_ascii=False))
    sys.exit(0 if rec["ok"] else 2)


if __name__ == "__main__":
    main()
