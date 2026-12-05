"""Screening preflight (owner 2026-12-02; no spend, no model call). Records run-level fingerprints BEFORE any generation and refuses on a defect:
clean committed tree; engine-generated openings pass the opening gate in both languages; caller-view sync for every planned plan; per-setting model-config
hashes; prompt/rule/registry hashes. Writes <out>/PREFLIGHT.json (read by the monitor). Does not change generation.
Usage: screen_preflight.py --out DIR [--phase 1] [--settings a,b] [--allow-dirty]"""
from __future__ import annotations

import argparse, os, re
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


# prompt-reading end-of-call gates (correctness-1, owner 2026-12-03): the first paid c1 call failed spec-rule agreement because the agent prompt no longer stated a rule the designed items require.
# Lesson LES-089: a prompt change is only validated when the END-OF-CALL gate stack has read the new prompt. This preflight runs one MOCK call (no model, ₹0) per (plan, arm) through the full
# gate stack and blocks on any gate that complains about the prompt itself.
PROMPT_GATE_KEYS = {"spec_rule_mismatch"}
PROMPT_GATE_TEXT = re.compile(r"zen prompt|not stated in the|rule not stated|not in the candidate's prompt", re.I)


def prompt_gate_hits(gates: dict) -> list[str]:
    """the gates (key: first message) that read the prompt and failed."""
    out = []
    for k, v in (gates or {}).items():
        msgs = v if isinstance(v, list) else [v]
        if k in PROMPT_GATE_KEYS or any(PROMPT_GATE_TEXT.search(str(m)) for m in msgs): out.append(f"{k}: {str(msgs[0])[:160]}")
    return out


def prompt_rule_issues(trace: dict) -> list[str]:
    """run the prompt-reading end-of-call gate (v2_gates.spec_rule_issues) against the assembled agent prompt with EVERY rule type of registries/evaluation/spec_rules.yaml: a mock call has no
    designed items, so the gate would otherwise never read the prompt (the old c1 prompt passed a mock call and still failed the first paid call). Per-tool and per-field rules are skipped."""
    from zen.engine import v2_gates as G
    rules = G._spec_rules(); props = [{"sub_axis_id": "A01.S01", "assertions": [{"type": t, "params": {}} for t, r in rules.items() if not r.get("per_tool") and not r.get("per_field")]}]
    return G.spec_rule_issues(trace, props)


def assemble_prompts(job: dict) -> dict:
    """the REAL agent and caller system prompts for one job, assembled exactly as v3.run_call does (world, guidance, deployer coaching, profile edits) with no model call. A mock call cannot
    be used for this: its world differs and it has no designed items, so the prompt-reading gates never see the real prompt (the old c1 prompt passed a mock call)."""
    import hashlib
    from types import SimpleNamespace
    import v2_run as R
    from zen.engine import agent_prompt_b2 as B2, caller_sync as CS, correctness1 as C1, v3 as V3
    from zen.engine.spec_lines import block as spec_block
    from zen.linguistics import guidance as G
    from zen.simulation.engine import deployer_v2
    from zen.simulation.author_mode import caller_cadence_line
    old = os.environ.get("ZEN_PROFILE"); os.environ["ZEN_PROFILE"] = job.get("profile", "zen-v3-gold")
    try:
        p = json.loads(json.dumps(job["plan"]))
        R.MODEL_COUNT.clear(); R.BATCH_SIGS.clear(); R.BATCH_SITS.clear(); R.BATCH_N[0] = 1                  # v2_run.main state for a one-plan batch (every real job is one process, one plan, --no-world-register)
        R.BATCH_NAMES.clear(); R.BATCH_NAMES.update([(p.get("persona") or {}).get("name")] if (p.get("persona") or {}).get("name") else [])
        sit = R.feasible_situation(p)
        if sit is None: return {"job": job["id"], "error": "no feasible situation"}
        world, vmap = V3.prepare_world(p, sit); cview = CS.synced_view(sit, world, vmap)
        terms = list(world.language.automotive_terms_retained_in_english or [])
        ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True); gc = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=terms)
        agent = deployer_v2(world.agent_system_prompt + spec_block(list(world.scenario.tools)), ga.text) + V3.AGENT_NOTES
        if B2.active(): agent = B2.apply(agent, sit.language)
        if C1.prompts_active(): agent = C1.apply_agent(agent, sit.language)
        style = (C1.style_lines(gc.text) + C1.cadence_line_no_lengths(sit.language)) if C1.prompts_active() else V3.caller_style_lines(gc.text) + caller_cadence_line(sit.language)
        caller = V3.Caller(None, sit, p, SimpleNamespace(requests=[]), {}, style, view=cview).system
        trace = {"agent_system_prompt": agent, "tools": list(world.scenario.tools)}
        return {"job": job["id"], "profile": job.get("profile"), "agent_prompt": agent, "agent_prompt_chars": len(agent), "agent_prompt_sha": hashlib.sha256(agent.encode()).hexdigest()[:16],
                "caller_prompt_chars": len(caller), "caller_prompt_sha": hashlib.sha256(caller.encode()).hexdigest()[:16], "prompt_rule_issues": prompt_rule_issues(trace),
                "plant_infeasible": __import__("zen.engine.plant_feasibility", fromlist=["x"]).infeasible_plants(p, agent)}
    finally:
        if old is None: os.environ.pop("ZEN_PROFILE", None)
        else: os.environ["ZEN_PROFILE"] = old


