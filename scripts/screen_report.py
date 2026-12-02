"""Stage 1 screening report (₹0, from stored job folders; no call text). Screening only: n is 2-3 per setting, so a setting can be kept or
dropped by chance; nothing is adopted. Usage: screen_report.py <out> [--md report.md]"""
from __future__ import annotations

import argparse
import collections
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
import screen_stage1 as S  # noqa: E402

INR = 100.0
CALLER_STATS = ("silence_rate", "self_correction", "partial_id", "caller_words", "call_length", "stt_script_share")
BEFORE = {"run": "gold-t5", "answer_first_retries": 17, "caller_requests": 134}


def script_compliance(call: dict) -> dict:
    import stt_script_features as F
    from zen.simulation import stt_profile as SP
    tr = call["trace"]; lang = tr.get("language") or call["plan"]["language"]
    mk, ln = F.markers(lang), F.loanwords_native(lang); caller, agent_fail, agent_n = [], 0, 0
    for e in tr.get("events") or []:
        if e.get("type") == "stt_final": caller.append(F.features(e.get("text") or "", lang, mk, ln))
        elif e.get("type") == "agent_generated":
            t = (e.get("delivered_text") or e.get("text") or e.get("raw_text") or "").replace("<end_call/>", "").strip()
            if t: agent_n += 1; agent_fail += SP.agent_turn_script(t, lang)["verdict"] == "fail"
    return {"caller_violations": len(SP.caller_violations(caller, SP.profile_for_plan(call["plan"], lang))), "caller_turns": len(caller),
            "agent_fail": agent_fail, "agent_turns": agent_n}


def realism(calls: list[Path], work: Path) -> dict:
    import ref2_gold_t2 as R
    d = work / "calls"; d.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(calls): shutil.copy(f, d / f"{i}_{f.name}")
    res = R.main(work, work / "ref2.json"); inside = total = 0; out_of = []
    for lang, v in res.items():
        for k, x in (v.get("rows") or {}).items():
            if not (x["use_in_pass_fail"] and k.startswith(CALLER_STATS)): continue
            total += 1; inside += x["verdict"] == "inside"
            if x["verdict"] != "inside": out_of.append(f"{lang}:{k}:{x['verdict']}")
    return {"inside": inside, "of": total, "outside": out_of}


def job_stats(d: Path) -> dict:
    rows = S.ledger_rows(d); gen = [r for r in rows if "-drift-" not in str(r.get("ref"))]
    errs = collections.Counter(); reqs = collections.Counter()
    for r in rows:
        p = str(r.get("profile")); prov = S.PROVIDER_OF(p); reqs[prov] += 1
        if r.get("error"): errs[(prov, "throttled" if r.get("status") == 429 else "error")] += 1
    return {"usd": S.cost(d), "requests": reqs, "errors": errs, "caller_requests": sum(r.get("stage") == "v3_caller" and not r.get("error") for r in gen),
            "cached": sum(r.get("cached_tokens") or 0 for r in gen), "input": sum(r.get("input_tokens") or 0 for r in gen),
            "reasoning": sum(r.get("reasoning_tokens") or 0 for r in gen)}


