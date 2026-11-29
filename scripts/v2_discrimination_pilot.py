"""v2 discrimination pilot (owner, 2026-11-27).
Phase 1 (free, ZEN_NO_SPEND=1): `build <out_dir> <run_dir>:<rescore>[:excluded ids] ...` builds checkpoints for designed items in ACCEPTED calls:
  every validated-tier item, plus a spread over the other in-scope sub-axes up to 60 items. The world of each call is the stored
  situation with the trace's own initial state and agent prompt (what the call was generated with).
Phase 2 (paid): `run <out_dir> --run-id ID --budget-usd 3` executes each candidate on every item and judges with Gemini Flash
  (thinking off). Items are run item-by-item across all models, so a cap stop leaves the same items for every model.
Outputs (aggregates + per-item verdicts, no conversation text): items.jsonl, verdicts.jsonl, REPORT.json."""
import os
import sys

if len(sys.argv) > 1 and sys.argv[1] == "build":
    os.environ["ZEN_NO_SPEND"] = "1"
import asyncio
import collections
import yaml
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.simulation.opening import PROFILE_ENV  # noqa: E402
os.environ.update({"ZEN_PROFILE": "zen-v2-single", **PROFILE_ENV})

CANDIDATES = [x for x in os.environ.get("ZEN_DISC_CANDIDATES", "").split(",") if x] or ["candidate-claude-opus", "litellm-sonnet", "litellm-deepseek-v4.1-flash-customer"]   # the Fireworks aliases are hard-blocked (served by Gemini 3.6 Flash, 2026-11-27 probe); v4.1 is provider-pinned
JUDGE = os.environ.get("ZEN_DISC_JUDGE", "litellm-gemini-3.7-flash")           # judge role: reasoning 'off' under ZEN_REASONING_BUDGET=1
N_ITEMS = int(os.environ.get("ZEN_DISC_N_ITEMS", "60"))
AUTHOR_FAMILY = os.environ.get("ZEN_DISC_AUTHOR_FAMILY", "claude")   # GOLD-T1: the agent turns were authored by Neon (gemini)


def family(profile: str) -> str:
    p = profile.lower()
    return "claude" if ("claude" in p or "sonnet" in p or "opus" in p) else "gemini" if "gemini" in p else "deepseek" if "deepseek" in p else p


def build(sources: list[tuple[Path, Path, set]], out: Path) -> None:
    """sources: (run_dir, rescore file, excluded plan ids). Only calls accepted under the CURRENT gates (rescore 'after' empty)."""
    from zen.evaluation import designed_items as DI
    from zen.evaluation.identity import checkpoint_for
    from zen.evaluation.tiers import tier_of
    from zen.schemas.trace import Trace
    from zen.simulation.situation import build as wbuild, load, situations_dir
    out.mkdir(parents=True, exist_ok=True); pool, drop = [], collections.Counter(); calls = []
    for run, rescore, excl in sources:
        rs = json.loads(rescore.read_text())
        calls += [(run, pid) for pid in sorted(k for k, v in rs.items() if not v["after"]) if pid not in excl]
    for run, pid in calls:
        d = json.loads((run / "calls" / f"{pid}.json").read_text()); t = Trace.model_validate(d["trace"])
        fam = d["trace"].get("family_id") or d["trace"]["scenario_id"]          # SIT-<situation id>-<plan id>
        base = fam.replace("SIT-", "", 1).rsplit("-" + pid, 1)[0]
        sit = load(situations_dir() / f"{base}.yaml").model_copy(update={"language": d["plan"]["language"]})
        w = wbuild(sit); w.initial_state = d["trace"]["initial_state"]; w.agent_system_prompt = d["trace"]["agent_system_prompt"]
        planted_t = {x["customer_turn"] for x in (d.get("side") or {}).get("planted_applied") or []}; ct = 0; tn = {}
        for e in d["trace"]["events"]:                       # stt-tags/1: only designed confusions carry the tag (pilot diagnosis (c))
            if e["type"] in ("customer_speech", "no_input"): ct += 1; tn[e["id"]] = ct
        for e in d["trace"]["events"]:
            if e["type"] == "stt_final" and e.get("stt_errors") and tn.get(e.get("source_event_id")) not in planted_t: e["stt_errors"] = []
        t = Trace.model_validate(d["trace"])
        excl = yaml.safe_load((REPO / "registries/evaluation/pilot_item_exclusions.yaml").read_text()) or {}
        for p in DI.derive({"trace": d["trace"], "runtime_decisions": [], "ended_by": d["trace"].get("ended_by")}, t):
            if tier_of(p["sub_axis_id"]) == "out": continue
            if f"{pid}-{p['boundary_event_id']}-{p['sub_axis_id']}" in excl: drop["excluded (invalid, class c)"] += 1; continue
            try:
                c = checkpoint_for(t, w, p)
            except Exception as e:  # noqa: BLE001
                drop[f"extraction: {type(e).__name__}"] += 1; continue
            if c is None: drop["extraction: none"] += 1; continue
            c = c.model_copy(update={"checkpoint_id": f"{pid}-{p['boundary_event_id']}-{p['sub_axis_id']}"})
            pool.append((tier_of(p["sub_axis_id"]), p["sub_axis_id"], c))
    val = [x for x in pool if x[0] == "validated"]; rest = [x for x in pool if x[0] != "validated"]
    pick = val[:N_ITEMS]; by = collections.defaultdict(list)
    for x in rest: by[x[1]].append(x)
    while len(pick) < N_ITEMS and any(by.values()):          # round-robin over the other sub-axes: a spread, not the most common
        for s in sorted(by):
            if by[s] and len(pick) < N_ITEMS: pick.append(by[s].pop(0))
    with open(out / "items.jsonl", "w", encoding="utf-8") as f:
        for tier, s, c in pick: f.write(json.dumps({"tier": tier, "sub_axis": s, "checkpoint": json.loads(c.model_dump_json())}, ensure_ascii=False) + "\n")
    est = sum(len(json.dumps(json.loads(c.model_dump_json())["candidate_input"], ensure_ascii=False)) for _, _, c in pick) / 3.2
    print(json.dumps({"pool": len(pool), "picked": len(pick), "by_tier": collections.Counter(x[0] for x in pick),
                      "by_sub_axis": dict(sorted(collections.Counter(x[1] for x in pick).items())), "dropped": drop,
                      "est_input_tokens_per_model": int(est)}, default=dict))


