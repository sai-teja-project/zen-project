"""coverage-control/1 (FINAL PLAN, shared by zen-v2 and zen-v3). Per in-scope sub-axis, after every batch:
  exposable   archetypes in the exposure map with a step for it (ready packages only)
  planned     plan slots aimed at it (planted conditions), plus calls whose archetype exposes it naturally (condition none)
  realised    planted conditions that landed (planted gate passed for that condition)
  measurable  designed items derived for it in accepted calls
  counted     items that count toward the target (<= max_items_per_call per call)
  paid_for    spend attributed to it: each attempted call's cost split evenly over the sub-axes it targeted
Routing of a short sub-axis = its FIRST failing link:
  exposable == 0                          -> tool backlog      (no executable step: needs tools / packages)
  planted aimed == 0 and natural == 0      -> planner placement (never placed)
  aimed > 0 and realised == 0             -> planner placement (placed, never lands)
  realised/natural > 0 and measurable == 0 -> template backlog  (lands, no designed item)
  counted short, cost to target > budget  -> cost flag
  otherwise                               -> next batch
Coverage rule (decision 7): >= 10 items, >= 5 calls, <= 2 per call, >= 3 manifestations (distinct archetype x condition)."""
from __future__ import annotations

import collections
import json
from pathlib import Path
from typing import Any

VERSION = "coverage-control/1"


def _calls(out: Path) -> list[dict]:
    return [json.loads(f.read_text()) for f in sorted((out / "calls").glob("*.json"))] if (out / "calls").exists() else []


def control(out: Path, budget_usd: float | None = None) -> dict[str, Any]:
    from zen.engine.exposure import build
    from zen.engine.planner import v2_deficits, v2_targets
    from zen.engine.v2_freeze import condition_of
    from zen.providers.costs import rows
    m = build(); T = v2_targets(); scope = m["in_scope"]; rule = T["coverage_rule"]
    led = json.loads((out / "ledger.json").read_text()) if (out / "ledger.json").exists() else {"calls": [], "rejected": []}
    plans = json.loads((out / "plans.json").read_text()) if (out / "plans.json").exists() else []
    expos = {s: sorted(a for a, v in m["archetypes"].items() if any(x["sub_axis"] == s for x in v["steps"])) for s in scope}
    natural = {s: {a for a, v in m["archetypes"].items() if any(x["sub_axis"] == s and x["condition"] == "none" for x in v["steps"])} for s in scope}
    aimed = collections.Counter(c["sub_axis"] for p in plans for c in p.get("conditions") or [])
    nat_planned = collections.Counter(s for p in plans for s in scope if p["archetype"] in natural[s])
    realised = collections.Counter()
    for c in _calls(out):
        bad = " ".join(c.get("gates", {}).get("planted", []))
        for cond in c["plan"].get("conditions") or []:
            if cond["condition"] not in bad: realised[cond["sub_axis"]] += 1
    meas = collections.Counter(); cnt = collections.Counter(); calls = collections.defaultdict(set); manif = collections.defaultdict(set)
    for c in led["calls"]:
        per = collections.Counter(i["sub_axis"] for i in c.get("items", []))
        for s, n in per.items():
            meas[s] += n; cnt[s] += min(n, rule["max_items_per_call"]); calls[s].add(c["trace_id"])
        for i in c.get("items", []):
            manif[i["sub_axis"]].add((c.get("archetype"), condition_of(c, i).split(":")[0]))
    led_files = [f for f in [out / "api_ledger.jsonl"] if f.exists()]
    tot = sum(r.get("cost_usd") or 0 for r in rows(*led_files)) if led_files else 0.0
    paid = collections.Counter()
    for p in plans:
        tg = [c["sub_axis"] for c in p.get("conditions") or []] or [s for s in scope if p["archetype"] in natural[s]]
        for s in tg: paid[s] += (tot / max(1, len(plans))) / max(1, len(tg))
    defs = v2_deficits({"items": {s: {} for s in scope}, "calls": {}}, scope, T)
    target = {s: sum(v for (ss, l), v in defs.items() if ss == s and (l is None or s in T["per_language"]["sub_axes"])) for s in scope}
    rows_out = {}
    for s in scope:
        short = cnt[s] < target[s] or len(calls[s]) < rule["min_calls"] or len(manif[s]) < 3
        per_item = paid[s] / cnt[s] if cnt[s] else None
        if not expos[s]: route = "tool backlog"
        elif not aimed[s] and not nat_planned[s]: route = "planner placement"
        elif aimed[s] and not realised[s] and not meas[s]: route = "planner placement"
        elif not meas[s]: route = "template backlog"
        elif budget_usd is not None and per_item and per_item * (target[s] - cnt[s]) > budget_usd: route = "cost flag"
        else: route = "next batch"
        rows_out[s] = {"exposable": len(expos[s]), "aimed": aimed[s], "natural_planned": nat_planned[s], "realised": realised[s],
                       "measurable": meas[s], "counted": cnt[s], "calls": len(calls[s]), "manifestations": len(manif[s]),
                       "target": target[s], "paid_for_usd": round(paid[s], 4), "usd_per_counted": round(per_item, 4) if per_item else None,
                       "short": short, "route": route if short else "met"}
    return {"version": VERSION, "spend_usd": round(tot, 4), "plans": len(plans), "accepted": len(led["calls"]), "rows": rows_out}


