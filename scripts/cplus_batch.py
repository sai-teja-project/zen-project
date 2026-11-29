"""C+ batch runner (cplus-batch/1, 2026-11-24): situation -> Method C generation (single customer call, deterministic channel)
-> validators -> agent view -> discovery -> completion -> mutation -> judge -> export. One attempt per call; every attempt kept.
Refuses to run without the budget governor. One ledger per call folder, so costs are per trace.
Usage: ZEN_SPEND_CAP_USD=<cap> ZEN_BUDGET_LEDGER_DIRS=<dir[:dir]> cplus_batch.py <plan.yaml> <out_dir> [situations|generate|qualify|all]"""
import asyncio, hashlib, json, os, re, subprocess, sys, traceback
from dataclasses import asdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FLAGS = {"ZEN_CUSTOMER_MODE": "single", "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_JUDGE_MODE": "per_item", "ZEN_REASONING_BUDGET": "1",
         "ZEN_CACHE_LAYOUT": "1", "ZEN_AGENT_VIEW_MODE": "per_step", "ZEN_TTS_PROFILE": "1", "ZEN_CONFORMANCE": "1", "ZEN_MUTATION_MODE": "split",
         # the existing conversational layers, same settings as scripts/final_batch.py
         "ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_DEPLOYER_PROMPT": "2",
         "ZEN_ACT_MODEL": str(REPO / "registries/behaviour/dialogue_act_model_v1.json"), "ZEN_AGENT_PLAN": "1", "ZEN_REALIZE": "4",
         "ZEN_SELF_CHECK": "1", "ZEN_REALISM_CONTROL": "0"}
import yaml
_P = yaml.safe_load(Path(sys.argv[1]).read_text())
ARM = os.environ.get("ZEN_ARM", "")
from zen.simulation import profiles as _PROF
FLAGS = {**FLAGS, **_PROF.flags(_P)}          # "v1" for new plans; plans committed before v1 keep their own flags
if _PROF.profile_of(_P) == "v1" and not _P.get("arms"):
    os.environ.update({k: v for k, v in FLAGS.items()})
if _P.get("arms"):                                  # experiment plan: the frozen arm sets every flag; nothing is inherited from the shell
    if ARM not in _P["arms"]:
        sys.exit(f"plan defines arms {sorted(_P['arms'])}; set ZEN_ARM")
    FLAGS = {**FLAGS, **_P.get("common", {}), **_P["arms"][ARM]}
    stray = [k for k in os.environ if k.startswith("ZEN_") and k not in FLAGS and k not in ("ZEN_ARM", "ZEN_SPEND_CAP_USD", "ZEN_BUDGET_LEDGER_DIRS")]
    if stray:
        sys.exit(f"unplanned ZEN_ variables in the environment: {sorted(stray)}")
    os.environ.update(FLAGS)
for k, v in FLAGS.items():
    os.environ.setdefault(k, v)
from zen.providers import governor, hygiene
from zen.providers.base import make_client

PLANF, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); STEP = sys.argv[3] if len(sys.argv) > 3 else "all"
PLAN = yaml.safe_load(PLANF.read_text()); CALLS = OUT / "calls"; CALLS.mkdir(parents=True, exist_ok=True)
if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
hygiene.require_family_separation({"discovery": "gemini-3.7-flash", "judge": "gemini-3.7-flash", "mutation": "claude-sonnet-anthropic",
                                   "valid_variant_writer": "claude-sonnet-anthropic"})
PERSONAS = None
if PLAN.get("personas"):
    from zen.simulation.persona import draw as _draw
    PERSONAS = _draw(PLAN["name"], len(PLAN["calls"]), [bool(c.get("third_party_decision")) for c in PLAN["calls"]])
