"""GOLD-T3 report tables (owner 2026-11-30; no model calls). Criteria as approved (amendments 9 v2 option A, 9b, 10), plus the owner's
report additions:
  1. plants realised vs GOLD-T2 (plant_audit, beat-verify/2, from each run's diagnostic_bundle.json);
  2. caller words per turn vs the planned length band (adherence; side.caller_length_plan, last attempt per turn = the one spoken);
  3. agent errors by source vs GOLD-T2, each tagged when the caller turn just before it was a fragment (<= 2 words) or reached the agent
     as native-script / mixed STT. The tag records an association, for review, not a cause.
Both runs go through the same code, so the comparison is like for like.
Usage: gold_t3_report.py <gold_t3_run> <gold_t2_run> <out.json>"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
BANDS = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40), "41+": (21, 40)}
AGENT_GATES = {"promise", "result_fidelity", "tool_schema", "claimed_success", "arg_agreement", "eta", "leaks", "account_holder", "authority",
               "unreturned_outcome", "repeated_line", "script", "language", "turn_order", "early_close", "preconditions", "address"}


def calls(run: Path) -> dict:
    return {json.loads(f.read_text())["plan"]["plan_id"]: json.loads(f.read_text()) for f in sorted((run / "calls").glob("*.json"))}


def plans(run: Path) -> list:
    p = run / "plans.json"
    return [x["plan_id"] for x in json.loads(p.read_text())] if p.exists() else []


def bundle(run: Path) -> dict:
    f = run / "live/diagnostic_bundle.json"
    return json.loads(f.read_text()) if f.exists() else {}


# ---------------------------------------------------------------------------------------------------------------- criteria
def _boot_rate(per_call: list[tuple[int, int]], B: int = 1000, seed: int = 13):
    r = random.Random(seed); xs = []
    for _ in range(B):
        s = [per_call[r.randrange(len(per_call))] for _ in per_call]; d = sum(n for _, n in s)
        if d: xs.append(sum(x for x, _ in s) / d)
    xs.sort(); return [round(xs[int(0.025 * len(xs))], 3), round(xs[min(len(xs) - 1, int(0.975 * len(xs)))], 3)] if xs else None


SMALL_BATCH = 10      # owner (GOLD-T3 setup, 2026-11-30): batch statistics from <= 10 calls per language use REF-2's conservative method


def batch_band(stat: dict, n_calls: int, per_call: list | None = None) -> tuple[list, str]:
    """the interval a batch statistic is judged by: <= SMALL_BATCH calls -> REF-2's conservative interval (Wilson with n = calls for a
    rate; the range across calls for a length percentile); otherwise the bootstrap CI by call."""
    from zen.evaluation.ref2_metrics import wilson
    if n_calls > SMALL_BATCH: return stat["ci95"], "bootstrap by call"
    if per_call is not None: return [min(per_call), max(per_call)], f"conservative (range across {n_calls} calls)"
    return wilson(stat["value"], n_calls), f"conservative (Wilson, n = {n_calls} calls)"


def criteria(run: Path) -> dict:
    from ref2_gold_t2 import turns_of
    from offer_source_check import main as offers
    from zen.evaluation import ref2_metrics as M
    ref = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]["hi"]["stats"]
    cs = calls(run); pl = plans(run) or sorted(cs); b = bundle(run); inv = {x["id"]: x for x in b.get("invariants") or []}
    spot = [p for p in pl if p in cs and not cs[p].get("gates") and (cs[p].get("side") or {}).get("audit_runs")
            and not any(a.get("failures") for a in cs[p]["side"]["audit_runs"])]
    hi = [d for d in cs.values() if d["plan"]["language"].startswith("hi")]
    fh = [M.features(turns_of(d["trace"])) for d in hi]
    g = M.aggregate(fh, 1000)["stats"] if fh else {}
    p90 = ref["agent_words.all.p90"]; qr = ref["question_ending_rate"]; off = ref["unprompted_offer_rate"]
    _, _, rows = offers(run, Path("/dev/null"))
    unp = Counter(r["call"] for r in rows if r["item"] == "unprompted_offer" and r["source"] != "prompted (unconditional)")
    per = [(unp[d["plan"]["plan_id"]], f["agent_turns"]) for d, f in zip(hi, fh)]
    ov = round(sum(x for x, _ in per) / max(1, sum(n for _, n in per)), 3) if per else None
    nh = len(fh)
    if per:
        oci, om = batch_band({"value": ov, "ci95": _boot_rate(per)}, nh)
    else:
        oci, om = None, None
    p90_calls = [M._pct([w for ws in f["agent_words"].values() for w in ws], 0.9) for f in fh]
    p90_calls = [x for x in p90_calls if x is not None]
    b2, m2 = batch_band(g["agent_words.all.p90"], nh, p90_calls) if g else (None, None)
    b3, m3 = batch_band(g["question_ending_rate"], nh) if g else (None, None)
    c = {
        "1_spotless": {"value": f"{len(spot)}/12", "spotless": spot, "pass": len(spot) >= 9},
        "2_hindi_agent_p90": {"value": (g.get("agent_words.all.p90") or {}).get("value"), "interval": b2, "interval_method": m2,
                              "limit": p90["ci95"][1], "rule": "batch interval lower bound <= limit (one-sided)", "n_calls": nh,
                              "pass": bool(g) and b2[0] <= p90["ci95"][1]},
        "3a_hindi_question_rate": {"value": (g.get("question_ending_rate") or {}).get("value"), "interval": b3, "interval_method": m3,
                                   "production": [qr["value"], qr["ci95"]], "rule": "batch interval overlaps production CI", "n_calls": nh,
                                   "pass": bool(g) and not (b3[1] < M.band(qr)[0] or M.band(qr)[1] < b3[0])},
        "3c_hindi_unprompted_offers_excl_instructed": {"value": ov, "interval": oci, "interval_method": om, "limit": off["ci95"][1],
                                                       "rule": "batch interval lower bound <= limit (one-sided)", "n_calls": nh,
                                                       "pass": oci is not None and oci[0] <= off["ci95"][1]},
        "3b_hindi_check_in (reported)": {"value": g.get("q_kind_rate.check_in"), "production": ref["q_kind_rate.check_in"]},
        "3d_hindi_back_to_back_consent (reported)": {"value": g.get("consent_back_to_back_rate"), "production": ref["consent_back_to_back_rate"]},
        "4_protected_questions": {"value": inv.get("no_rewrite_removed_protected_question"), "pass": bool((inv.get("no_rewrite_removed_protected_question") or {}).get("ok"))},
        "5_caller_view": {"value": inv.get("caller_view_eq_sandbox"), "caller_view_stored": sum(1 for d in cs.values() if (d.get("side") or {}).get("caller_view")),
                          "pass": bool((inv.get("caller_view_eq_sandbox") or {}).get("ok")) and all((d.get("side") or {}).get("caller_view") for d in cs.values())},
    }
    c["verdict"] = {"per_criterion": {k: ("PASS" if v["pass"] else "FAIL") for k, v in c.items() if isinstance(v, dict) and "pass" in v},
                    "reported_only": [k for k, v in c.items() if isinstance(v, dict) and "pass" not in v]}
    c["verdict"]["overall"] = "PASS" if all(x == "PASS" for x in c["verdict"]["per_criterion"].values()) else "FAIL"
    return c


# ---------------------------------------------------------------------------------------------------------------- plants
def plants(run: Path) -> dict:
    b = bundle(run); out = {"calls": {}, "by_beat": defaultdict(Counter)}
    for pid, c in (b.get("calls") or {}).items():
        pa = (c.get("plant_audit") or {}).get("plants") or []
        out["calls"][pid] = Counter(p.get("verdict") for p in pa)
        for p in pa: out["by_beat"][p.get("beat")][p.get("verdict")] += 1
    tot = Counter(); [tot.update(v) for v in out["calls"].values()]
    return {"total": dict(tot), "by_beat": {k: dict(v) for k, v in out["by_beat"].items()}, "calls": {k: dict(v) for k, v in out["calls"].items()},
            "available": bool(b)}


# ---------------------------------------------------------------------------------------------------------------- adherence
def adherence(run: Path) -> dict:
    out = {}
    for d in calls(run).values():
        lang = d["plan"]["language"][:2]; last = {}
        for x in (d.get("side") or {}).get("caller_length_plan") or []:
            if "words" in x: last[x["turn"]] = x
        a = out.setdefault(lang, {"turns": 0, "within": 0, "over": 0, "under": 0, "by_band": defaultdict(list)})
        for x in last.values():
            lo, hi = BANDS[x["band"]]; w = x["words"]; a["turns"] += 1; a["by_band"][x["band"]].append(w)
            if lo <= w <= hi: a["within"] += 1
            elif w > hi: a["over"] += 1
            else: a["under"] += 1
    for lang, a in out.items():
        n = a["turns"] or 1
        a.update(within_share=round(a["within"] / n, 3), over_share=round(a["over"] / n, 3), under_share=round(a["under"] / n, 3))
        a["by_band"] = {bd: {"n": len(ws), "median_words": sorted(ws)[len(ws) // 2], "within": round(sum(1 for w in ws if BANDS[bd][0] <= w <= BANDS[bd][1]) / len(ws), 3)}
                        for bd, ws in a["by_band"].items() if ws}
    return out


# ---------------------------------------------------------------------------------------------------------------- agent errors
def _source(gate: str, code: str | None = None) -> str:
    if gate == "audit": return "agent (audit)"
    if gate == "heard_only": return "caller"
    if gate == "stt_channel": return "STT channel"
    if gate == "completeness": return "consequence of a per-turn stop"
    if gate in AGENT_GATES or gate in ("validator", "replay"): return "agent"
    return gate


def _context(trace: dict, agent_k: int | None, event_id: str | None):
    """the caller turn just before agent turn k (0-based count of agent_generated) or before event_id: (words, stt script)."""
    from zen.simulation.stt_channel import script_of
    ev = trace.get("events") or []; cut = len(ev)
    if event_id is not None:
        cut = next((i for i, e in enumerate(ev) if e.get("id") == event_id), len(ev))
    elif agent_k is not None:
        ag = [i for i, e in enumerate(ev) if e.get("type") == "agent_generated"]
        cut = ag[agent_k] if agent_k < len(ag) else len(ev)
    said = next((e for e in reversed(ev[:cut]) if e.get("type") == "customer_speech"), None)
    heard = next((e for e in reversed(ev[:cut]) if e.get("type") == "stt_final"), None)
    if said is None and heard is None: return None
    w = len(((said or {}).get("reference_text") or "").split())
    return {"caller_words": w, "fragment": w <= 2, "stt_script": script_of((heard or {}).get("text") or ""),
            "native_or_mixed_stt": script_of((heard or {}).get("text") or "") in ("native", "mixed")}


def agent_errors(run: Path, a8: bool = False) -> dict:
    """a8=True: the end-of-call gates as re-scored under amendment 8 (RESCORE_A8.json, status b), for a like-for-like baseline."""
    items = []; rs = json.loads((run / "RESCORE_A8.json").read_text())["calls"] if a8 and (run / "RESCORE_A8.json").exists() else {}
    for pid, d in calls(run).items():
        if a8 and pid in rs:
            b = rs[pid]["b"]; gb = {k: v for k, v in (b.get("gates") or {}).items() if not k.startswith("_")}
            if b.get("first_gate") == "audit": gb = {"audit": b.get("audit") or ["audit"]}
            d = {**d, "gates": gb}
        tr = d["trace"]; side = d.get("side") or {}
        for a in side.get("turn_attempts") or []:
            if not a.get("gates") or a.get("role") not in ("agent", "caller"): continue
            for gt in a["gates"]:
                src = "agent (per-turn, retried)" if a["role"] == "agent" else "caller (per-turn, retried)"
                items.append({"call": pid, "stage": "per-turn", "gate": gt, "source": src, "attempt_id": a.get("attempt_id"),
                              "context": _context(tr, a.get("turn"), None) if a["role"] == "agent" else None})
        val_issues = {i.get("code"): i.get("event_id") for i in (d.get("validation") or {}).get("issues") or [] if isinstance(i, dict)}
        for gt, reasons in (d.get("gates") or {}).items():
            if gt == "per_turn":
                pf = side.get("per_turn_failed") or {}
                items.append({"call": pid, "stage": "per-turn stop", "gate": ",".join(pf.get("gates") or {}), "source": "agent (per-turn stop)"
                              if pf.get("role") == "agent" else "caller (per-turn stop)", "context": _context(tr, pf.get("turn"), None)})
                continue
            for r in reasons or [""]:
                code = r if isinstance(r, str) and re.fullmatch(r"[a-z_]+", r) else None
                eid = val_issues.get(code) if code else (re.match(r"(E\d+):", r).group(1) if isinstance(r, str) and re.match(r"E\d+:", r) else None)
                items.append({"call": pid, "stage": "end-of-call" if gt != "audit" else "audit", "gate": gt, "code": code or (r[:80] if isinstance(r, str) else None),
                              "source": _source(gt, code), "context": _context(tr, None, eid) if eid else None})
    missing = [p for p in plans(run) if p not in calls(run)]
    for p in missing: items.append({"call": p, "stage": "not generated", "gate": "engine", "source": "engine", "context": None})
    agentish = [i for i in items if i["source"].startswith("agent")]
    def tally(xs): return dict(Counter(i["source"] for i in xs))
    tags = Counter()
    for i in agentish:
        c = i.get("context") or {}
        if c.get("fragment"): tags["after a fragmentary caller turn (<= 2 words)"] += 1
        if c.get("native_or_mixed_stt"): tags["after native-script or mixed STT input"] += 1
        if not c: tags["no turn context (audit or whole-call finding)"] += 1
    return {"by_source": tally(items), "agent_items": len(agentish), "agent_tags": dict(tags), "items": items}


def main(t3: Path, t2: Path, dst: Path) -> dict:
    rep = {"criteria": criteria(t3),
           "plants": {"gold_t3": plants(t3), "gold_t2": plants(t2)},
           "caller_adherence": adherence(t3),
           "agent_errors": {"gold_t3": agent_errors(t3), "gold_t2_as_generated": agent_errors(t2), "gold_t2_after_amendment_8": agent_errors(t2, a8=True)},
           "notes": {"batch_intervals": "criteria 2, 3a and 3c use the batch bootstrap CI by call, as amendment 9 v2 states. With about 6 "
                     "Hindi calls this interval is narrow, which makes passing harder, not easier.",
                     "error_tags": "an agent error is tagged when the caller turn just before it was <= 2 words or reached the agent as "
                     "native-script or mixed STT. This is an association for review, not a cause."}}
    dst.write_text(json.dumps(rep, ensure_ascii=False, indent=1, default=str))
    return rep


if __name__ == "__main__":
    r = main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).expanduser())
    v = r["criteria"]["verdict"]
    print("VERDICT per criterion:"); [print(f"  {k:46s} {x}") for k, x in v["per_criterion"].items()]
    print("  reported only:", v["reported_only"]); print("OVERALL:", v["overall"])
    for k, x in r["criteria"].items():
        if k != "verdict": print(" ", k, {kk: vv for kk, vv in x.items() if kk in ("value", "interval", "interval_method", "limit", "production")})
    print("plants T3", r["plants"]["gold_t3"]["total"], "| T2", r["plants"]["gold_t2"]["total"])
    print("adherence", {l: {k: v for k, v in a.items() if k != "by_band"} for l, a in r["caller_adherence"].items()})
    for n in ("gold_t3", "gold_t2_as_generated", "gold_t2_after_amendment_8"):
        e = r["agent_errors"][n]; print(n, "errors by source", e["by_source"], "| agent tags", e["agent_tags"])
