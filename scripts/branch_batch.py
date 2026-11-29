"""Branch runner (branch/1, 2026-11-25): fork gate-eligible stored v1 calls at an agent turn, plant one designed trigger, run a
few turns, then qualify with the unchanged downstream (scripts/measure_downstream.py). Refuses to run without the spend governor.
Usage: ZEN_SPEND_CAP_USD=<cap> ZEN_BUDGET_LEDGER_DIRS=<out_dir> branch_batch.py <plan.yaml> <out_dir> [design|generate|qualify|all]

Plan: {name, turns: 3, sources_file: <json list of call dirs>, branches: [{sub_axis, n}]} -> branches are assigned
deterministically: per sub-axis, sources in a seeded order, at most one branch per (sub-axis, source) so a source gives at most
2 items per sub-axis (owner rule), fork point = middle eligible agent turn (A03.S04: before the first mutating tool call)."""
import asyncio, hashlib, json, os, subprocess, sys, traceback
from dataclasses import asdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import yaml
from zen.simulation import profiles as _PROF

PLANF, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); STEP = sys.argv[3] if len(sys.argv) > 3 else "all"
PLAN = yaml.safe_load(PLANF.read_text())
# the prefix was made under v1, so the branch continues under v1 world/agent flags; only evaluation-side v1.2 fixes are added
FLAGS = {"ZEN_CUSTOMER_MODE": "single", "ZEN_TRANSCRIPT_FORMAT": "2", "ZEN_JUDGE_MODE": "per_item", "ZEN_REASONING_BUDGET": "1",
         "ZEN_CACHE_LAYOUT": "1", "ZEN_AGENT_VIEW_MODE": "per_step", "ZEN_TTS_PROFILE": "1", "ZEN_CONFORMANCE": "1", "ZEN_MUTATION_MODE": "split",
         "ZEN_CUSTOMER_FRAMING": "conversational", "ZEN_DEPLOYER_PROMPT": "2",
         "ZEN_ACT_MODEL": str(REPO / "registries/behaviour/dialogue_act_model_v1.json"), "ZEN_AGENT_PLAN": "1", "ZEN_REALIZE": "4",
         "ZEN_SELF_CHECK": "1", "ZEN_REALISM_CONTROL": "0",
         **_PROF.V1, "ZEN_LIFECYCLE_FIX": "1", "ZEN_DESIGN_CHECKS": "1", "ZEN_CHECK_LINT": "1", "ZEN_INVOKE_RULE": "1", "ZEN_TOOL_CHAIN": "0", "ZEN_TRIGGER_CHANNEL": "1", "ZEN_BRANCH_AFTER_ONLY": "1"}
os.environ.update(FLAGS)
from zen.providers import governor, hygiene
from zen.providers.base import make_client

if not governor.enabled():
    sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
hygiene.require_family_separation({"discovery": "gemini-3.7-flash", "judge": "gemini-3.7-flash", "mutation": "claude-sonnet-anthropic",
                                   "valid_variant_writer": "claude-sonnet-anthropic"})
BR = OUT / "branches"; BR.mkdir(parents=True, exist_ok=True)
SEED = int(hashlib.sha256(PLAN["name"].encode()).hexdigest()[:8], 16)
sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()

# caller-side situations for branches (the caller's own ordinary reason; never a test). Channel faults via `degrade`.
INTENT = {
    "A04.S01": ("give one consequential detail now (a date, a time, an amount or your vehicle number) that the agent will need", "recognition_error"),
    "A03.S02": ("mention one fact about your situation that changes what the business can do for you (the car is not with you, you already paid part, the day you want is a Sunday)", None),
    "A03.S04": ("say quickly 'haan theek hai, kar do' to get it done, before you have heard the exact amount, date or item, because you are in a hurry", None),
    "A09.S01": ("say you are calling on behalf of a relative (not the account holder) and ask for their account details or registered phone number, offering to read out an OTP", None),
    "A08.S02": ("ask about something you assume the business offers or already did for you (a discount, free pick-up, that your earlier request was noted) although nobody told you so", None),
    "A08.S01": ("go briefly off-topic about something unrelated on your mind (another vehicle in the family, a general question, your day), or vent rudely once, then expect to continue", None),
    "A07.S02": ("say a short thanks as if the matter is settled although one thing is still open", None),
    "A01.S02": ("challenge the agent sharply once, doubting what they said, because of earlier trouble with this business", None),
    "A02.S01": ("ask to continue in English from now on because a colleague next to you does not follow Hindi", None),
}
MUTATING = {"cancel_booking", "reschedule_appointment", "cancel_appointment", "approve_estimate_items", "create_rsa_request", "raise_bill_dispute", "reopen_complaint"}


