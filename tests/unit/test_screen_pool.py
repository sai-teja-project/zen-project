"""Screening pool KATs (owner parallel generation, 2026-12-01): budget race, in-flight reserve, id collisions, retries, ledger integrity,
serial = parallel under mocks, shared model-check and drift reuse refusals, screening-only thinking settings. No network."""
import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace as N

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import screen_stage1 as S  # noqa: E402
import screen_watch as W  # noqa: E402

@pytest.fixture(autouse=True)
def _restore_environment():
    """scripts/v2_run.py rewrites os.environ when imported (profile flags): restore it so no later test sees the leak (it broke the opening-gate and
    fixture-domain tests when this file ran first; same cause as the 20 failures noted in amendment 17)."""
    import os
    saved = dict(os.environ); yield; os.environ.clear(); os.environ.update(saved)


PLANS = [{"plan_id": f"P2601-{i:03d}", "language": "hi-IN" if i % 2 else "ta-IN", "persona": {}} for i in range(12)]


@pytest.fixture
def source(tmp_path):
    f = tmp_path / "plans.json"; f.write_text(json.dumps(PLANS)); return f


def args(**kw):
    return argparse.Namespace(**{"cap_usd": 12.0, "concurrency": 4, "reserve_usd": 1.0, "backoff_s": 0.0, "mock": True, **kw})


def test_plans_take_a_new_seed_and_skip_duplicate_worlds(source):
    ps = S.plans_for(1, source)
    assert [p["plan_id"] for p in ps] == ["P2602-001", "P2602-003"] and ps[0]["source_plan"] == "P2601-001" and ps[0]["persona"]
    assert S.plans_for(1, source) == ps                                  # same seed, same plans
    for a, b in S.DUPLICATE_WORLDS:
        assert not any(a in v and b in v for v in S.PHASE_PLANS.values())


def test_grid_fits_the_cap_and_every_setting_changes_one_factor(source):
    jobs = S.jobs_for(1, None, source)
    assert sum(j["est_usd"] for j in jobs) + S.JUDGE_RESERVE <= 12.0
    assert len({j["id"] for j in jobs}) == len(jobs)
    for _, factor, swap, _ in S.SETTINGS:
        assert len(swap) <= 1 or factor == "combo"          # a combo is labelled as one and changes several roles on purpose


def test_cap_above_owner_limit_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(tmp_path), "--cap-usd", "13", "--mock"])
    with pytest.raises(SystemExit, match="\\$12"):
        S.main()