def mock_gate_preflight(jobs: list[dict], out: Path, workers: int = 6, reuse_from: Path | None = None) -> list[dict]:
    """one mock call per job (plan x arm profile) through the full gate stack; the assembled agent prompt is read back and the prompt-reading gates are checked. With reuse_from, the assembled
    agent prompt must equal the stored prompt of the same job there (proves a reused call ran the same prompt)."""
    import concurrent.futures as cf, hashlib, subprocess
    def one(j):
        d = out / "preflight_mock" / j["id"]
        if d.exists(): import shutil; shutil.rmtree(d)
        d.mkdir(parents=True); (d / "plans.json").write_text(json.dumps([j["plan"]], ensure_ascii=False, indent=1))
        cmd = [sys.executable, str(REPO / "scripts/v2_run.py"), str(d), "--calls", "1", "--seed", str(j.get("seed", 1)), "--resume-plans", str(d / "plans.json"), "--start", "0", "--profile", j.get("profile", "zen-v3-gold"), "--no-world-register", "--mock"]
        r = subprocess.run(cmd, cwd=REPO, env={**os.environ, "PYTHONPATH": str(REPO / "src"), "ZEN_SHADOW_IN_MOCK": "1", "ZEN_SHADOW_STUB": "1"}, capture_output=True, text=True, timeout=600)
        fs = sorted(d.glob("calls/*.json")); row = {"job": j["id"], "profile": j.get("profile"), "rc": r.returncode, "call": bool(fs), "prompt_gate_hits": [], "agent_prompt_chars": None, "agent_prompt_sha": None, "reuse_prompt_equal": None}
        if fs:
            c = json.loads(fs[0].read_text()); pr = c["trace"].get("agent_system_prompt") or ""; row.update(agent_prompt_chars=len(pr), agent_prompt_sha=hashlib.sha256(pr.encode()).hexdigest()[:16], prompt_gate_hits=prompt_gate_hits(c.get("gates") or {}) + prompt_rule_issues(c["trace"]),
                                                                                 gates_in_mock=sorted(c.get("gates") or {}), shadow_ran=bool((c.get("side") or {}).get("shadow_auditor")))
            if reuse_from is not None:
                old = sorted((reuse_from / "jobs" / j["id"]).glob("calls/*.json"))
                if old: row["reuse_prompt_equal"] = (json.loads(old[0].read_text())["trace"].get("agent_system_prompt") or "") == pr
        return row
    with cf.ThreadPoolExecutor(workers) as ex: return list(ex.map(one, jobs))