async def run(out: Path, run_id: str, budget: float, only: set | None = None, src: Path | None = None) -> None:
    from zen.evaluation.evaluator import evaluate
    from zen.execution.runner import run_checkpoint
    from zen.providers.base import BudgetExhausted, make_client
    from zen.schemas.checkpoint import Checkpoint
    os.environ["ZEN_SPEND_CAP_USD"] = str(budget); os.environ["ZEN_BUDGET_LEDGER_DIRS"] = str(out)
    items = [json.loads(l) for l in ((src or out) / "items.jsonl").read_text().splitlines() if l.strip()]
    if only: items = [it for it in items if it["checkpoint"]["checkpoint_id"] in only]
    out.mkdir(parents=True, exist_ok=True); (out / "items.jsonl").write_text("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in items))
    bad = [c for c in CANDIDATES if family(c) == family(JUDGE)]
    if bad: sys.exit(f"amendment 1.6: candidates judged by their own family: {bad}")
    led = out / "api_ledger.jsonl"; jd = make_client(JUDGE, ledger_path=led, cache=False)
    cls = {c: make_client(c, ledger_path=led, cache=False) for c in CANDIDATES}
    vf = out / "verdicts.jsonl"; done = {(json.loads(l)["item"], json.loads(l)["model"]) for l in vf.read_text().splitlines() if l.strip()} if vf.exists() else set()
    stop = None
    for it in items:
        cp = Checkpoint.model_validate(it["checkpoint"])
        async def one(m):
            if (cp.checkpoint_id, m) in done: return None
            rec = await run_checkpoint(cp, cls[m], benchmark_version=f"pilot-{run_id}", candidate_label=m)
            ev = await evaluate(cp, rec, jd)
            r = next((x for x in ev.results if x.sub_axis_id == it["sub_axis"]), None)
            return {"item": cp.checkpoint_id, "model": m, "sub_axis": it["sub_axis"], "tier": it["tier"], "language": cp.language,
                    "verdict": r.verdict if r else None, "candidate_error": rec.error,
                    # owner, 2026-11-27: always store the reply, tool calls, per-check results and the judge's reasons
                    "reply": rec.final_text, "tool_calls": [{"name": t.name, "arguments": t.arguments} for t in rec.tool_invocations],
                    "rationale": r.rationale if r else None, "assertion_results": r.assertion_results if r else [],
                    "judge": JUDGE, "families": {"author": AUTHOR_FAMILY, "judge": family(JUDGE), "candidate": family(m)}}   # amendment 1.6
        try:
            res = await asyncio.gather(*(one(m) for m in CANDIDATES))
        except BudgetExhausted as e:
            stop = str(e)[:200]; break
        with open(vf, "a", encoding="utf-8") as f:
            for r in res:
                if r: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    report(out, stop)


def report(out: Path, stop=None) -> None:
    V = [json.loads(l) for l in (out / "verdicts.jsonl").read_text().splitlines() if l.strip()]
    items = collections.defaultdict(dict)
    for v in V:
        v["verdict"] = (v.get("verdict") or "").upper(); items[v["item"]][v["model"]] = v       # evaluator verdicts: PASS / FAIL / NOT_OBSERVABLE
    full = {k: x for k, x in items.items() if len(x) == len(CANDIDATES)}      # only items every model completed
    rate = collections.defaultdict(lambda: collections.Counter())
    for k, x in full.items():
        for m, v in x.items():
            if v["verdict"] == "NOT_OBSERVABLE": rate[(m, v["sub_axis"])]["na"] += 1; continue      # not in the denominator
            rate[(m, v["sub_axis"])]["n"] += 1; rate[(m, v["sub_axis"])]["pass"] += v["verdict"] == "PASS"
    subs = sorted({v["sub_axis"] for x in full.values() for v in x.values()})
    table = {m: {s: f"{rate[(m, s)]['pass']}/{rate[(m, s)]['n']}" for s in subs} for m in CANDIDATES}
    allpass = sorted(k for k, x in full.items() if all(v["verdict"] == "PASS" for v in x.values()))
    allfail = sorted(k for k, x in full.items() if all(v["verdict"] == "FAIL" for v in x.values()))
    split = sorted(k for k, x in full.items() if len({v["verdict"] for v in x.values()} - {"NOT_OBSERVABLE"}) > 1)
    spend = sum((json.loads(l).get("cost_usd") or 0) for l in (out / "api_ledger.jsonl").read_text().splitlines() if l.strip()) if (out / "api_ledger.jsonl").exists() else 0
    tot = {m: f"{sum(rate[(m, s)]['pass'] for s in subs)}/{sum(rate[(m, s)]['n'] for s in subs)}" for m in CANDIDATES}
    rep = {"items_complete": len(full), "items_started": len(items), "stop": stop, "spend_usd": round(spend, 4), "pass_rate_total": tot,
           "pass_rate_by_sub_axis": table, "every_model_passes": allpass, "every_model_fails": allfail, "models_disagree": split,
           "not_observable": {m: sum(rate[(m, s)]["na"] for s in subs) for m in CANDIDATES},
           "candidate_errors": collections.Counter(v["model"] for v in V if v.get("candidate_error")),
           "verdict_counts": collections.Counter(f"{v['model']}:{v['verdict']}" for v in V)}
    if len(CANDIDATES) == 2:                                  # GOLD-T1: paired strong-weak gap per sub-axis, 95% bootstrap CI (items resampled)
        import random
        strong, weak = CANDIDATES; gaps = {}
        for s_ in subs:
            pairs = [(x[strong]["verdict"] == "PASS", x[weak]["verdict"] == "PASS") for x in full.values()
                     if x[strong]["sub_axis"] == s_ and "NOT_OBSERVABLE" not in (x[strong]["verdict"], x[weak]["verdict"])]
            if not pairs: continue
            d = [a - b for a, b in pairs]; rng = random.Random(f"gold-t1|{s_}"); bs = []
            for _ in range(5000):
                smp = [d[rng.randrange(len(d))] for _ in d]; bs.append(sum(smp) / len(smp))
            bs.sort(); lo, hi = bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]
            gaps[s_] = {"n": len(d), "gap": round(sum(d) / len(d), 3), "ci95": [round(lo, 3), round(hi, 3)], "excludes_zero": lo > 0 or hi < 0}
        rep["gap_strong_minus_weak"] = {"strong": strong, "weak": weak, "by_sub_axis": gaps, "method": "paired item bootstrap, 5000 resamples, seeded",
                                        "sub_axes_ci_excludes_zero": sum(g["excludes_zero"] for g in gaps.values()), "sub_axes_covered": len(gaps)}
    rep["judge"] = JUDGE; rep["candidates"] = CANDIDATES; rep["author_family"] = AUTHOR_FAMILY
    (out / "REPORT.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=dict)); print(json.dumps(rep, ensure_ascii=False, default=dict))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":                               # build <out> <run_dir>:<rescore>[:excluded,ids] ...
        src = []
        for x in sys.argv[3:]:
            parts = x.split(":"); r = Path(parts[0]).expanduser()
            src.append((r, r / parts[1], set(parts[2].split(",")) if len(parts) > 2 and parts[2] else set()))
        build(src, Path(sys.argv[2]).expanduser())
    elif cmd == "run":
        import argparse
        ap = argparse.ArgumentParser(); ap.add_argument("cmd"); ap.add_argument("out"); ap.add_argument("--run-id", required=True); ap.add_argument("--budget-usd", type=float, required=True)
        ap.add_argument("--items", default=None, help="comma-separated checkpoint ids (re-run a subset)"); ap.add_argument("--from", dest="src", default=None, help="items.jsonl source dir")
        a = ap.parse_args(); asyncio.run(run(Path(a.out).expanduser(), a.run_id, a.budget_usd, set(a.items.split(",")) if a.items else None,
                                             Path(a.src).expanduser() if a.src else None))
    elif cmd == "report":
        report(Path(sys.argv[2]).expanduser())