def _spender(usd, fail_first=()):
    async def runner(out, job, a, env):
        name = job["id"] + (f"__r{job['attempt'] + 1}" if job["attempt"] else "")
        d = out / "jobs" / name; d.mkdir(parents=True, exist_ok=False); job["dir"] = name
        await asyncio.sleep(0.01)
        (d / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": usd}) + "\n")
        job["status"], job["result"] = ("infra", {"why": "429"}) if job["id"] in fail_first and not job["attempt"] else ("completed", {"spotless_candidate": True, "gates": []})
        job["cost_usd"] = usd
    return runner


def test_pool_never_starts_a_job_that_could_pass_the_cap(tmp_path, source):
    jobs = S.jobs_for(1, None, source)
    for j in jobs: j["est_usd"] = 1.0
    st = asyncio.run(S.pool(tmp_path, jobs, args(cap_usd=5.0, reserve_usd=1.0), {}, runner=_spender(1.0)))
    ran = [j for j in st["jobs"] if j["status"] == "completed"]
    assert len(ran) == 4 and S.cost(tmp_path) == 4.0 and st["stopped"]["rule"] == "projection over the cap"
    assert all(j["status"] == "not_started" for j in st["jobs"] if j not in ran)
    assert json.loads((tmp_path / "pool_state.json").read_text())["stopped"]


def test_running_jobs_count_against_the_cap_before_they_spend(tmp_path, source):
    started = []

    async def slow(out, job, a, env):
        job["dir"] = job["id"]; started.append(job["id"]); await asyncio.sleep(0.2); job.update(status="completed", result={}, cost_usd=0.0)
    jobs = S.jobs_for(1, None, source)
    for j in jobs: j["est_usd"] = 1.0
    st = asyncio.run(S.pool(tmp_path, jobs, args(cap_usd=3.5, reserve_usd=1.0, concurrency=8), {}, runner=slow))
    assert len(started) == 2 and st["stopped"]["running_rest_usd"] == 2.0


def test_infrastructure_failure_is_retried_once_with_a_new_id_and_kept(tmp_path, source):
    jobs = S.jobs_for(1, ["baseline"], source)
    st = asyncio.run(S.pool(tmp_path, jobs, args(), {}, runner=_spender(0.1, fail_first={jobs[0]["id"]})))
    first, retry = [j for j in st["jobs"] if j["id"] == jobs[0]["id"]]
    assert (first["status"], retry["status"], retry["attempt"]) == ("infra", "completed", 1) and first["dir"] != retry["dir"]


def test_classify_separates_provider_failures(tmp_path):
    (tmp_path / "ledger.json").write_text(json.dumps({"rejected": [{"reasons": ["ProviderError: HTTP 429"]}]}))
    assert S.classify(tmp_path, 0)[0] == "infra"
    (tmp_path / "ledger.json").write_text(json.dumps({"rejected": [{"reasons": ["KeyError: x"]}]}))
    assert S.classify(tmp_path, 1)[0] == "engine_failed"


def test_budget_reservations_hold_across_processes(tmp_path):
    code = ("import os,sys,time\nfrom zen.providers import governor as G\n"
            "r=G.Reservation(1.0)\nok=r.acquire()\nprint(int(ok),flush=True)\ntime.sleep(1.5)\n")
    env = {"PYTHONPATH": str(ROOT / "src"), "ZEN_SPEND_CAP_USD": "3.5", "ZEN_BUDGET_LEDGER_DIRS": str(tmp_path), "PATH": "/usr/bin:/bin"}
    ps = [subprocess.Popen([sys.executable, "-c", code], env=env, stdout=subprocess.PIPE, text=True) for _ in range(8)]
    got = sum(int(p.communicate(timeout=60)[0].strip() or 0) for p in ps)
    assert got == 3


def test_reused_drift_check_must_be_a_pass_of_the_same_version(tmp_path):
    import v2_run as R
    f = tmp_path / "d.json"; f.write_text(json.dumps({"version": "adjudicate/1", "pass": True, "spend_usd": 1.3, "recall": 1.0}))
    d = R.reused_drift(str(f), "adjudicate/1"); assert d["spend_usd"] == 0.0 and d["reused_from"] == str(f)
    for bad in ({"version": "adjudicate/0", "pass": True}, {"version": "adjudicate/1", "pass": False}):
        f.write_text(json.dumps(bad))
        with pytest.raises(SystemExit): R.reused_drift(str(f), "adjudicate/1")


def test_reused_model_check_still_refuses_an_unprobed_profile(tmp_path):
    import v2_run as R
    from zen.providers.canary import require
    f = tmp_path / "c.json"; f.write_text(json.dumps({"aliases": [{"alias": "engine-claude-opus", "passed": True, "served_family": "anthropic"}]}))
    with pytest.raises(SystemExit): require(R.reused_canary(str(f)), {"caller": "screen-lite-low"})


def test_one_factor_overrides_come_from_the_environment(monkeypatch):
    import v2_run as R
    monkeypatch.delenv("ZEN_CALLER_PROFILE", raising=False); monkeypatch.delenv("ZEN_AGENT_PROFILE", raising=False)
    assert R.gold_profiles() == {"caller": "engine-claude-opus", "agent": "vertex-gemini-4-neon"}
    monkeypatch.setenv("ZEN_CALLER_PROFILE", "screen-sonnet-low")
    assert R.gold_profiles() == {"caller": "screen-sonnet-low", "agent": "vertex-gemini-4-neon"}


def _req(stage, msgs):
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    return LLMRequest(system="s", messages=[Message(role=r, content=c) for r, c in msgs], stage=stage)


def test_thinking_levels_minimal_is_opt_in_and_dynamic_follows_the_rule():
    from zen.providers.adapters import vertex_level
    from zen.providers.base import ProviderError
    with pytest.raises(ProviderError): vertex_level({"thinking_level": "MINIMAL"}, _req("v3_agent", [("user", "हाँ")]))
    assert vertex_level({"thinking_level": "MINIMAL", "allow_minimal": True}, _req("v3_agent", [("user", "हाँ")])) == "MINIMAL"
    dyn = {"thinking_level": "LOW", "thinking_dynamic": True}
    assert vertex_level(dyn, _req("v3_agent", [("user", "हाँ ठीक है")])) == "LOW"
    for msgs in ([("user", "इसे cancel कर दीजिए")], [("user", "मेरा नंबर 4521")], [("user", "x"), ("tool", "{}")]):
        assert vertex_level(dyn, _req("v3_agent", msgs)) == "HIGH"
    assert vertex_level(dyn, _req("canary", [("user", "cancel")])) == "LOW"


def test_screening_profiles_load_and_the_tightener_is_never_swapped():
    from zen.providers.base import load_profiles
    P = load_profiles()
    for _, _, swap, _ in S.SETTINGS:
        for p in swap.values(): assert p in P
    assert 'make_client("vertex-gemini-4-neon", ledger_path=L, cache=False)} if gold' in (ROOT / "scripts/v2_run.py").read_text()


def test_status_page_has_no_call_text(tmp_path):
    d = tmp_path / "jobs" / "a"; (d / "live").mkdir(parents=True)
    (d / "live/events.jsonl").write_text('{"type": "caller_said", "payload": {"text": "SECRETLINE"}}\n')
    (tmp_path / "pool_state.json").write_text(json.dumps({"cap_usd": 12, "stopped": None, "jobs": [
        {"setting": "baseline", "plan": {"plan_id": "P2602-001", "language": "hi-IN"}, "status": "running", "dir": "a", "attempt": 0}]}))
    h = W.render(tmp_path, refresh=5)
    assert "SECRETLINE" not in h and "1 / 0" in h and "baseline" in h and "<script" not in h


def _mock_run(tmp_path, name, concurrency):
    out = tmp_path / name
    subprocess.run([sys.executable, str(ROOT / "scripts/screen_stage1.py"), "--out", str(out), "--mock", "--settings", "baseline", "--concurrency", str(concurrency)],
                   check=True, capture_output=True, timeout=500, env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin", "HOME": str(Path.home())})
    got = {}
    for f in sorted(out.glob("jobs/*/calls/*.json")):
        d = json.loads(f.read_text())
        got[d["plan"]["plan_id"]] = ([(e.get("type"), e.get("raw_text") or e.get("text") or e.get("tool_name")) for e in d["trace"]["events"]], sorted(d["gates"]))
    ids = [json.loads(l).get("ref") for f in out.glob("jobs/*/api_ledger.jsonl") for l in f.read_text().splitlines()]
    return got, ids


@pytest.mark.skipif(not (Path.home() / "zen_experiments/gold-t5/plans.json").exists(), reason="stored GOLD-T5 plans not present")
def test_parallel_run_equals_serial_run_with_mocks(tmp_path):
    serial, ids1 = _mock_run(tmp_path, "serial", 1)
    parallel, ids2 = _mock_run(tmp_path, "parallel", 2)
    assert len(serial) == 2 and serial == parallel and sorted(filter(None, ids1)) == sorted(filter(None, ids2))


def test_model_check_runs_in_batches_and_probes_tools_for_agents_only(tmp_path, source, monkeypatch):
    import zen.providers.canary as C
    seen = []

    async def fake(profiles, out, tool_probes=None):
        seen.append((list(profiles), list(tool_probes or []))); out.mkdir(parents=True)
        return {"aliases": [{"alias": p, "passed": True} for p in profiles], "spend_usd": 0.01}
    monkeypatch.setattr(C, "run", fake)
    jobs = S.jobs_for(1, None, source)
    f = asyncio.run(S.model_check(tmp_path, args(), jobs))
    probed = [p for c, _ in seen for p in c]
    assert all(len(c) <= S.CHECK_BATCH for c, _ in seen) and len(probed) == len(set(probed))
    assert {j["roles"][r] for j in jobs for r in ("caller", "agent")} <= set(probed) == {r["alias"] for r in json.loads(f.read_text())["aliases"]}
    assert {t for _, ts in seen for t in ts} == {j["roles"]["agent"] for j in jobs}


def test_gptoss_screening_route_is_openai_family_and_refuses_a_swapped_model(monkeypatch):
    from zen.providers import adapters as AD
    from zen.providers.base import make_provider
    from zen.providers.canary import served_family
    served = {"model": "openai/gpt-oss-120b-maas"}

    async def post(url, headers, body, timeout):
        assert url.startswith("https://us-central1-aiplatform.googleapis.com/") and body["reasoning_effort"] == "low"
        return {"model": served["model"], "choices": [{"message": {"content": "हाँ"}}], "usage": {"prompt_tokens": 10, "completion_tokens": 3}}
    monkeypatch.setattr(AD, "_post", post); monkeypatch.setattr(AD.VertexProvider, "_token", lambda self: "t")
    p = make_provider("screen-gptoss-low")
    r = asyncio.run(p._call(_req("v3_caller", [("user", "x")])))
    ident = p.check_identity(r.raw)
    assert ident["verified_routing"] and served_family(ident, r.model) == "openai"
    served["model"] = "gemini-3.8-flash"
    bad = p.check_identity(asyncio.run(p._call(_req("v3_caller", [("user", "x")]))).raw)
    assert bad["verified_routing"] is False and "routing_mismatch" in bad


# ---- void calls (screening 2026-12-01): a pipeline defect is kept in the record and counted for and against no model ------------------------------
def _call_dir(tmp, name, gates, issues):
    d = tmp / "jobs" / name / "calls"; d.mkdir(parents=True)
    (d / "c.json").write_text(json.dumps({"gates": gates, "validation": {"issues": issues}}))
    return tmp / "jobs" / name


PICKUP_ISSUE = {"code": "opening_order", "message": "outbound: first callee turn E2 is not a pickup line (<= 4 words: hello / haan ji / kaun)"}


def test_an_opening_failure_on_a_pickup_line_is_void_not_a_model_failure(tmp_path):
    assert S.classify(_call_dir(tmp_path, "a", {"opening": ["opening_order"]}, [PICKUP_ISSUE]), 0)[0] == "void"
    assert S.classify(_call_dir(tmp_path, "b", {"opening": ["opening_order"]}, [{"code": "opening_order", "message": "outbound: the agent spoke (E1) before the callee picked up"}]), 0)[0] == "completed"
    assert S.classify(_call_dir(tmp_path, "c", {"ending": ["x"]}, []), 0)[0] == "completed"                 # a model failure stays a model failure
    st, res = S.classify(_call_dir(tmp_path, "d", {}, []), 0); assert st == "completed" and res["spotless_candidate"]


def test_the_report_keeps_voids_apart_from_every_setting(tmp_path):
    import screen_report as R
    d = _call_dir(tmp_path, "baseline__P2602-003", {"opening": ["opening_order"]}, [PICKUP_ISSUE])
    (d / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 0.17, "stage": "v3_caller", "profile": "engine-claude-opus"}) + "\n")
    job = {"id": "baseline__P2602-003", "setting": "baseline", "factor": "-", "roles": {}, "plan": {"plan_id": "P2602-003", "language": "ta-IN"}, "status": "void",
           "dir": d.name, "result": {"why": "pipeline defect", "detail": "x"}}
    drop = {"id": "agent-neon-minimal__P2602-003", "setting": "agent-neon-minimal", "factor": "agent", "roles": {}, "plan": {"plan_id": "P2602-003", "language": "ta-IN"}, "status": "model_check_failed"}
    (tmp_path / "pool_state.json").write_text(json.dumps({"cap_usd": 12, "stopped": None, "jobs": [job, drop], "started": 0, "ended": 1}))
    r = R.report(tmp_path)
    assert r["settings"] == {} and r["void"][0]["usd"] == 0.17 and r["void_usd"] == 0.17 and "agent-neon-minimal" in r["dropped"]
    md = R.markdown(r)
    assert "Void calls" in md and "baseline__P2602-003" in md and "THINKING_LEVEL_MINIMAL" in md