if PLAN.get("quotas"):
    from zen.simulation import batch_quota as _BQ
    _slots = _BQ.assign(PLAN["name"], len(PLAN["calls"])); _bad = _BQ.problems(PLAN["calls"], _slots)
    if _bad:
        sys.exit("batch plan fails its diversity quotas: " + "; ".join(_bad))
    for _p, _s in zip(PERSONAS, _slots):
        _p.update({"region": _s["region"], "agent_gender": _s["agent_gender"], "area": _s["region"]["city"], "temperament": _s["temperament"] if _s["temperament"] != "chatty" else "cooperative",
                   "speaking_style": "chatty" if _s["temperament"] == "chatty" else "terse"})
SEED = int(hashlib.sha256(PLAN["name"].encode()).hexdigest()[:8], 16)
sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()


async def situations():
    from zen.simulation.grounding_preflight import package_ready
    from zen.simulation.privacy import PrivacyGuardClient
    from zen.simulation.situation import situations_dir
    from zen.simulation.synthesis import synthesize_one

    async def one(i, c):
        rd = package_ready(c["package"])
        if not rd["ready"]:
            return {**c, "slot": i, "failed": rd["errors"]}
        cl = PrivacyGuardClient(make_client("litellm-sonnet", ledger_path=OUT / f"situations/{i}/api_ledger.jsonl", cache=False), set(), [])
        r = await synthesize_one(c["package"], "hi-IN", cl, OUT / "situation_cache", seed=SEED + 101 * i, target_sub_axes=c["targets"], persona=PERSONAS[i] if PERSONAS else None)
        if not r.get("situation") or r["problems"]:
            return {**c, "slot": i, "failed": r["problems"]}
        st = dict(r["situation"]); st["status"] = "approved"
        st["assumptions"] = list(st.get("assumptions") or []) + ["cplus-batch/1: auto-approved after validator and design checks; NOT domain-team reviewed"]
        if c.get("triggers"):
            from zen.simulation.triggers import problems as _tp
            if _tp(c["triggers"]): return {**c, "slot": i, "failed": _tp(c["triggers"])}
            st["generation_intent"] = {**st["generation_intent"], "triggers": c["triggers"]}; st["population"] = "diagnostic"
            st["id"] = st["id"] + "T"
        (situations_dir() / f"{st['id']}.yaml").write_text(yaml.safe_dump(st, allow_unicode=True, sort_keys=False))
        return {**c, "slot": i, "id": st["id"], "proposals": 1 + len(r.get("rejected_first") or [])}
    res = await asyncio.gather(*(one(i, c) for i, c in enumerate(PLAN["calls"])))
    (OUT / "situations.json").write_text(json.dumps({"engine_commit": sha, "flags": FLAGS, "plan": PLAN, "chosen": res}, ensure_ascii=False, indent=1, default=str))
    for r in res:
        print("situation", r["slot"], r["package"], r.get("id") or r.get("failed"), flush=True)