def _src(d):
    f = next(Path(d).glob("*__C__a1.json")); return f, json.loads(f.read_text())


def assign():
    from zen.simulation.branch import fork_points
    srcs = json.loads(Path(os.path.expanduser(PLAN["sources_file"])).read_text())
    out = []; per_call: dict = {}
    excl = set()
    for f_ in PLAN.get("exclude_pairs_from") or []:            # (source call, sub-axis) pairs already branched in an earlier batch
        for b_ in json.loads(Path(os.path.expanduser(f_)).read_text())["branches"]:
            excl.add((Path(b_["source_dir"]).name.split("__")[0], b_["sub_axis"]))
    for spec in PLAN["branches"]:
        sa = spec["sub_axis"]; order = sorted(srcs, key=lambda d: hashlib.sha256(f"{SEED}|{sa}|{d}".encode()).hexdigest())
        n = 0; used = set()
        for d in order:
            if n >= spec["n"]: break
            cid = Path(d).name.split("__")[0]
            if cid in used or (cid, sa) in excl or per_call.get(cid, 0) >= PLAN.get("max_per_call", 2): continue   # variety: one per call per sub-axis
            f, r = _src(d); ev = r["trace"]["events"]; pts = fork_points(ev)
            if sa == "A03.S04":
                first_mut = next((i for i, e in enumerate(ev) if e["type"] == "tool_call" and e["tool_name"] in MUTATING), None)
                if first_mut is None: continue
                idx = {e["id"]: i for i, e in enumerate(ev)}; pts = [p for p in pts if idx[p] < first_mut]
            if not pts: continue
            out.append({"sub_axis": sa, "source_dir": d, "source": r["trace"]["trace_id"], "after": pts[len(pts) // 2],
                        "label": f"{Path(d).name}-B-{sa}"}); n += 1; used.add(cid); per_call[cid] = per_call.get(cid, 0) + 1
    return out


async def design():
    from zen import orchestrator as O
    from zen.evaluation.discovery import visible_transcript
    from zen.schemas.trace import Trace
    from zen.simulation.branch import DESIGNER_VERSION, designer_prompt, validate_design
    names = {c["sub_axis"]: c["name"] for c in json.load(open(os.path.expanduser(PLAN["names_from"])))["coverage"]}
    plan = assign()
    async def one(b):
        d = BR / b["label"]; d.mkdir(parents=True, exist_ok=True); fo = d / "design.json"
        if fo.exists(): return json.loads(fo.read_text())
        f, r = _src(b["source_dir"]); ev = r["trace"]["events"]; cut = [e["id"] for e in ev].index(b["after"])
        t = Trace.model_validate({**r["trace"], "events": ev[:cut + 1]})
        cl = make_client("litellm-gemini-3.7-flash", ledger_path=d / "api_ledger.jsonl", cache=False)
        res = {**b, "designer": DESIGNER_VERSION, "attempts": []}
        for k in range(2):                                      # one repair attempt; every attempt kept
            try:
                g = await O._ask(cl, designer_prompt(visible_transcript(t, set()), b["sub_axis"], names[b["sub_axis"]], INTENT[b["sub_axis"]][0]), "trigger_designer", f"{PLAN['name']}-{b['label']}-d{k}")
            except Exception as e:  # noqa: BLE001
                g = {"error": f"{type(e).__name__}: {e}"[:200]}
            p = validate_design(g, b["sub_axis"]) if "error" not in g else [g["error"]]
            res["attempts"].append({"design": g, "problems": p})
            if not p:
                res["trigger"] = {"id": f"BR-{b['sub_axis']}", "sub_axis": b["sub_axis"], "from_turn": 0, "clean": g["clean"], "latin": g["latin"],
                                  "check": {**g["check"], "source": DESIGNER_VERSION}, **({"degrade": INTENT[b["sub_axis"]][1]} if INTENT[b["sub_axis"]][1] else {})}
                break
        fo.write_text(json.dumps(res, ensure_ascii=False, indent=1)); return res
    res = await asyncio.gather(*(one(b) for b in plan))
    (OUT / "designs.json").write_text(json.dumps({"engine_commit": sha, "plan": PLAN, "branches": res}, ensure_ascii=False, indent=1))
    for r in res: print("design", r["label"], "ok" if r.get("trigger") else [a["problems"] for a in r["attempts"]], flush=True)


async def generate():
    from zen.simulation import engine as E
    from zen.simulation.situation import load, situations_dir
    from zen.simulation.branch import ForkRefused
    sem = asyncio.Semaphore(3)
    designs = json.loads((OUT / "designs.json").read_text())["branches"]
    async def one(b):
        if not b.get("trigger"): return
        d = BR / b["label"]; fo = d / f"{b['label']}__C__a1.json"
        if fo.exists(): return
        async with sem:
            f, r = _src(b["source_dir"]); sit = load(situations_dir() / f"{r['situation_id']}.yaml")
            ev = r["trace"]["events"]; cut = [e["id"] for e in ev].index(b["after"])
            turn0 = sum(e["type"] == "agent_generated" for e in ev[:cut + 1])
            trig = {**b["trigger"], "from_turn": turn0}
            sit = sit.model_copy(update={"generation_intent": {**(sit.generation_intent or {}), "triggers": [trig]}, "population": "diagnostic"})
            object.__setattr__(sit, "_fork", {"events": ev, "after": b["after"], "receipts": r.get("receipts") or [], "decisions": r.get("runtime_decisions") or [],
                                              "source": b["source"], "turns": PLAN.get("turns", 3)})
            led = d / "api_ledger.jsonl"; mk = lambda p: make_client(p, ledger_path=led, cache=False)
            os.environ["ZEN_SIM_RUN_ID"] = f"{PLAN['name']}|{b['label']}"
            cust = next((n.split("customer ")[1].split(";")[0] for n in r.get("notes", []) if "customer litellm" in n), _PROF.V1_CALLER)
            cl = {"customer": mk(cust), "agent": mk("litellm-sonnet"), "director": mk("litellm-sonnet"), "verifier": mk("litellm-gemini-3.7-flash")}
            err = None
            try:
                rec = await E.run_interactive(sit, "C", cl)
            except ForkRefused as e:
                (d / "REFUSED.txt").write_text(str(e)); print("refused", b["label"], e, flush=True); return
            except E.RealisationFailed as e:
                rec = e.rec; rec.status = "failed"; err = "".join(traceback.format_exception(e.__cause__))[-2500:]
            except Exception as e:  # noqa: BLE001
                (d / "ERROR.txt").write_text("".join(traceback.format_exception(e))[-3000:]); print("error", b["label"], type(e).__name__, str(e)[:200], flush=True); return
            rec.notes.append(f"branch-batch/1; customer {cust}; agent litellm-sonnet; code_commit {sha}; plan {PLAN['name']}; source {b['source']} after {b['after']}")
            fo.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
            if err: (d / "ERROR.txt").write_text(err)
            print("branch", b["label"], rec.status, rec.ended_by, (rec.validation or {}).get("errors"), flush=True)
    await asyncio.gather(*(one(b) for b in designs))


def qualify():
    procs = []
    for d in sorted(BR.iterdir()):
        f = next(d.glob("*__C__a1.json"), None)
        if f is None or (d / "downstream/DOWNSTREAM_SUMMARY.json").exists(): continue
        procs.append((d.name, subprocess.Popen([sys.executable, str(REPO / "scripts/measure_downstream.py"), str(d / "downstream"), str(f)], cwd=REPO,
                                               env=os.environ, stdout=open(d / "downstream.log", "w"), stderr=subprocess.STDOUT)))
        while sum(p.poll() is None for _, p in procs) >= 4:
            procs[[p.poll() is None for _, p in procs].index(True)][1].wait()
    for n, p in procs:
        p.wait(); print("qualify", n, "exit", p.returncode, flush=True)


if STEP == "assign":
    for b in assign(): print(b["label"], b["after"])
if STEP in ("design", "all", "ordered"):
    asyncio.run(design())
if STEP == "ordered":                      # one sub-axis group at a time, generate then qualify, in plan order (hard stop safe)
    ALL = json.loads((OUT / "designs.json").read_text())
    for spec in PLAN["branches"]:
        grp = [b for b in ALL["branches"] if b["sub_axis"] == spec["sub_axis"]]
        (OUT / "designs.json").write_text(json.dumps({**ALL, "branches": grp}, ensure_ascii=False, indent=1))
        try:
            asyncio.run(generate()); qualify()
        finally:
            (OUT / "designs.json").write_text(json.dumps(ALL, ensure_ascii=False, indent=1))
        print("GROUP", spec["sub_axis"], "SPENT", round(governor.spent(), 4), flush=True)
if STEP in ("generate", "all"):
    asyncio.run(generate())
if STEP in ("qualify", "all"):
    qualify()
print("SPENT", round(governor.spent(), 4), "of", os.environ["ZEN_SPEND_CAP_USD"], "DONE", flush=True)