def write_md(out: Path, budget_usd: float | None = None) -> Path:
    from zen.engine.v2_freeze import coverage_statement
    c = control(out, budget_usd)
    lines = [f"# COVERAGE_CONTROL ({VERSION})", "", coverage_statement(), "",
             f"Plans: {c['plans']}; accepted calls: {c['accepted']}; spend: ${c['spend_usd']}.", "",
             "| Sub-axis | exposable | aimed | natural | realised | measurable | counted / target | calls | manif. | paid $ | $ / counted | route |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s, r in sorted(c["rows"].items()):
        lines.append(f"| {s} | {r['exposable']} | {r['aimed']} | {r['natural_planned']} | {r['realised']} | {r['measurable']} | {r['counted']} / {r['target']} | "
                     f"{r['calls']} | {r['manifestations']} | {r['paid_for_usd']} | {r['usd_per_counted'] or '-'} | {r['route']} |")
    lines += ["", "Routes: tool backlog (no executable step) · planner placement (never placed, or placed and never lands) · template backlog "
              "(lands, no designed item) · cost flag (cost to target above budget) · next batch."]
    f = out / "COVERAGE_CONTROL.md"; f.write_text("\n".join(lines) + "\n"); (out / "COVERAGE_CONTROL.json").write_text(json.dumps(c, indent=1))
    return f


def sample_calls(out: Path, n_acc: int = 5, n_rej: int = 3) -> Path:
    """SAMPLE_CALLS.md: accepted and rejected synthetic calls, spread over language x direction, with planted conditions, gate
    results and the turns as the trace stores them (said / recognised / agent). Deterministic choice (sorted by plan id)."""
    led = json.loads((out / "ledger.json").read_text()); acc_ids = {c["plan_id"] for c in led["calls"]}
    why = {}                                                        # the ledger's reasons: every gate, incl. those run after the call file
    for r in led.get("rejected") or []:
        why.setdefault(r["plan_id"], []).append(f"{r['gate']}: " + " || ".join(r["reasons"]))
    cs = _calls(out)
    def spread(pool, n):
        pick, seen = [], set()
        for c in sorted(pool, key=lambda c: c["plan"]["plan_id"]):
            k = (c["plan"]["language"], c["plan"]["direction"])
            if k not in seen: pick.append(c); seen.add(k)
        for c in sorted(pool, key=lambda c: c["plan"]["plan_id"]):
            if len(pick) >= n: break
            if c not in pick: pick.append(c)
        return pick[:n]
    acc = spread([c for c in cs if c["plan"]["plan_id"] in acc_ids], n_acc); rej = spread([c for c in cs if c["plan"]["plan_id"] not in acc_ids], n_rej)
    L = ["# SAMPLE_CALLS (synthetic v2 calls; no production text)", ""]
    for title, group in (("Accepted", acc), ("Rejected", rej)):
        L += [f"## {title} ({len(group)})", ""]
        for c in group:
            p = c["plan"]; L += [f"### {p['plan_id']} · {p['language']} · {p['direction']} · {p['archetype']} · {(p.get('frame_unit') or {}).get('unit')}",
                                 f"- Planted: {', '.join(x['condition'] + ' -> ' + x['sub_axis'] for x in p.get('conditions') or []) or 'none (naturalistic)'}",
                                 (f"- Result: REJECTED -- {' ; '.join(why[p['plan_id']])}" if p["plan_id"] in why else
                                  "- Result: accepted (all gates passed)" if p["plan_id"] in acc_ids else
                                  f"- Gates: {json.dumps(c.get('gates') or {}, ensure_ascii=False)}"), ""]
            for e in c["trace"]["events"]:
                t = e["type"]
                if t == "agent_generated" and (e.get("raw_text") or "").strip(): L.append(f"- **agent**: {e['raw_text']}")
                elif t == "customer_speech": L.append(f"- **caller (said)**: {e.get('reference_text') or e.get('text') or ''}")
                elif t == "stt_final": L.append(f"  - recognised: {e.get('text') or ''}" + (f"  _(STT error: {', '.join(x.get('type', '?') for x in e['stt_errors'])})_" if e.get("stt_errors") else ""))
                elif t == "no_input": L.append("- _(no input)_")
                elif t == "tts_interrupted": L.append("  - _(agent cut off by the caller)_")
                elif t == "tool_call": L.append(f"- `tool` {e.get('tool_name')}({json.dumps(e.get('arguments'), ensure_ascii=False)[:120]})")
                elif t == "tool_error": L.append(f"  - `error` {json.dumps(e.get('error'), ensure_ascii=False)[:100]}")
            L.append("")
    f = out / "SAMPLE_CALLS.md"; f.write_text("\n".join(L)); return f
