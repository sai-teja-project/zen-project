"""Stage 1 model screening (owner 2026-12-01): GOLD-T5 plans under a NEW seed, one factor at a time against the baseline, run in a
worker pool. Screening only: nothing is adopted here.

- each job = one setting x one plan, in its own process and folder (own events, ledger, call ids);
- one shared budget: every process writes its ledger under <out>, the governor locks in-flight reservations there, and the pool does not
  start a job unless spent + the expected rest of running jobs + this job fits the cap;
- one model check and one passing drift check are made or reused once and shared by all jobs;
- provider failures are recorded as infrastructure, retried once under a new run id, and never counted against a setting.

Usage: screen_stage1.py --out ~/zen_experiments/screen-s1 --cap-usd 12 [--mock] [--phase 1|2] [--settings a,b] [--price-only]"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
BASE = {"caller": "engine-claude-opus", "agent": "vertex-gemini-4-neon", "audit": "engine-claude-opus"}
SEED = 2602
PLAN_SOURCE = Path.home() / "zen_experiments/gold-t5/plans.json"
PHASE_PLANS = {1: ["P2601-001", "P2601-003"], 2: ["P2601-009"]}        # hi booking-cancel, ta reschedule; third: ta estimate
DUPLICATE_WORLDS = [("P2601-000", "P2601-008"), ("P2601-009", "P2601-010")]
# expected USD per call (GOLD-T5 ledger scaled by configured prices); replaced by observed costs as jobs finish
SETTINGS = [
    ("baseline", "-", {}, 0.39),
    # owner 2026-12-02 (Option F' wave 1): the SAME Opus caller (same alias, same deployment) over the Anthropic-protocol route that honours prompt caching.
    # Route equivalence is NOT established; this is a separate experimental candidate, never a replacement of the uncached baseline.
    ("caller-opus-cached", "caller", {"caller": "engine-claude-opus-cached"}, 0.17),
    ("caller-sonnet-low", "caller", {"caller": "screen-sonnet-low"}, 0.26),
    ("caller-flash-low", "caller", {"caller": "screen-flash38-low"}, 0.22),
    ("caller-lite-low", "caller", {"caller": "screen-lite-low"}, 0.19),
    ("caller-gptoss-low", "caller", {"caller": "screen-gptoss-low"}, 0.18),
    # owner 2026-12-01 ("try gemini hydrogen and sonnet combo"): the original zen-v3 pairing. THREE roles change at once: the blocking audit
    # cannot stay Opus (family separation: no auditor shares the agent's family), so Gemini 3.8 Flash audits.
    ("combo-hydrogen-caller-sonnet-agent", "combo", {"caller": "vertex-gemini-4-hydrogen", "agent": "litellm-sonnet", "audit": "vertex-gemini-3.8-flash"}, 0.30),
    ("agent-neon-low", "agent", {"agent": "screen-neon-low"}, 0.37),
    ("agent-neon-medium", "agent", {"agent": "screen-neon-medium"}, 0.38),
    ("agent-neon-dynamic", "agent", {"agent": "screen-neon-dynamic"}, 0.37),
    ("agent-flash38-low", "agent", {"agent": "screen-flash38-low"}, 0.39),
    ("agent-lite-low", "agent", {"agent": "screen-lite-low"}, 0.34),
    # amendment 27 (owner 2026-12-02): the paid pooled equivalence test, Control vs (b2). SAME roles; the arms differ ONLY in the engine profile (zen-v3-gold vs
    # zen-v3-gold-b2, key agent_prompt). Run with --phase 3 --plans-file <40 plans>; est. = mean measured cost per call (baseline pair 0.275, incl. audit).
    ("equiv-control", "prompt", {}, 0.28),
    ("equiv-b2", "prompt", {}, 0.28),
    # correctness-1 (owner milestone 2026-12-03): option C. Arms differ ONLY in the engine profile (zen-v3-gold vs zen-v3-gold-c1). A plan's `arms` list (in the pinned plans file)
    # says which arms run it (the fixes arm runs all 30, the control arm 15 of them).
    ("c1-control", "prompt", {}, 0.34),
    ("c1", "prompt", {}, 0.34),
    # screen-hydrogen-high (owner 2026-12-05, pre-registered registries/evaluation/screen_hydrogen_high.yaml): both arms run profile zen-v3-gold-f1 with the caller and adjudicator on the cached Opus route; they differ ONLY in the agent.
    ("f1-neon", "combo", {"caller": "engine-claude-opus-cached", "adjudicator": "engine-claude-opus-cached"}, 0.37),
    ("f1-hydrogen", "combo", {"caller": "engine-claude-opus-cached", "adjudicator": "engine-claude-opus-cached", "agent": "vertex-gemini-4-hydrogen-high"}, 0.27),
]
PROFILE_OF = {"equiv-b2": "zen-v3-gold-b2", "c1": "zen-v3-gold-c1", "f1-neon": "zen-v3-gold-f1", "f1-hydrogen": "zen-v3-gold-f1"}            # every other setting runs the default GOLD profile
PHASE3_SEED = 2701
DROPPED = {"caller-flash-minimal": "thinking 'off' (MINIMAL): Vertex answers HTTP 400 'Thinking level is unsupported: THINKING_LEVEL_MINIMAL'",
           "agent-neon-minimal": "thinking 'off' (MINIMAL): Vertex answers HTTP 400 'Thinking level is unsupported: THINKING_LEVEL_MINIMAL'"}   # owner 2026-12-01: dropped, noted in the report
VOID_PATTERNS = ("is not a pickup line", "does not follow the pickup line")         # opening-gate/2 failures on a pickup line the ENGINE chose (code, never a model)
CUT = ["agent: Opus (barred from the agent role in code; costlier than the baseline)", "agent: Sonnet (family-separation rule: the blocking audit is Anthropic)",
       "agent: gemini-4-carbon (costlier than the baseline)", "agent: gemini-4-hydrogen (judge and caller roles only)", "DeepSeek (integrity hold), GLM and MiniMax (quarantined)",
       "caller: Flash-Lite minimal (one Lite setting is enough to screen)"]
OPTIONAL = {"combo-hydrogen-caller-sonnet-agent", "equiv-control", "equiv-b2", "c1-control", "c1", "f1-neon", "f1-hydrogen"}          # runs only when named in --settings (owner: no combo run until confirmed)
PROVIDER_OF = lambda p: "vertex" if p.startswith(("vertex-", "screen-neon", "screen-flash", "screen-lite", "screen-gptoss")) else "proxy"   # noqa: E731
PROVIDER_LIMIT = {"proxy": 4, "vertex": 4}
CHECK_BATCH = 3
JUDGE_RESERVE = 1.4          # adjudicator/auditor screening and model checks, kept free inside the cap


def plans_for(phase: int, source: Path = PLAN_SOURCE, plan_range: tuple[int, int] | None = None) -> list[dict]:
    from zen.simulation.persona import draw
    if phase == 3:                                           # the equivalence test: plans come from a generated, pinned plans file (personas already drawn)
        ps = json.loads(Path(source).read_text()); a, b = plan_range or (0, len(ps))
        return [dict(p, seed=p.get("seed", PHASE3_SEED)) for p in ps[a:b]]
    all_ = {p["plan_id"]: p for p in json.loads(source.read_text())}
    chosen = PHASE_PLANS[phase]
    for a, b in DUPLICATE_WORLDS:
        if a in chosen and b in chosen: raise ValueError(f"duplicate-world pair selected: {a}, {b}")
    out = []
    for pid in chosen:
        p = json.loads(json.dumps(all_[pid])); p["plan_id"] = pid.replace("P2601", f"P{SEED}"); p["source_plan"] = pid
        p["persona"] = draw(f"v2|seed{SEED}|{p['plan_id']}", 1, language=p["language"])[0]
        out.append(p)
    return out


def jobs_for(phase: int, only: list[str] | None, source: Path = PLAN_SOURCE, plan_range: tuple[int, int] | None = None) -> list[dict]:
    out = []
    if phase == 3 and (not only or not set(only) <= {"equiv-control", "equiv-b2", "c1-control", "c1", "f1-neon", "f1-hydrogen"}):
        raise ValueError("phase 3 runs only the equivalence arms (or the correctness-1 arms): --settings equiv-control,equiv-b2 or c1-control,c1")
    for p in plans_for(phase, source, plan_range):                       # plan-major: every setting gets its first plan before any gets a second
        for sid, factor, swap, est in SETTINGS:
            if (only and sid not in only) or (not only and sid in OPTIONAL): continue
            if p.get("arms") and sid in {"c1", "c1-control"} and sid not in p["arms"]: continue          # option C: the control arm runs a subset of the plans
            roles = {**BASE, **swap}
            out.append({"id": f"{sid}__{p['plan_id']}", "setting": sid, "factor": factor, "plan": p, "roles": roles, "est_usd": est, "profile": PROFILE_OF.get(sid, "zen-v3-gold"), "seed": p.get("seed", SEED),
                        "providers": sorted({PROVIDER_OF(roles["caller"]), PROVIDER_OF(roles["agent"]), PROVIDER_OF(roles["audit"]), "proxy"}), "status": "waiting", "attempt": 0})
    return out


FIXED_ROLES = {"planner": "litellm-sonnet", "tightener": "vertex-gemini-4-neon", "adjudicator": "engine-claude-opus"}      # hardcoded in v2_run.one_v3; never swapped


def check_isolation(jobs: list[dict], profiles: dict | None = None) -> list[str]:
    """owner 2026-12-01 (2): refuse a job whose NON-TESTED roles (gates, tightener, adjudicator, auditor, judge, and their models and thinking) differ from the
    baseline's, apart from the factor under test. Compares profile names AND each profile's stored config."""
    if profiles is None:
        from zen.providers.base import load_profiles
        profiles = load_profiles()
    base = {**BASE}; bad = []
    cfg = lambda p: json.dumps(profiles.get(p), sort_keys=True, default=str)       # noqa: E731
    for j in jobs:
        roles = j["roles"]; diff = [r for r in ("caller", "agent", "audit") if roles.get(r) != base[r]]
        if j["factor"] == "combo": continue                       # a labelled combination changes several roles on purpose
        if j["setting"] != "baseline" and j["factor"] != "prompt" and len(diff) != 1: bad.append(f"{j['id']}: changes {diff or 'nothing'}; a one-factor setting changes exactly one role")
        if j["factor"] in ("caller", "agent") and diff and diff != [j["factor"]]: bad.append(f"{j['id']}: factor {j['factor']} but {diff} differ from the baseline")
        for r in ("caller", "agent", "audit"):
            if r not in diff and cfg(roles[r]) != cfg(base[r]): bad.append(f"{j['id']}: untested role {r} uses a profile with a different config")
        for r, pr in FIXED_ROLES.items():
            if cfg(pr) != cfg(FIXED_ROLES[r]): bad.append(f"{j['id']}: fixed role {r} changed")
    src = (REPO / "scripts/v2_run.py").read_text()
    bad += [f"v2_run.py no longer hardcodes the fixed role {r}={p}" for r, p in FIXED_ROLES.items() if f'"{p}"' not in src]
    return bad


def tree_state() -> dict:
    """the committed tree this run executes (owner 2026-12-01 item 3): HEAD and whether anything is uncommitted."""
    import subprocess
    run = lambda *a: subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True).stdout.strip()      # noqa: E731
    return {"commit": run("rev-parse", "HEAD"), "branch": run("rev-parse", "--abbrev-ref", "HEAD"), "dirty_files": [l for l in run("status", "--porcelain").splitlines() if l.strip()]}


def ledger_rows(d: Path) -> list[dict]:
    out = []
    for f in d.rglob("api_ledger.jsonl"):
        for l in f.read_text().splitlines():
            if l.strip():
                try: out.append(json.loads(l))
                except json.JSONDecodeError: pass                # a line being written
    return out


def cost(d: Path) -> float:
    return sum((r.get("cost_usd") or 0.0) or (r.get("worst_case_usd") or 0.0 if r.get("cost_unknown") else 0.0) for r in ledger_rows(d))


def save_state(out: Path, state: dict) -> None:
    tmp = out / "pool_state.tmp"; tmp.write_text(json.dumps(state, indent=1, default=str)); tmp.replace(out / "pool_state.json")


def classify(job_dir: Path, rc: int) -> tuple[str, dict]:
    """completed (a call file exists: gates judged it) | infra (provider / transport / process failure) | engine_failed (anything else)."""
    calls = sorted((job_dir / "calls").glob("*.json")) if (job_dir / "calls").exists() else []
    if calls:
        d = json.loads(calls[0].read_text())
        msgs = " ".join(str(i.get("message")) for i in (d.get("validation") or {}).get("issues") or [] if i.get("code") == "opening_order")
        if "opening" in (d.get("gates") or {}) and any(x in msgs for x in VOID_PATTERNS):
            return "void", {"why": "pipeline defect: the opening gate rejected the engine's own pickup line", "gates": sorted(d.get("gates") or {}), "detail": msgs[:160]}
        return "completed", {"spotless_candidate": not d.get("gates"), "gates": sorted(d.get("gates") or {})}
    led = json.loads((job_dir / "ledger.json").read_text()) if (job_dir / "ledger.json").exists() else {}
    why = " ".join(str(r.get("reasons")) for r in led.get("rejected", []))
    errors = [r for r in ledger_rows(job_dir) if r.get("error")]
    if "ProviderError" in why or "RateLimit" in why or "Timeout" in why or (errors and any(r.get("status") in (408, 409, 429, 500, 502, 503, 529) for r in errors)):
        return "infra", {"why": why[:200], "provider_errors": len(errors)}
    return "engine_failed", {"why": why[:200] or f"exit {rc}"}


async def run_job(out: Path, job: dict, a, env_base: dict) -> None:
    name = job["id"] + (f"__r{job['attempt'] + 1}" if job["attempt"] else "")
    d = out / "jobs" / name; d.mkdir(parents=True, exist_ok=False); job["dir"] = name
    (d / "plans.json").write_text(json.dumps([job["plan"]], ensure_ascii=False, indent=1))
    env = {**env_base, "ZEN_CALLER_PROFILE": job["roles"]["caller"], "ZEN_AGENT_PROFILE": job["roles"]["agent"], "ZEN_AUDIT_PROFILES": job["roles"]["audit"],
           **({"ZEN_ADJUDICATOR_PROFILE": job["roles"]["adjudicator"]} if job["roles"].get("adjudicator") else {})}
    cmd = [sys.executable, str(REPO / "scripts/v2_run.py"), str(d), "--calls", "1", "--seed", str(job.get("seed", SEED)), "--resume-plans", str(d / "plans.json"), "--start", "0",
           "--profile", job.get("profile", "zen-v3-gold"), "--no-world-register", "--live"]
    cmd += ["--mock"] if a.mock else ["--run-id", f"screen-{name}", "--budget-usd", str(a.cap_usd), "--budget-dirs", str(getattr(a, "budget_dir", None) or out)]
    with open(d / "run.log", "w") as log:
        proc = await asyncio.create_subprocess_exec(*cmd, cwd=REPO, env=env, stdout=log, stderr=log)
        rc = await proc.wait()
    job["status"], job["result"] = classify(d, rc); job["rc"] = rc; job["cost_usd"] = round(cost(d), 5); job["ended"] = time.time()


async def pool(out: Path, jobs: list[dict], a, env_base: dict, runner=run_job) -> dict:
    state = {"cap_usd": a.cap_usd, "concurrency": a.concurrency, "jobs": jobs, "started": time.time(), "stopped": None, "mock": a.mock}
    running: dict[asyncio.Task, dict] = {}; queue = list(jobs)
    while queue or running:
        for job in list(queue):
            if len(running) >= a.concurrency or state["stopped"]: break
            busy = {p: sum(p in j["providers"] for j in running.values()) for p in PROVIDER_LIMIT}
            if any(busy[p] >= PROVIDER_LIMIT[p] for p in job["providers"]): continue
            done = [j for j in jobs if j["setting"] == job["setting"] and j.get("cost_usd") and j["status"] == "completed"]
            est = max([j["cost_usd"] for j in done] or [job["est_usd"]])
            spent = cost(getattr(a, "budget_dir", None) or out)
            rest = sum(max(0.0, j["expected_usd"] - cost(out / "jobs" / j["dir"])) if j.get("dir") else j["expected_usd"] for j in running.values())
            if spent + rest + est + a.reserve_usd > a.cap_usd:
                state["stopped"] = {"rule": "projection over the cap", "spent_usd": round(spent, 4), "running_rest_usd": round(rest, 4), "next_job": job["id"],
                                    "next_est_usd": round(est, 4), "reserve_usd": a.reserve_usd, "cap_usd": a.cap_usd}
                break
            queue.remove(job); job.update(status="running", expected_usd=est, started=time.time())
            running[asyncio.create_task(runner(out, job, a, env_base))] = job
            await asyncio.sleep(0)
        save_state(out, state)
        if not running: break
        finished, _ = await asyncio.wait(list(running), timeout=2.0, return_when=asyncio.FIRST_COMPLETED)
        for t in finished:
            job = running.pop(t)
            if t.exception(): job["status"], job["result"] = "infra", {"why": f"{type(t.exception()).__name__}: {t.exception()}"[:200]}
            if job["status"] == "infra" and job["attempt"] == 0 and not state["stopped"]:
                retry = {k: v for k, v in job.items() if k not in ("dir", "result", "rc", "cost_usd", "ended", "started", "expected_usd")}
                retry.update(attempt=1, status="waiting"); jobs.append(retry); queue.append(retry); await asyncio.sleep(a.backoff_s)
        save_state(out, state)
    for job in queue: job["status"] = "not_started"
    state["ended"] = time.time(); save_state(out, state)
    return state


def environment(out: Path, a) -> dict:
    env = {**os.environ, "ZEN_AUDIT_PROFILES": "engine-claude-opus", "ZEN_DIAG_FP": "0", "ZEN_CALLER_REALISM": "1",
           "ZEN_ADJUDICATE": "1", "ZEN_PROJECT_RESERVE": "0", "ZEN_AUDIT_ALL": "1", "PYTHONPATH": str(REPO / "src")}
    if not a.mock:
        env.update({"ZEN_CANARY_FILE": str(a.canary_file), "ZEN_DRIFT_FILE": str(a.drift_file)})
    return env


async def model_check(out: Path, a, jobs: list[dict]) -> Path:
    """one model check for every profile the jobs use (tool probe for every agent), before any call."""
    from zen.providers.canary import run as canary
    profiles = sorted({"litellm-sonnet", "engine-claude-opus", "vertex-gemini-4-neon"} | {j["roles"][r] for j in jobs for r in ("caller", "agent", "audit")} | {j["roles"]["adjudicator"] for j in jobs if j["roles"].get("adjudicator")})
    agents = {j["roles"]["agent"] for j in jobs}
    rows, spend = [], 0.0
    for i in range(0, len(profiles), CHECK_BATCH):            # canary/1 caps itself at $0.05 per run: check in small batches
        chunk = profiles[i:i + CHECK_BATCH]
        res = await canary(chunk, out / "checks" / f"batch{i // CHECK_BATCH}", tool_probes=sorted(agents & set(chunk)))
        rows += res["aliases"]; spend += res["spend_usd"]
    f = out / "checks" / "CANARY.json"; f.write_text(json.dumps({"version": "canary/1", "spend_usd": round(spend, 6), "aliases": rows}, indent=1))
    return f


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--cap-usd", type=float, default=12.0)
    ap.add_argument("--phase", type=int, default=1, choices=[1, 2, 3]); ap.add_argument("--settings")
    ap.add_argument("--plans-file", help="phase 3: the pinned plans file"); ap.add_argument("--plan-range", help="phase 3: a:b slice of the plans file (stage 1 = 0:10, stage 2 = 10:40)")
    ap.add_argument("--owner-cap-usd", type=float, default=12.0, help="the owner-approved ceiling for THIS experiment (screening default $12; the b2 equivalence test $24)"); ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--reserve-usd", type=float, default=JUDGE_RESERVE); ap.add_argument("--backoff-s", type=float, default=20.0)
    ap.add_argument("--drift-file", default=str(Path.home() / "zen_experiments/gold-t5/DRIFT_CHECK.json"))
    ap.add_argument("--allow-dirty", action="store_true", help="tests only: run from an uncommitted tree")
    ap.add_argument("--reclassify", action="store_true", help="re-judge stored jobs (void detection); runs nothing")
    ap.add_argument("--budget-dir", help="shared budget folder (default: --out); a pool inside another pool's folder counts against it")
    ap.add_argument("--mock", action="store_true"); ap.add_argument("--price-only", action="store_true"); a = ap.parse_args()
    a.budget_dir = Path(a.budget_dir).expanduser() if a.budget_dir else None
    if a.cap_usd > a.owner_cap_usd: sys.exit(f"the owner's cap for this experiment is ${a.owner_cap_usd:g}")
    only = a.settings.split(",") if a.settings else None
    rng = tuple(int(x) for x in a.plan_range.split(":")) if a.plan_range else None
    jobs = jobs_for(a.phase, only, Path(a.plans_file).expanduser() if a.plans_file else PLAN_SOURCE, rng)
    bad = check_isolation(jobs)
    if bad: sys.exit("isolation check refused the run (no request sent):\n  " + "\n  ".join(bad))
    ts = tree_state()
    if not a.mock and not a.price_only and ts["dirty_files"] and not a.allow_dirty: sys.exit(f"refused: the tree has {len(ts['dirty_files'])} uncommitted file(s); run from a committed, certified tree (commit {ts['commit'][:8]})")
    grid = {"phase": a.phase, "plans": (PHASE_PLANS[a.phase] if a.phase in PHASE_PLANS else sorted({j["plan"]["plan_id"] for j in jobs})), "seed": (PHASE3_SEED if a.phase == 3 else SEED), "settings": len({j["setting"] for j in jobs}), "jobs": len(jobs),
            "expected_generation_usd": round(sum(j["est_usd"] for j in jobs), 2), "reserve_usd": a.reserve_usd, "cap_usd": a.cap_usd, "cut": CUT}
    if a.price_only:
        print(json.dumps(grid, indent=1)); return
    out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    prior = json.loads((out / "pool_state.json").read_text())["jobs"] if (out / "pool_state.json").exists() else []
    if a.reclassify:                                        # re-judge stored jobs with the current rules; nothing is deleted or re-run
        for j in prior:
            if j.get("dir") and j["status"] in ("completed", "void"):
                j["status"], j["result"] = classify(out / "jobs" / j["dir"], j.get("rc", 0))
        save_state(out, {**json.loads((out / "pool_state.json").read_text()), "jobs": prior})
        c = {}
        for j in prior: c[j["status"]] = c.get(j["status"], 0) + 1
        print(json.dumps({"reclassified": c})); return
    have = {j["id"] for j in prior if j["status"] in ("completed", "engine_failed")}          # a void job is NOT done: it is re-run
    jobs = [j for j in jobs if j["id"] not in have]
    for j in jobs:                                           # a rerun of an unfinished job gets a new folder and run id
        j["attempt"] = sum(1 for d in (out / "jobs").glob(j["id"] + "*")) if (out / "jobs").exists() else 0
    grid["tree"] = ts; grid["audit_all"] = True; grid["provisional_note"] = "phase 1 (commit 7f5b60a + 19 uncommitted files) is PROVISIONAL; this phase runs on the committed tree above"
    (out / "GRID.json").write_text(json.dumps(grid, indent=1))
    if not a.mock:
        if os.environ.get("ZEN_NO_SPEND") == "1": sys.exit("spend-guard: ZEN_NO_SPEND=1 is set")
        from zen.providers.base import make_client
        for p in sorted({j["roles"][r] for j in jobs for r in ("caller", "agent", "audit")} | {j["roles"]["adjudicator"] for j in jobs if j["roles"].get("adjudicator")}): make_client(p, cache=False)   # LES-031: refuse at $0
        os.environ.update({"ZEN_SPEND_CAP_USD": str(a.cap_usd), "ZEN_BUDGET_LEDGER_DIRS": str(getattr(a, "budget_dir", None) or out)})
        a.canary_file = asyncio.run(model_check(out, a, jobs))
        res = json.loads(Path(a.canary_file).read_text())
        failed = {r["alias"] for r in res["aliases"] if not r["passed"]}
        for j in jobs:                                       # a setting whose model fails the check is dropped, never swapped
            bad = [j["roles"][r] for r in ("caller", "agent", "audit") if j["roles"][r] in failed]
            if bad: j["status"], j["result"] = "model_check_failed", {"profiles": bad}
        if {"engine-claude-opus", "litellm-sonnet"} & failed: sys.exit("model check failed for a fixed role; nothing run")
    blocked = [j for j in jobs if j["status"] == "model_check_failed"]
    state = asyncio.run(pool(out, [j for j in jobs if j["status"] == "waiting"], a, environment(out, a)))
    keep = [j for j in prior if j["id"] in have or j["status"] in ("void", "model_check_failed")]      # voids stay in the record, never deleted
    state["jobs"] = keep + [j for j in blocked if j["id"] not in {k["id"] for k in keep}] + state["jobs"]; save_state(out, state)
    s = {}
    for j in state["jobs"]: s[j["status"]] = s.get(j["status"], 0) + 1
    print(json.dumps({"jobs": s, "spent_usd": round(cost(out), 4), "cap_usd": a.cap_usd, "stopped": state["stopped"],
                      "wall_s": round(state["ended"] - state["started"], 1)}))


if __name__ == "__main__":
    main()