async def generate():
    import types
    from zen import orchestrator as O
    from zen.schemas.trace import Trace
    from zen.simulation import engine as E
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, customer_view, load, situations_dir
    sem = asyncio.Semaphore(3)

    async def one(c, cust):
        label = f"{c['id']}__{'F' if 'gemini' in cust else 'S'}"; d = CALLS / label; f = d / f"{c['id']}__C__a1.json"
        if f.exists():
            return
        async with sem:
            d.mkdir(parents=True, exist_ok=True); led = d / "api_ledger.jsonl"
            sit = load(situations_dir() / f"{c['id']}.yaml")
            retry = bool(PLAN.get("event_retry"))                # cached prefix: a retry pays only from the point where it differs
            mk = lambda p: make_client(p, ledger_path=led, cache=retry)
            err = None
            try:
                fb = PLAN.get("caller_fallback")
                from zen.providers.fallback import FallbackClient
                cl = {"customer": FallbackClient(mk(cust), mk(fb)) if fb else mk(cust), "agent": mk("litellm-sonnet"), "director": mk("litellm-sonnet"),
                      "verifier": mk("litellm-gemini-3.7-flash")}
                rec = await E.run_interactive(sit, "C", cl)
                miss = next((x["missing"] for x in rec.runtime_decisions if x.get("kind") == "event_schedule"), [])
                if retry and set(miss) & {"no_input", "agent_interrupted"}:
                    from zen.simulation import event_schedule as ES
                    (d / f"{c['id']}__C__first.json").write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str)); tk = ES.EARLY.set(True)
                    try:
                        rec = await E.run_interactive(sit, "C", cl)
                    finally:
                        ES.EARLY.reset(tk)
            except E.RealisationFailed as e:
                rec = e.rec; rec.status = "failed"; err = "".join(traceback.format_exception(e.__cause__))[-2500:]
            if rec.trace and rec.status == "realised":
                try:                                       # independent semantic review, same prompt as run_screening
                    t = Trace.model_validate(rec.trace)
                    cv = types.SimpleNamespace(customer=customer_view(sit), environment=sit.channel, business={"legitimate_outcomes": sit.legitimate_outcomes}, target_variants=[])
                    stub = types.SimpleNamespace(exp=PLAN["name"], batch=0, log=lambda *a, **k: None)
                    rv = PrivacyGuardClient(mk("litellm-gemini-3.7-flash"), allowed_from(build(sit).initial_state) | set(sit.synthetic_identifiers), rec.privacy_log, rec.payloads)
                    rec.validation["semantic_review"] = (await O._logic([t], {t.provenance.config_id: cv}, rv, stub)).get(t.trace_id, {"note": "no verdict"})
                except Exception as e:  # noqa: BLE001
                    rec.validation["semantic_review"] = {"error": f"{type(e).__name__}: {e}"[:300]}
            rec.notes.append(f"arm {ARM or '-'}; cplus-batch/1; customer {cust}; agent litellm-sonnet; code_commit {sha}; plan {PLAN['name']}")
            f.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
            if err:
                (d / "ERROR.txt").write_text(err)
            print("call", label, c["package"], rec.status, rec.ended_by, (rec.validation or {}).get("errors"), (err or "").strip().splitlines()[-1:][0][:160] if err else "", flush=True)
    os.environ["ZEN_SIM_RUN_ID"] = PLAN["name"]
    ch = [c for c in json.loads((OUT / "situations.json").read_text())["chosen"] if c.get("id")]
    # the run id enters trace ids, so each customer model gets its own pass (the pair must not share a trace id)
    for cust in sorted({x for c in ch for x in c["customers"]}):
        os.environ["ZEN_SIM_RUN_ID"] = f"{PLAN['name']}|{cust}"
        await asyncio.gather(*(one(c, cust) for c in ch if cust in c["customers"]))


def qualify():
    procs = []
    for d in sorted(CALLS.iterdir()):
        f = next(d.glob("*__C__a1.json"), None)
        if f is None or (d / "downstream/DOWNSTREAM_SUMMARY.json").exists():
            continue
        procs.append((d.name, subprocess.Popen([sys.executable, str(REPO / "scripts/measure_downstream.py"), str(d / "downstream"), str(f)], cwd=REPO,
                                               env=os.environ, stdout=open(d / "downstream.log", "w"), stderr=subprocess.STDOUT)))
        while sum(p.poll() is None for _, p in procs) >= 4:
            procs[[p.poll() is None for _, p in procs].index(True)][1].wait()
    for n, p in procs:
        p.wait(); print("qualify", n, "exit", p.returncode, flush=True)


if STEP in ("situations", "all") and not (OUT / "situations.json").exists():
    asyncio.run(situations())
if STEP in ("generate", "all"):
    asyncio.run(generate())
if STEP in ("qualify", "all"):
    qualify()
print("SPENT", round(governor.spent(), 4), "of", os.environ["ZEN_SPEND_CAP_USD"], "DONE", flush=True)