def report(out: Path) -> dict:
    st = json.loads((out / "pool_state.json").read_text())
    for extra in sorted(out.glob("*/pool_state.json")):                       # pools run inside this folder (the combo run): same table
        sub = json.loads(extra.read_text())
        for j in sub["jobs"]: j["dir"] = f"../{extra.parent.name}/jobs/{j['dir']}" if j.get("dir") else None
        st["jobs"] = st["jobs"] + sub["jobs"]
    settings: dict = {}; prov_req = collections.Counter(); prov_err = collections.Counter(); busy = 0.0
    voids: list[dict] = []
    for j in st["jobs"]:
        if j["setting"] in S.DROPPED: continue                                   # dropped settings are listed in the notes, not scored
        if j["status"] == "void":                                                # kept in the record, counted for and against no model
            voids.append({"job": j.get("dir") or j["id"], "setting": j["setting"], "plan": j["plan"]["plan_id"], "usd": round(S.cost(out / "jobs" / j["dir"]), 4) if j.get("dir") else 0.0,
                          "why": (j.get("result") or {}).get("why"), "detail": (j.get("result") or {}).get("detail")})
            continue
        s = settings.setdefault(j["setting"], {"factor": j["factor"], "roles": j["roles"], "attempted": 0, "completed": 0, "spotless": 0, "infra": 0,
                                               "engine_failed": 0, "usd": 0.0, "gates": collections.Counter(), "retries": collections.Counter(), "calls": [],
                                               "caller_requests": 0, "script": collections.Counter(), "cached": 0, "input": 0, "reasoning": 0})
        if not j.get("dir"):
            if j["status"] == "model_check_failed": s["model_check_failed"] = True
            continue
        d = (out / "jobs" / j["dir"]).resolve(); x = job_stats(d); prov_req.update(x["requests"]); prov_err.update(x["errors"])
        busy += max(0.0, (j.get("ended") or 0) - (j.get("started") or 0))
        if j["status"] == "infra": s["infra"] += 1; continue                       # never counted against the setting
        s["attempted"] += 1; s["usd"] += x["usd"]; s["cached"] += x["cached"]; s["input"] += x["input"]; s["reasoning"] += x["reasoning"]; s["caller_requests"] += x["caller_requests"]
        if j["status"] != "completed": s["engine_failed"] += 1; continue
        for f in sorted((d / "calls").glob("*.json")):
            c = json.loads(f.read_text()); s["completed"] += 1; s["calls"].append(f); s["spotless"] += not c.get("gates")
            s["gates"].update(sorted(c.get("gates") or {}))
            side = c.get("side") or {}
            for a in side.get("caller_attempts") or []:
                n = str(a.get("nudge") or ""); s["retries"]["caller:answer_first" if n.startswith("Answer the agent") else "caller:early_end" if n.startswith("Do not end") else "caller:gate"] += 1
            for a in side.get("turn_attempts") or []:
                if a.get("gates"): s["retries"].update(f"agent:{g if isinstance(g, str) else g.get('gate')}" for g in a["gates"])
                else: s["retries"]["agent:tightener_rewrite"] += 1
            s["script"].update(script_compliance(c))
    work = out / "report"; shutil.rmtree(work, ignore_errors=True)
    for name, s in settings.items():
        s["inr_per_attempt"] = round(s["usd"] * INR / s["attempted"], 2) if s["attempted"] else None
        s["inr_per_spotless"] = round(s["usd"] * INR / s["spotless"], 2) if s["spotless"] else None
        try: s["realism"] = realism(s["calls"], work / name) if s["calls"] else None
        except Exception as e:  # noqa: BLE001
            s["realism"] = {"error": f"{type(e).__name__}: {e}"[:200]}
        s["calls"] = [str(f.relative_to(out)) for f in s["calls"]]
    base = settings.get("baseline") or {}
    for name, s in settings.items():
        why = []
        if s.get("model_check_failed"): why.append("model check failed")
        if s["completed"] < 2: why.append(f"only {s['completed']} completed call(s)")
        else:
            if base.get("completed") and base["spotless"] / base["completed"] - s["spotless"] / s["completed"] > 1 / 3 + 1e-9: why.append("spotless drop above 1 in 3")
            if s["script"]["agent_fail"]: why.append(f"agent script rule failed on {s['script']['agent_fail']} turn(s)")
            if s["script"]["caller_violations"]: why.append(f"caller script profile violated on {s['script']['caller_violations']} turn(s)")
            r, rb = s.get("realism") or {}, base.get("realism") or {}
            if r.get("of") and rb.get("of") and r["inside"] / r["of"] < rb["inside"] / rb["of"] - 1e-9: why.append("fewer caller statistics inside ref2 than the baseline")
        cheaper = bool(s.get("inr_per_attempt") and base.get("inr_per_attempt") and s["inr_per_attempt"] < base["inr_per_attempt"])
        s["verdict"] = "baseline" if name == "baseline" else ("discard: " + "; ".join(why)) if why else "shortlist" if cheaper else "keeps quality, not cheaper"
    wall = (st.get("ended") or 0) - st.get("started", 0)
    retries_after = sum(s["retries"]["caller:answer_first"] for s in settings.values()); req_after = sum(s["caller_requests"] for s in settings.values())
    return {"void": voids, "void_usd": round(sum(v["usd"] for v in voids), 4), "dropped": S.DROPPED,
            "settings": settings, "spent_usd": round(S.cost(out), 4), "cap_usd": st["cap_usd"], "stopped": st.get("stopped"),
            "parallel": {"job_seconds": round(busy, 1), "wall_seconds_last_pool": round(wall, 1), "speedup": round(busy / wall, 2) if wall > 0 else None},
            "providers": {p: {"requests": prov_req[p], "errors": prov_err[(p, "error")], "throttled": prov_err[(p, "throttled")]} for p in sorted(prov_req)},
            "answer_first_retries": {"before": BEFORE, "after": {"retries": retries_after, "caller_requests": req_after}}}


