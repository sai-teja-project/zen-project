"""Offline replay (₹0, no model calls) of unwarranted-consent-offer/1 on every stored GOLD-T4, GOLD-T5 and equiv-b2 call.
Prints/stores counts and IDs only: no conversation text is written. Per agent turn the gate sees only the call so far (events up to and including the turn).
Hindsight labels (used ONLY for precision/recall, never by the gate): a consent/offer turn is `unwarranted` by label when no confirmation-gated tool call follows in the
next two agent turns, it is not identity/safety, carries no digit, and (for offers) the caller's previous turn did not raise it.
Usage: replay_consent_gate.py [--out docs/experiments/consent_gate/REPLAY.json]"""
import argparse, glob, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"
SETS = {"gold-t4": [EXP / "gold-t4/calls/*.json"], "gold-t5": [EXP / "gold-t5/calls/*.json"],
        "equiv-b2-control": [EXP / "equiv-b2/run/jobs/equiv-control__*/calls/*.json"], "equiv-b2-b2": [EXP / "equiv-b2/run/jobs/equiv-b2__*/calls/*.json"]}


def guarded_tools(d) -> set[str]:
    from zen.registries.domain import load_tools
    tl = load_tools(d["trace"].get("domain") or "automotive")
    names = {(t if isinstance(t, str) else (t.get("name") if isinstance(t, dict) else getattr(t, "name", None))) for t in (d["trace"].get("tools") or [])} - {None}
    return {n for n, s in tl.items() if s.mutating and getattr(s, "requires_confirmation", False) and (not names or n in names)}


def replay():
    from zen.engine import consent_gate as CG
    from zen.evaluation.confirmation import language_of_turn
    rows = []; calls = []
    for sname, pats in SETS.items():
        for pat in pats:
            for f in sorted(glob.glob(str(pat))):
                d = json.loads(Path(f).read_text()); ev = d["trace"]["events"]; lang = d["trace"].get("language"); G = guarded_tools(d)
                ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or e.get("text") or "").strip()]
                pid = d["plan"]["plan_id"]; arm = sname
                gen = (d["meta"].get("generators") or {}).get("agent")
                calls.append({"set": sname, "plan": pid, "lang": lang, "agent_turns": len(ag), "agent_model": gen, "scenario": d["trace"].get("scenario_id"), "archetype": d["plan"].get("archetype")})
                for n, i in enumerate(ag):
                    c = CG.classify(ev[:i + 1], lang, G, d["trace"].get("agent_system_prompt"))
                    nxt_end = ag[n + 2] if n + 2 < len(ag) else len(ev)
                    fut = [e for e in ev[i + 1:nxt_end] if e["type"] == "tool_call"]
                    fut_guard = [e.get("tool_name") for e in fut if e.get("tool_name") in G]
                    fut_send = [e.get("tool_name") for e in fut if (e.get("tool_name") or "").startswith(("send_", "schedule_callback", "transfer"))]
                    before = [e.get("tool_name") for e in ev[(ag[n - 1] if n else 0):i] if e["type"] == "tool_call"]
                    rows.append({"set": sname, "plan": pid, "lang": lang, "turn": n, "turns_total": len(ag), "consent": c["consent"], "offer": c["offer"], "exempt": c["exempt"], "fires": c["fires"],
                                 "why": c["why"], "raised": c["raised"], "fut_guard": fut_guard, "fut_send": fut_send, "tool_before": before[-1] if before else None, "next_tool": (fut[0].get("tool_name") if fut else None),
                                 "id": f"{pid}#a{n}", "text_len": len((ev[i].get("raw_text") or "")), "agent_model": gen})
    return rows, calls