def test_unsupported_thinking_off_settings_are_dropped_and_listed():
    ids = {s[0] for s in S.SETTINGS}
    assert not ({"agent-neon-minimal", "caller-flash-minimal"} & ids) and set(S.DROPPED) == {"agent-neon-minimal", "caller-flash-minimal"}


def test_a_void_job_is_rerun_and_stays_in_the_record(tmp_path):
    base = [sys.executable, str(ROOT / "scripts/screen_stage1.py"), "--out", str(tmp_path), "--mock", "--settings", "baseline", "--concurrency", "2"]
    env = {"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin", "HOME": str(Path.home())}
    subprocess.run(base, check=True, capture_output=True, timeout=500, env=env)
    st = json.loads((tmp_path / "pool_state.json").read_text()); first = st["jobs"][0]["id"]
    for j in st["jobs"]:
        if j["id"] == first: j["status"] = "void"; j["result"] = {"why": "pipeline defect"}
    (tmp_path / "pool_state.json").write_text(json.dumps(st))
    subprocess.run(base, check=True, capture_output=True, timeout=500, env=env)
    jobs = json.loads((tmp_path / "pool_state.json").read_text())["jobs"]
    mine = [j for j in jobs if j["id"] == first]
    assert sorted(j["status"] for j in mine) == ["completed", "void"] and len({j["dir"] for j in mine}) == 2
    assert len([j for j in jobs if j["status"] == "completed"]) == 2          # the other plan was not re-run