def markdown(r: dict) -> str:
    rows = ["| Setting | ₹/attempt | Spotless | ₹/spotless | Caller stats inside ref2 | Gate flags | Retries | Script fails (agent / caller) | Result |",
            "|---|---|---|---|---|---|---|---|---|"]
    for n, s in r["settings"].items():
        rl = s.get("realism") or {}
        rows.append(f"| {n} | {s['inr_per_attempt']} | {s['spotless']}/{s['completed']} | {s['inr_per_spotless'] or '-'} | "
                    f"{str(rl.get('inside', '-')) + '/' + str(rl.get('of', '-'))} | {dict(s['gates']) or '-'} | {dict(s['retries']) or '-'} | "
                    f"{s['script']['agent_fail']} / {s['script']['caller_violations']} | {s['verdict']} |")
    a = r["answer_first_retries"]
    void = ["", "## Void calls (kept in the record; counted for and against no model)", ""] + (
        ["| Job | Setting | Plan | Cost | Why |", "|---|---|---|---|---|"] + [f"| {v['job']} | {v['setting']} | {v['plan']} | ${v['usd']} | {v['why']} ({v['detail']}) |" for v in r["void"]]
        + [f"", f"Void spend: ${r['void_usd']}."] if r["void"] else ["None."])
    dropped = ["", "## Dropped settings (no call made, no cost)", ""] + [f"- {k}: {v}" for k, v in r["dropped"].items()]
    return "\n".join(["# Stage 1 screening", "", "Screening only (2-3 calls per setting): a result here can be chance; nothing is adopted. Spotless = no gate or audit failure as generated;",
                      "invariant false positives were not hand-reviewed. Costs exclude model checks and the reused drift check.", ""] + rows +
                     ["", f"Spent ${r['spent_usd']} of ${r['cap_usd']}. Pool stop: {r['stopped'] or 'none'}.", f"Parallel: {r['parallel']}", f"Providers: {r['providers']}",
                      f"'Answer the question first' retries: before {a['before']['answer_first_retries']}/{a['before']['caller_requests']} caller requests (GOLD-T5), "
                      f"after {a['after']['retries']}/{a['after']['caller_requests']}."] + void + dropped) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--md"); a = ap.parse_args()
    out = Path(a.out).expanduser(); r = report(out)
    (out / "SCREEN_REPORT.json").write_text(json.dumps(r, indent=1, default=str)); md = markdown(r); Path(a.md or out / "SCREEN_REPORT.md").write_text(md); print(md)


if __name__ == "__main__":
    main()