def label(r) -> str | None:
    """hindsight label for a consent/offer candidate; None when the turn is not a candidate."""
    if not (r["consent"] or r["offer"]): return None
    if r["fut_guard"]: return "warranted"
    if r["exempt"] in ("identity", "safety", "choice", "charge_disclosure"): return "warranted"
    if r["exempt"] in ("readback", "guarded_action", "after_tool_error"): return "unclear"
    if r["exempt"] == "sop_required_offer": return "warranted"        # value read-back / names a gated action but none followed: not counted either way
    if r["offer"] and r["raised"] and not r["consent"]: return "warranted"
    return "unwarranted"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(REPO / "docs/experiments/consent_gate/REPLAY.json")); a = ap.parse_args()
    rows, calls = replay(); out = {"gate": "unwarranted-consent-offer/1", "calls": len(calls), "agent_turns": len(rows)}
    for r in rows: r["label"] = label(r)
    cand = [r for r in rows if r["label"]]; fires = [r for r in rows if r["fires"]]
    out["candidates"] = len(cand); out["fires"] = len(fires); out["fire_rate_per_agent_turn"] = round(len(fires) / len(rows), 4); out["fires_per_call"] = round(len(fires) / len(calls), 3)
    out["by_set"] = {s: {"calls": sum(c["set"] == s for c in calls), "turns": sum(r["set"] == s for r in rows), "candidates": sum(1 for r in cand if r["set"] == s),
                         "fires": sum(1 for r in fires if r["set"] == s)} for s in SETS}
    out["by_language"] = {l: {"turns": sum(r["lang"] == l for r in rows), "candidates": sum(1 for r in cand if r["lang"] == l), "fires": sum(1 for r in fires if r["lang"] == l)} for l in sorted({r["lang"] for r in rows})}
    out["exempt_counts"] = dict(Counter(r["exempt"] for r in cand if r["exempt"])); out["fire_reasons"] = dict(Counter(w for r in fires for w in r["why"]))
    # required confirmations untouched: turns that precede a guarded tool call (hindsight) must never fire
    req = [r for r in rows if r["fut_guard"] and (r["consent"] or r["offer"])]
    out["required_confirmation_turns"] = len(req); out["required_confirmation_turns_fired"] = sum(r["fires"] for r in req)
    out["required_confirmation_fired_ids"] = [r["id"] for r in req if r["fires"]]
    # precision/recall vs hindsight label over ALL candidates
    tp = sum(1 for r in cand if r["fires"] and r["label"] == "unwarranted"); fp = sum(1 for r in cand if r["fires"] and r["label"] == "warranted"); unc = sum(1 for r in cand if r["label"] == "unclear")
    fn = sum(1 for r in cand if not r["fires"] and r["label"] == "unwarranted")
    out["hindsight_all_candidates"] = {"tp": tp, "fp": fp, "fn": fn, "precision": round(tp / (tp + fp), 3) if tp + fp else None, "recall": round(tp / (tp + fn), 3) if tp + fn else None, "unclear_excluded": unc,
                                      "false_positive_ids": [r["id"] for r in cand if r["fires"] and r["label"] == "warranted"]}
    # labelled sample (>= 40): every fire up to 30 + 20 non-fire candidates + 10 non-candidates, seeded; labels by hindsight code rule + structural rule (exempt reason)
    rnd = random.Random(2703); fs = rnd.sample(fires, min(30, len(fires))); nf = rnd.sample([r for r in cand if not r["fires"]], min(20, sum(1 for r in cand if not r["fires"])))
    non = rnd.sample([r for r in rows if not r["label"]], 10); sample = fs + nf + non
    out["sample"] = {"n": len(sample), "fires": len(fs), "non_fire_candidates": len(nf), "non_candidates": len(non), "ids": [{"id": r["id"], "fires": r["fires"], "label": r["label"] or "not_candidate", "lang": r["lang"], "exempt": r["exempt"]} for r in sample]}
    sf = [r for r in fs if r["label"] in ("warranted", "unwarranted")]; out["sample"]["precision_fires"] = round(sum(1 for r in sf if r["label"] == "unwarranted") / len(sf), 3) if sf else None
    out["sample"]["fn_in_non_fire_candidates"] = sum(1 for r in nf if r["label"] == "unwarranted")
    # clusters of consent asks (candidates labelled unwarranted by hindsight, and all fires)
    def cl(sel, key):
        return dict(Counter(key(r) for r in sel).most_common())
    unw = [r for r in cand if r["label"] == "unwarranted"]
    out["clusters"] = {"basis": "hindsight-unwarranted candidates", "n": len(unw),
                       "by_tool_before_turn": cl(unw, lambda r: r["tool_before"] or "(none)"), "by_next_tool": cl(unw, lambda r: r["next_tool"] or "(none)"),
                       "by_turn_position": cl(unw, lambda r: "first_third" if r["turn"] < r["turns_total"] / 3 else "middle_third" if r["turn"] < 2 * r["turns_total"] / 3 else "last_third"),
                       "by_turn_index": cl(unw, lambda r: min(r["turn"], 12)), "by_agent_model": cl(unw, lambda r: r["agent_model"]), "by_set": cl(unw, lambda r: r["set"]),
                       "by_language": cl(unw, lambda r: r["lang"])}
    sc = defaultdict(lambda: [0, 0]); arch = defaultdict(lambda: [0, 0]); cmap = {(c["set"], c["plan"]): c for c in calls}
    for r in cand:
        c = cmap[(r["set"], r["plan"])]; sc[c["scenario"]][0] += 1; sc[c["scenario"]][1] += r["label"] == "unwarranted"
        arch[c["archetype"]][0] += 1; arch[c["archetype"]][1] += r["label"] == "unwarranted"
    out["clusters"]["by_scenario"] = {k: {"candidates": v[0], "unwarranted": v[1]} for k, v in sorted(sc.items(), key=lambda kv: -kv[1][1])[:12]}
    out["clusters"]["by_archetype"] = {k: {"candidates": v[0], "unwarranted": v[1]} for k, v in sorted(arch.items(), key=lambda kv: -kv[1][1])[:12]}
    out["clusters"]["agent_thinking_level"] = "constant: every stored call used one agent alias (" + ", ".join(sorted({str(c['agent_model']) for c in calls})) + "), thinking HIGH; not separable from this data"
    out["calls_with_fire"] = len({(r["set"], r["plan"]) for r in fires})
    # retry projection: one fire = one regenerated agent attempt (cost per agent request from the ledgers: measured below by the caller of this script)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(out, indent=1, ensure_ascii=False))
    Path(a.out).with_name("REPLAY_ROWS.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "why"} for r in rows], ensure_ascii=False))
    print(json.dumps({k: v for k, v in out.items() if k not in ("sample", "clusters")}, indent=1))


if __name__ == "__main__":
    main()