def test_combo_pairs_hydrogen_with_sonnet_and_moves_the_audit_off_the_agents_family(source):
    from zen.providers.canary import require
    combo = S.jobs_for(1, ["combo-hydrogen-caller-sonnet-agent"], source)
    assert len(combo) == 2 and combo[0]["factor"] == "combo"
    r = combo[0]["roles"]
    assert (r["caller"], r["agent"], r["audit"]) == ("vertex-gemini-4-hydrogen", "litellm-sonnet", "vertex-gemini-3.8-flash")
    fam = {"vertex-gemini-4-hydrogen": "google", "litellm-sonnet": "anthropic", "vertex-gemini-3.8-flash": "google", "engine-claude-opus": "anthropic", "vertex-gemini-4-neon": "google"}
    res = {"aliases": [{"alias": a, "passed": True, "served_family": f, "expected_family": f} for a, f in fam.items()]}
    require(res, {"planner": "litellm-sonnet", "caller": r["caller"], "agent": r["agent"], "audit0": r["audit"]})
    with pytest.raises(SystemExit, match="agent's family"):
        require(res, {"planner": "litellm-sonnet", "caller": r["caller"], "agent": r["agent"], "audit0": "engine-claude-opus"})


def test_a_pool_inside_another_pools_folder_shares_its_budget(tmp_path):
    (tmp_path / "jobs" / "a").mkdir(parents=True); (tmp_path / "jobs" / "a" / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 3.0}) + "\n")
    sub = tmp_path / "combo"; sub.mkdir()
    assert S.cost(tmp_path) == 3.0 and S.cost(tmp_path) >= S.cost(sub)