def assemble_fresh(job: dict) -> dict:
    """assemble in a FRESH process: persona / workshop draws depend on per-process state, and a real call is the first (only) assembly in its process, so reuse-equality must be checked this way."""
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(job, f); fp = f.name
    r = subprocess.run([sys.executable, str(REPO / "scripts/screen_preflight.py"), "--assemble-one", fp], cwd=REPO, env={**os.environ, "PYTHONPATH": str(REPO / "src")}, capture_output=True, text=True, timeout=600)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {"job": job["id"], "error": f"fresh assembly failed: {r.stderr[-200:]}"}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=False, default="."); ap.add_argument("--phase", type=int, default=1); ap.add_argument("--settings"); ap.add_argument("--allow-dirty", action="store_true")
    ap.add_argument("--plans-file"); ap.add_argument("--plan-range")
    ap.add_argument("--mock-gates", action="store_true", help="blocking: one mock call per (plan, arm) through the full gate stack; blocks on prompt-reading gates (spec-rule agreement etc.)")
    ap.add_argument("--assemble-one", help="internal: assemble the prompts of one job (json file) and print the result as json")
    ap.add_argument("--reuse-from", help="a prior run folder whose completed jobs are reused: their stored agent prompt must equal the freshly assembled one"); a = ap.parse_args()
    if a.assemble_one:
        print(json.dumps(assemble_prompts(json.loads(Path(a.assemble_one).read_text())), ensure_ascii=False)); return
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
    import subprocess as _sp                                       # incident 4 (owner 2026-12-05): prompt-feeding registries vs production text, blocking
    _ng = _sp.run([sys.executable, str(Path(__file__).with_name("prompt_registry_scan.py")), "check"], capture_output=True, text=True)
    if _ng.returncode != 0: problems.append("prompt-registry n-gram scan blocking: " + (_ng.stdout.strip().splitlines() or ["?"])[-1])
    if t["dirty_files"] and not a.allow_dirty: problems.append(f"tree has {len(t['dirty_files'])} uncommitted file(s)")
    op = opening_preflight(); bad = [o for o in op if o["issues"]]
    if bad: problems.append(f"{len(bad)} engine pickup line(s) fail the opening gate: " + "; ".join(f"{o['language']} {o['line']!r}" for o in bad))
    try: cs = caller_sync_preflight([dict(p, plan_id=p["plan_id"]) for p in src_plans]); badc = [c for c in cs if c.get("mismatches") or c.get("error")]
    except Exception as e:  # noqa: BLE001
        cs = [{"error": f"{type(e).__name__}: {str(e)[:160]}"}]; badc = cs
    if badc: problems.append("caller-view sync preflight: " + json.dumps(badc)[:300])
    mg = []; asm = []
    if a.mock_gates:
        reuse = Path(a.reuse_from).expanduser() if a.reuse_from else None
        for j in jobs:                                              # EVERY plan in EVERY arm: the real prompts, read by the prompt-reading gates
            r = assemble_prompts(j)
            if r.get("error"): problems.append(f"prompt assembly failed for {j['id']}: {r['error']}"); asm.append(r); continue
            if r.get("plant_infeasible"): problems.append(f"plant-feasibility/1: {j['id']}: " + "; ".join(r["plant_infeasible"])[:240])
            if r["prompt_rule_issues"]: problems.append(f"prompt-reading gate (spec-rule agreement) fails on the assembled agent prompt of {j['id']}: " + "; ".join(r["prompt_rule_issues"])[:200])
            if reuse is not None:
                old = sorted((reuse / "jobs" / j["id"]).glob("calls/*.json"))
                if old:
                    fresh = assemble_fresh(j); r["reuse_prompt_equal"] = (json.loads(old[0].read_text())["trace"].get("agent_system_prompt") or "") == fresh.get("agent_prompt")
                    if not r["reuse_prompt_equal"]: problems.append(f"{j['id']}: the freshly assembled agent prompt differs from the reused call's prompt")
            asm.append({k: v for k, v in r.items() if k != "agent_prompt"})
        first = {}
        for j in jobs: first.setdefault(j["setting"], j)                  # ONE mock call per arm through the full gate stack (pipeline smoke, ₹0)
        mg = mock_gate_preflight(list(first.values()), Path(a.out).expanduser())
        for r in mg:
            if r["rc"] != 0 or not r["call"]: problems.append(f"mock call failed for {r['job']} (rc {r['rc']})")
            from zen.simulation.opening import profile as _prof
            os.environ["ZEN_PROFILE"] = r.get("profile") or ""
            if (_prof() or {}).get("shadow_auditor") and r["call"] and not r.get("shadow_ran"): problems.append(f"shadow auditor did not run in the mock call of {r['job']} (profile asks for it)")   # screen-hydrogen-high defect: the hook sat in the wrong function
            os.environ.pop("ZEN_PROFILE", None)
            if r["prompt_gate_hits"]: problems.append(f"prompt-reading gate failed in the mock call of {r['job']}: " + "; ".join(r["prompt_gate_hits"])[:200])
    for s, rs in iso.items():
        want = {"-": [], "caller": ["caller"], "agent": ["agent"], "combo": ["agent", "audit", "caller"], "prompt": []}.get(per_setting[s]["factor"], None)
        if s != "baseline" and base and want is not None and sorted(rs) != sorted(want): problems.append(f"setting {s} changes roles {rs}, expected {want}")
    rec = {"version": "screen-preflight/1", "tree": t, "registries_sha": {"domain_automotive": tracked_hash(["registries/domains/automotive"]), "evaluation": tracked_hash(["registries/evaluation"]), "linguistic_aggregates": tracked_hash(["registries/linguistic/production_aggregates"])},
           "gate_suite_version": GS.version(), "gate_versions": {"adjudicator": AJ.VERSION, "audit_gate": getattr(AG, "VERSION", None), "caller_guard": CG.VERSION, "turn_budget": TB.VERSION, "v3": getattr(V3, "VERSION", None)},
           "prompt_hashes": {"CALLER_SYS": h(V3.CALLER_SYS), "AGENT_NOTES": h(V3.AGENT_NOTES), "audit_SYSTEM": h(AG.SYSTEM), "adjudicator_SYSTEM": h(AJ.SYSTEM), "pickup_lines": h(V3.PICKUP)},
           "settings": per_setting, "roles_changed_vs_baseline": iso, "opening_preflight": op, "caller_view_sync": cs, "prompt_assembly": asm, "mock_gate_preflight": mg, "problems": problems, "ok": not problems, "plans": [p["plan_id"] for p in src_plans]}
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True); (out / "PREFLIGHT.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(json.dumps({"ok": rec["ok"], "problems": problems, "commit": t["commit"][:8], "dirty": len(t["dirty_files"]), "openings_checked": len(op), "plans_synced": len(cs), "prompts_assembled": len(asm), "prompt_rule_issues": sum(len(r.get("prompt_rule_issues") or []) for r in asm), "mock_calls": len(mg), "mock_call_gate_hits": sum(len(r["prompt_gate_hits"]) for r in mg), "reused_prompts_equal": [r["job"] for r in asm if r.get("reuse_prompt_equal") is True]}, ensure_ascii=False))
    sys.exit(0 if rec["ok"] else 2)


if __name__ == "__main__":
    main()