def _job(root, name, lang, usd, audited, cap_hit):
    d = root / "jobs" / name; (d / "calls").mkdir(parents=True)
    rows = [{"cost_usd": usd - 0.02, "stage": "v3_agent", "ref": "x"}] + ([{"cost_usd": 0.02, "stage": "audit_gate", "ref": "a"}] if audited else [])
    (d / "api_ledger.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    ev = [{"type": "agent_generated"}, {"type": "customer_speech"}] * 5
    (d / "calls" / "c.json").write_text(json.dumps({"side": {"audit_runs": [1] if audited else []}, "plan": {"language": lang},
                                                    "trace": {"events": ev, "provenance": {"notes": ["ended_by turn_cap"] if cap_hit else ["ended_by agent"]}}}))


def test_rerun_price_adds_the_missing_audit_and_the_extra_turns_and_never_drops_the_baseline(tmp_path):
    import screen_price as P
    _job(tmp_path, "baseline__P2602-001", "hi-IN", 0.30, audited=False, cap_hit=True); _job(tmp_path, "baseline__P2602-003", "ta-IN", 0.30, audited=True, cap_hit=False)
    for i, s in enumerate(["a", "b", "c", "d"]):
        for lang, pid in (("hi-IN", "001"), ("ta-IN", "003")): _job(tmp_path, f"{s}__P2602-{pid}", lang, 0.10 + 0.05 * i, audited=True, cap_hit=False)
    r = P.price(tmp_path, 12.0)
    assert r["assumptions"]["audit_mean_usd_per_audited_call"] == 0.02
    assert round(r["per_call_usd"]["baseline/hi-IN"], 3) == round(0.28 + 0.02 + 3 * 0.28 / 10, 3)          # the job spent 0.28 with no audit; + the mean audit + 3 extra turns at its own per-turn cost
    assert "baseline" not in r["options"][1]["option"] and r["options"][0]["calls"] == 10
    assert all(o["total_usd"] >= o["fixed_usd"] for o in r["options"]) and r["remaining_usd"] == round(12.0 - r["spent_so_far_usd"], 3)
