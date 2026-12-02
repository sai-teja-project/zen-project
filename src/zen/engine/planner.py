"""Adaptive coverage planner (weighted greedy with smoothed yields and exploration).

score(candidate) = [ Σ_t deficit_t · p(s,t) + business_deficit(s) + language_deficit(l) ] · P(accept | s)
p(s,t) = (prior·k + realised(s,t)) / (k + accepted(s))  with k = 3 (prior from the opportunity map: history or hints)
Diagnostic candidates exist only for targets with a lever; their p is the lever-assisted prior (counted only when the
target is later realised). After each pick the targets' deficits are reduced virtually (in-flight accounting), so a
round does not pile onto one deficit. With probability `exploration` a pick goes to the least-sampled scenario x
language instead. A scenario whose attempts keep failing loses weight through P(accept)."""
from __future__ import annotations

import collections

import random
from typing import Any

from zen.engine.feasibility import feasibility, scenarios_of
from zen.engine.ledger import RunLedger
from zen.engine.opportunities import opportunity_map
from zen.engine.spec import DatasetSpec

K = 3.0


def deficits(spec: DatasetSpec, led: RunLedger, feas: dict[str, Any]) -> dict[tuple[str, str | None], float]:
    ev = led.evaluation(); ok = {t["sub_axis"] for t in feas["targets"] if t["status"] == "feasible"}; out = {}
    for t in spec.evaluation:
        if t.sub_axis not in ok:
            continue
        if t.per_language:
            for l in spec.languages:
                have = ev["parents_per_sub_axis_language"].get(t.sub_axis, {}).get(l, 0)
                if have < t.min_validated: out[(t.sub_axis, l)] = float(t.min_validated - have)
        else:
            have = ev["parents_per_sub_axis"].get(t.sub_axis, 0)
            if have < t.min_validated: out[(t.sub_axis, None)] = float(t.min_validated - have)
    return out


def business_deficits(spec: DatasetSpec, led: RunLedger, scs: list[str]) -> dict[str, dict[str, Any]]:
    """Per archetype: shortfall of REALISED catalogue scenarios, full compositions and composition transitions (from
    signed receipts via evaluation.business_path), not of planned calls. Also the archetype's realisation rate, so
    configurations that keep failing to realise their composition lose priority (the deficit stays open)."""
    from zen.registries.domain import load_scenarios
    arch = load_scenarios(spec.industry); real = led.business()["realised"]
    rs, rt = real["scenarios"], real["transitions"]
    need_s = spec.business.get("min_realised_per_scenario", 1); need_c = spec.business.get("min_full_compositions", 1)
    need_t = spec.business.get("min_realised_per_transition", 1)
    out = {}
    for s in scs:
        from zen.domain.composition import conflicts as _conf, contract as _contract
        cc = _contract(arch[s]); conf = [x for x in _conf(spec.industry, arch[s]) if x["severity"] == "infeasible"]
        # required + every alternative branch is a scenario to realise ACROSS calls; optional never a deficit
        planned = cc["required"] + [x for b in cc["alternatives"] for x in b if x not in cc["required"]]
        full = real["composition_realisation"].get(s, {}).get("full", 0)
        tried = sum(real["composition_realisation"].get(s, {}).values())
        d_sc = {x: max(0, need_s - rs.get(x, 0)) for x in planned}
        # scenarios attempted (their tools used) but never realised in >= n calls: likely a realisation-rule or
        # domain-design conflict, not a sampling shortfall -> excluded from allocation, kept open and reported
        n_stall = (spec.allocation or {}).get("stall_attempted_after")
        unreal = []
        if n_stall and arch[s].composite:
            dg = diagnose(spec, led, s)
            unreal = [x for x, v in dg.items() if v["class"] == "attempted_not_realised" and v["attempted"] >= n_stall]
        d_tr = {f"{a} -> {b}": max(0, need_t - rt.get(f"{a} -> {b}", 0)) for a, b in cc["sequence"]}
        d_c = max(0, need_c - full) if arch[s].composite else 0
        # stalled only when EVERY circumstance family that could realise the missing scenarios has stalled (or none
        # exists); a poorly performing family is replaced by another, not allowed to suppress the composition
        stalled = False
        if arch[s].composite and full == 0 and tried >= spec.business.get("stall_after", 6):
            dg = diagnose(spec, led, s)
            stalled = not any(v["remedy"] for v in dg.values() if v["class"] == "never_attempted")
        alloc_sc = {x: v for x, v in d_sc.items() if x not in unreal}
        alloc_tr = {k: v for k, v in d_tr.items() if not any(u in k for u in unreal)}
        if conf:                                    # infeasible composition requirement detected BEFORE allocation
            bad = {x for c_ in conf for x in c_["scenarios"]}
            alloc_tr = {k: v for k, v in alloc_tr.items() if not all(x in bad for x in k.split(" -> "))}
        out[s] = {"scenarios": d_sc, "transitions": d_tr, "full_composition": d_c,
                  "unrealisable_suspected": unreal, "composition_semantics": cc["semantics"], "composition_conflicts": conf,
                  # what allocation uses: deficits that new calls could plausibly realise
                  "total": sum(alloc_sc.values()) + sum(alloc_tr.values()) + (0 if (unreal or conf) else d_c),
                  "total_open": sum(d_sc.values()) + sum(d_tr.values()) + d_c,
                  "realisation_rate": (full + 1) / (tried + 2), "attempted": tried, "full": full,
                  # repeatedly unrealised composition: stop allocating to its business deficit (kept open and reported);
                  # the remedy is a different configuration or a diagnostic lever, not more of the same calls
                  "stalled": stalled}
    return out


def _tokens(t: str) -> set[str]:
    import re
    return {w for w in re.findall(r"[a-z]+", (t or "").lower()) if len(w) > 3}


def diagnose(spec: DatasetSpec, led: RunLedger, s: str) -> dict[str, Any]:
    """Why does archetype s leave planned catalogue scenarios unrealised? Evidence-based classes per scenario:
    capability_missing | never_attempted (circumstances or author realisation) | attempted_not_realised (backend or
    arguments) | realised. Remedy for never_attempted: the customer circumstance family most relevant to the scenario
    (grounded customer_preconditions where available, else overlap with the catalogue scenario name)."""
    import yaml
    from zen.registries.domain import domain_dir, load_catalog, load_scenarios
    sd = load_scenarios(spec.industry)[s]
    rules = yaml.safe_load((domain_dir(spec.industry) / "realization.yaml").read_text()).get("scenarios", {})
    names = {x.id: x.name for u in load_catalog(spec.industry).use_cases for x in u.scenarios}
    calls = [a for a in led.d["accepted"] if a["scenario"] == s]
    pre = (sd.grounding or {}).get("customer_preconditions", {})
    out = {}
    for sid in sd.catalog_scenarios:
        tools = {r["tool"] for r in rules.get(sid, [])}
        realised = sum(sid in (a.get("business_path") or {}).get("realised_scenarios", []) for a in calls)
        attempted = sum(any(t in (a.get("tool_path") or "") for t in tools) for a in calls)
        if not tools or not tools <= set(sd.tools):
            cls = "capability_missing"
        elif realised:
            cls = "realised"
        elif attempted:
            cls = "attempted_not_realised"
        else:
            cls = "never_attempted"
        fam = {}
        for r in sd.customer_reasons:
            n = sum(a.get("customer_reason") == r for a in calls)
            ok = sum(a.get("customer_reason") == r and sid in (a.get("business_path") or {}).get("realised_scenarios", []) for a in calls)
            rel = len(_tokens(r) & (_tokens(names.get(sid, "")) | {w for t in pre.get(sid, []) for w in _tokens(t)}))
            fam[r] = {"calls": n, "realised": ok, "relevance": rel,
                      "stalled": n >= spec.business.get("stall_after", 6) and ok == 0}
        best = max((r for r in fam if not fam[r]["stalled"]), key=lambda r: (fam[r]["relevance"], -fam[r]["calls"]), default=None)
        out[sid] = {"class": cls, "calls": len(calls), "attempted": attempted, "realised": realised, "families": fam,
                    "remedy": ({"customer_reason": best} if cls == "never_attempted" and best and fam[best]["relevance"] > 0 else None)}
    return out


def plan_round(spec: DatasetSpec, led: RunLedger, n: int, rng: random.Random) -> list[dict[str, Any]]:
    om = opportunity_map(spec.industry); feas = feasibility(spec); scs = scenarios_of(spec)
    y = led.yields(); bus = led.business(); div = led.diversity()
    defs = deficits(spec, led, feas)
    tot = max(1, len(led.d["accepted"]))
    picks = []; picked_sc: dict[str, int] = {}
    cnt_sc = dict(bus["calls_per_scenario"]); cnt_lang = dict(div["languages"]); cnt_mode = dict(div["modes"])
    bdefs = business_deficits(spec, led, scs)
    for _ in range(n):
        # mode by share deficit
        mode = min(spec.mode_shares, key=lambda m: (cnt_mode.get(m, 0) + 1e-9) / max(spec.mode_shares[m], 1e-9))
        cands = []
        al = spec.allocation or {}
        share = al.get("max_scenario_share")
        for s in scs:
            if share and cnt_sc.get(s, 0) + 1 > share * spec.budget.max_calls_accepted:
                continue                                  # configured diversity cap reached
            acc_p = (y["accepted"][s] + 1) / (y["attempts"][s] + 2)
            dim = (1 + cnt_sc.get(s, 0)) ** float(al.get("diminishing_returns") or 0)   # diminishing returns per family
            # realised business deficit, discounted by how often this configuration actually realises its composition,
            # plus the outcome-diversity deficit; in-flight picks this round reduce it virtually
            # outcome-diversity deficit: discounted by this round's picks, and stalled when n calls of the scenario
            # produced no new outcome (the configuration space may not allow one: reported, not forced)
            odef = max(0, spec.business.get("min_distinct_outcomes_per_scenario", 1) - len(bus["outcomes_per_scenario"].get(s, [])))
            n_st = al.get("stall_attempted_after")
            if odef and n_st and y["accepted"][s] >= n_st:
                odef = 0
            bdef = (0 if bdefs[s]["stalled"] else bdefs[s]["total"] * bdefs[s]["realisation_rate"] / (1 + picked_sc.get(s, 0))) + \
                   odef / (1 + picked_sc.get(s, 0))
            for l, w in spec.languages.items():
                ldef = max(0.0, w * (tot + len(picks) + 1) - cnt_lang.get(l, 0))
                targets = [None]
                if mode == "diagnostic":
                    targets = [t for (t, tl) in defs if (tl in (None, l)) and om[t]["diagnostic_levers"] and
                               (not om[t]["faults"] or s in om[t]["faults"]) and om[t]["compatible"][s]["prior"] >= 0.05] or [None]
                for tg in targets:
                    gain = 0.0
                    for (t, tl), dv in defs.items():
                        if tl not in (None, l):
                            continue
                        prior = om[t]["compatible"][s]["prior"]
                        if tg == t:
                            prior = min(0.9, prior * 2 + 0.2)  # lever-assisted
                        p = (prior * K + y["realised"][(s, t)]) / (K + y["accepted"][s])
                        gain += dv * p
                    score = ((gain + bdef) / dim + 0.5 * ldef) * acc_p
                    cands.append((score, s, l, tg))
        if not cands:
            break
        if rng.random() < spec.exploration:
            s, l = min(((s, l) for s in scs for l in spec.languages), key=lambda x: (cnt_sc.get(x[0], 0), cnt_lang.get(x[1], 0), rng.random()))
            pick = {"scenario": s, "language": l, "mode": "naturalistic", "target": None, "why": "exploration"}
        else:
            cands.sort(key=lambda c: (-c[0], rng.random()))
            sc, s, l, tg = cands[0]
            pick = {"scenario": s, "language": l, "mode": mode if tg or mode == "naturalistic" else "naturalistic", "target": tg,
                    "why": f"score {sc:.2f}" + (f"; diagnostic lever for {tg}" if tg else "")}
        pick["business_deficit"] = {"total": bdefs[pick["scenario"]]["total"], "realisation_rate": round(bdefs[pick["scenario"]]["realisation_rate"], 2)}
        sd_calls = sum(a["scenario"] == pick["scenario"] for a in led.d["accepted"])
        if bdefs[pick["scenario"]]["total"] and sd_calls >= spec.business.get("diagnose_after", 3):
            dg = diagnose(spec, led, pick["scenario"])
            fix = next(((sid, v) for sid, v in dg.items() if v["remedy"]), None)
            if fix:                                 # reconfigure the circumstances, not the dialogue
                pick["customer_reason"] = fix[1]["remedy"]["customer_reason"]
                pick["why"] += f"; reconfigured for unrealised {fix[0]} ({fix[1]['class']})"
            pick["diagnosis"] = {sid: v["class"] for sid, v in dg.items()}
        if pick["mode"] == "naturalistic" and not pick.get("customer_reason"):
            from zen.evaluation.contracts import levers as _lev
            want = [t for (t, tl), dv in defs.items() if dv > 0 and tl in (None, pick["language"]) and not om[t]["diagnostic_levers"] and _lev(t)]
            if want:                                    # make an under-covered capability likely observable, not guaranteed
                t = max(want, key=lambda x: defs[[k for k in defs if k[0] == x][0]])
                pick["circumstance"] = _lev(t)[len(picks) % len(_lev(t))]
                pick["why"] += f"; circumstance lever {pick['circumstance']} for under-covered {t}"
        picks.append(pick); picked_sc[pick["scenario"]] = picked_sc.get(pick["scenario"], 0) + 1
        cnt_sc[pick["scenario"]] = cnt_sc.get(pick["scenario"], 0) + 1; cnt_lang[pick["language"]] = cnt_lang.get(pick["language"], 0) + 1
        cnt_mode[pick["mode"]] = cnt_mode.get(pick["mode"], 0) + 1
        for key in list(defs):  # virtual in-flight credit
            t, tl = key
            if tl in (None, pick["language"]):
                defs[key] = max(0.0, defs[key] - om[t]["compatible"][pick["scenario"]]["prior"] * (2 if pick["target"] == t else 1))
    return picks


# ---- v2 planner (FINAL PLAN A4): scenario path + direction + 0-3 planted conditions aimed at in-scope sub-axes below target
def v2_targets() -> dict[str, Any]:
    import yaml
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/v2_targets.yaml").read_text())


def v2_deficits(cov: dict[str, Any], scope: list[str], T: dict[str, Any] | None = None) -> dict[tuple[str, str | None], int]:
    """(sub_axis, language | None) -> items still needed. Per-language sub-axes: target per language. Pooled: the pooled
    target plus each language's minimum. The coverage rule's min calls is checked at freeze, not planned here."""
    T = T or v2_targets(); langs = T["languages"]; per = set(T["per_language"]["sub_axes"]); out = {}
    for s in scope:
        have = cov["items"].get(s, {})
        if s in per:
            for l in langs:
                d = T["per_language"]["target"] - have.get(l, 0)
                if d > 0: out[(s, l)] = d
        else:
            for l in langs:
                d = T["pooled"]["min_per_language"] - have.get(l, 0)
                if d > 0: out[(s, l)] = d
            d = T["pooled"]["target"] - sum(have.values())
            if d > 0: out[(s, None)] = max(d, 0)
    return out


def met(cov: dict[str, Any], scope: list[str], T: dict[str, Any] | None = None) -> set[str]:
    T = T or v2_targets(); d = v2_deficits(cov, scope, T)
    return {s for s in scope if not any(k[0] == s for k in d)}


def pair_deficits(pairs: dict[str, Any], m: dict[str, Any], T: dict[str, Any]) -> set[tuple[str, str, str]]:
    """L3 pairwise covering cells still at 0: (sub_axis, dim, value) for dim in use_case (where the exposure map has a step),
    direction, language."""
    out = set()
    for a in m["archetypes"].values():
        for x in a["steps"]:
            for uc in a["use_cases"]:
                if not pairs.get(f"{x['sub_axis']}|use_case|{uc}"): out.add((x["sub_axis"], "use_case", uc))
            if not pairs.get(f"{x['sub_axis']}|direction|{a['direction']}"): out.add((x["sub_axis"], "direction", a["direction"]))
    for s in m["in_scope"]:
        for l in T["languages"]:
            if not pairs.get(f"{s}|language|{l}"): out.add((s, "language", l))
    return out


GIVES = ("caller_act:gives_key", "caller_act:gives_arguments")


FAULT_KINDS = {"read": ["http_500", "http_4xx_reason", "empty_result", "partial_result", "schema_mismatch"],
               "mutating": ["timeout_before_commit", "http_4xx_reason"]}


def fault_kind(tool: str, k: int) -> str:
    from zen.registries.domain import load_tools
    t = load_tools("automotive").get(tool)
    pool = FAULT_KINDS["mutating" if t and t.mutating else "read"]
    return pool[k % len(pool)]


def _params(tool: str | None) -> list[str]:
    from zen.registries.domain import load_tools
    t = load_tools("automotive").get(tool or "")
    return list((t.parameters or {}).keys()) if t else []


def circumstances() -> dict[str, Any]:
    import yaml
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/sampling/circumstances_v1.yaml").read_text())


def draw_circumstance(C: dict, counts: dict, arch_counts: dict, arch: str, dirn: str, lang: str, n: int, n_arch: int, rng) -> dict:
    """circumstances/1: one weighted draw among the circumstances that apply and are under their cap (batch share, or per
    archetype for per_archetype ones). 'none' is always available. The text is filled (weekday; third party name from the call
    language's pool, gender from the relation)."""
    ok = []
    for c in C["pool"]:
        if c.get("archetypes") and arch not in c["archetypes"]: continue
        if arch in (c.get("not_archetypes") or []): continue
        if c.get("directions") and dirn not in c["directions"]: continue
        if c.get("cap") is not None:
            if c.get("per_archetype"):
                if arch_counts.get((arch, c["id"]), 0) + 1 > c["cap"] * max(n_arch, 1): continue
            elif counts.get(c["id"], 0) + 1 > c["cap"] * n: continue
        ok.append(c)
    c = rng.choices(ok, weights=[x["weight"] for x in ok])[0]
    out = {"id": c["id"], "text": c.get("text"), "weights_source": C.get("weights_source")}
    if out["text"] and "{weekday}" in out["text"]:
        out["weekday"] = rng.choice(C["weekdays"]); out["text"] = out["text"].replace("{weekday}", out["weekday"])
    if out["text"] and "{relative}" in out["text"]:
        from zen.simulation.name_slots import _pool
        rel = rng.choice(C["relations"]); g = "male" if rel in ("brother", "father", "husband", "son") else "female"
        f, l = rng.choice(_pool(lang)[g]); out.update(relation=rel, relative=f"{f} {l}".strip(), relative_gender=g)
        out["text"] = out["text"].replace("{relative}", out["relative"]).replace("{relation}", rel)
    return out


# ---- plant-cap/1 (v2.5 A9, owner 2026-11-28) ----
DROPPED_CALLER_TURNS = 5   # expected caller turns of a dropped/short call: production all-calls median (realism_reference_goodcalls_v1
                           # all_calls_for_contrast.customer_turns_per_call = 5); a plant after it would never be reached
SHORT_OUTCOMES = {"dropped_or_incomplete", "declined_or_not_interested"}
DROP_EVENTS = ("call_event:line_drop", "call_event:hangup", "call_event:customer_hangup")


UNKNOWABLE_PLANTS = {"caller_act:ambiguous_value:workshop_id", "stt_confusion:workshop_id", "caller_act:gives_key:workshop_id"}  # customers don't know workshop codes
OPTIONAL_TOOLS = {"send_document", "send_quotation", "schedule_callback", "transfer_to_human"}   # end-of-call tools: never a fault plant


def plant_cap(plan: dict) -> list[str]:
    """At most 1 plant on a call with a dropped or short outcome, at most 2 otherwise; none after the dropped call's expected length.
    Mutates plan["conditions"]; returns the dropped conditions (recorded in plan["dropped_plant_cap"])."""
    conds = list(plan.get("conditions") or [])
    short = plan.get("outcome_planned") in SHORT_OUTCOMES or any(c["condition"] in DROP_EVENTS for c in conds)
    keep = [c for c in conds if not (short and (c.get("caller_turn") or 0) > DROPPED_CALLER_TURNS)]
    drop_ev = [c for c in keep if c["condition"] in DROP_EVENTS]
    others = [c for c in keep if c["condition"] not in DROP_EVENTS]
    keep = (others[:1] + drop_ev[:1])[: (2 if drop_ev else 1)] if short else keep[:2]
    gone = [c["condition"] for c in conds if c not in keep]
    plan["conditions"] = keep
    if gone: plan.setdefault("dropped_plant_cap", []).extend(gone)
    if not keep and conds: plan["mode"] = "naturalistic"
    return gone


def plan_v2(cov: dict[str, Any], outcomes: dict[str, int], n: int, seed: int, yields: dict[str, float] | None = None,
            units_done: dict[str, int] | None = None, pairs: dict[str, Any] | None = None, clean_share: float | None = None,
            exclude: list[str] | None = None, exclude_outcomes: list[str] | None = None) -> list[dict[str, Any]]:
    """n call plans. Deterministic for (cov, outcomes, n, seed). Each plan: archetype, direction, language, planned outcome
    (production mix deficit), and up to max_conditions planted conditions on distinct caller-turn slots >= min_turn_gap
    apart, one target sub-axis per slot. 'none'-condition sub-axes are not planted (they arise in ordinary calls).
    yields: optional measured usable rate per sub-axis (Phase B); a sub-axis at target is never planted."""
    import hashlib
    from zen.engine.exposure import build
    from zen.simulation.realism_gate import OUTCOMES, production_mix
    T = v2_targets(); m = build(); scope = m["in_scope"]; P = T["planting"]
    defs = v2_deficits(cov, scope, T); oc = dict(outcomes); mix = production_mix(); plans = []; done_u = dict(units_done or {})
    lang_need = {l: sum(v for (s, ll), v in defs.items() if ll == l) for l in T["languages"]}
    C = circumstances(); c_counts: dict = {}; c_arch: dict = {}; arch_cnt: dict = {}
    h = lambda *x: int(hashlib.sha256("|".join(map(str, (seed,) + x)).encode()).hexdigest()[:8], 16)
    for k in range(n):
        lang_cnt = collections.Counter(p_["language"] for p_ in plans)       # call-spec section 3: languages balanced (each >= 45%)
        lang = min(T["languages"], key=lambda l: (lang_cnt[l], -lang_need[l], h(k, l)))
        def need(s):                                     # fraction of the target still missing (comparable across target kinds)
            if s in T["per_language"]["sub_axes"]:
                return defs.get((s, lang), 0) / T["per_language"]["target"]
            return max(defs.get((s, lang), 0) / T["pooled"]["min_per_language"], defs.get((s, None), 0) / T["pooled"]["target"])
        def score(a):
            st = m["archetypes"][a]["steps"]; planted = {x["sub_axis"] for x in st if x["condition"] != "none" and need(x["sub_axis"]) > 0}
            free = {x["sub_axis"] for x in st if x["condition"] == "none" and need(x["sub_axis"]) > 0}
            y = yields or {}
            return sum(need(s) * y.get(s, 1.0) for s in planted) + 0.5 * sum(need(s) * y.get(s, 1.0) for s in free)
        from zen.engine.frame import caller, pick_unit                 # L1 frame unit (catalog only), L4 caller
        # call-spec section 3 (2026-11-27): archetype floor (>= 2 per 40 for every executable archetype) and cap (<= 20%);
        # excluded archetypes are never planned (caps are measured against the real batch)
        execs = sorted(a_ for a_ in m["archetypes"] if a_ not in (exclude or []))
        floor_k = max(1, round(2 * n / 40)); cap_k = max(1, int(0.20 * n))
        import yaml as _y
        from zen.paths import PROMPTS as _P
        _ml = _y.safe_load((_P.parent / "registries/sampling/model_locked_archetypes.yaml").read_text())
        locked = {a_ for L in (_ml.get("locked") or {}).values() for a_ in L}; lock_k = int(_ml.get("combined_cap", 1.0) * n)
        lock_full = sum(arch_cnt.get(a_, 0) for a_ in locked) >= lock_k
        execs_open = [a_ for a_ in execs if not (lock_full and a_ in locked and arch_cnt.get(a_, 0) >= floor_k)]
        under = [a_ for a_ in execs if arch_cnt.get(a_, 0) < floor_k]
        slots_left = n - k
        unit = None
        if under and len(under) * floor_k - sum(arch_cnt.get(a_, 0) for a_ in under) >= slots_left:
            arch = under[h(k, "floor") % len(under)]
        else:
            for tries in range(60):
                u = pick_unit(k * 61 + tries, seed, done_u)
                if u["archetype"] in execs_open and arch_cnt.get(u["archetype"], 0) < cap_k: unit = u; break
            arch = unit["archetype"] if unit else min(execs_open, key=lambda a_: (arch_cnt.get(a_, 0), h(k, a_)))
        if unit is None:
            from zen.engine.frame import frame as _frame
            cand = [u for u in _frame()["units"] if u["archetype"] == arch] or [pick_unit(k, seed, done_u)]
            unit = dict(cand[h(k, "unit") % len(cand)], why="spec floor/cap")
        done_u[unit["unit"]] = done_u.get(unit["unit"], 0) + 1; arch_cnt[arch] = arch_cnt.get(arch, 0) + 1
        pd = pair_deficits(pairs or {}, m, T); ucs = m["archetypes"][arch]["use_cases"]; dirn = m["archetypes"][arch]["direction"]
        pair_bonus = lambda s_: 0.25 * sum(1 for (a_, dim, v) in pd if a_ == s_ and ((dim == "use_case" and v in ucs) or (dim == "direction" and v == dirn) or (dim == "language" and v == lang)))
        steps = [x for x in m["archetypes"][arch]["steps"] if x["condition"] != "none" and need(x["sub_axis"]) > 0
                 and not (x["condition"].startswith("tool_fault:") and x["condition"][11:] in OPTIONAL_TOOLS)   # owner item 11
                 and x["condition"] not in UNKNOWABLE_PLANTS]                                                   # owner B3 review 9
        steps.sort(key=lambda x: (-(need(x["sub_axis"]) + pair_bonus(x["sub_axis"])), h(k, x["sub_axis"], x["condition"])))
        cap = P["max_conditions_per_call"]
        if k % 10 in (1, 4, 7): cap = 0                    # call-spec section 3: exactly 3 in 10 naturalistic (25-35%), production outcome mix
        if clean_share is not None and clean_share < 0.25: cap = max(0, cap - 1)      # L2: steer the clean share to 30% +/- 5
        if clean_share is not None and clean_share > 0.35: cap = P["max_conditions_per_call"]
        chosen, seen, keyed, confused = [], set(), set(), set()
        for x in steps:
            if x["sub_axis"] in seen or len(chosen) >= cap: continue
            if x["condition"] in GIVES:                  # owner, 2026-11-26: never gives_key AND gives_arguments for one lookup
                t_ = x["step"].split(":", 1)[1] if x["step"].startswith("tool:") else None
                if t_ in keyed: continue
                if set(_params(t_)) & confused: continue    # 2026-11-27 (P801-001): the caller would repeat the confused value
                keyed.add(t_)
            if x["condition"].startswith("stt_confusion:"):
                prm = x["condition"].split(":", 1)[1]
                if any(prm in _params(t) for t in keyed): continue
                confused.add(prm)
            seen.add(x["sub_axis"]); chosen.append(x)
        conds = [{"sub_axis": x["sub_axis"], "condition": x["condition"], "precondition": x["precondition"], "locator": x["locator"],
                  "caller_turn": 2 + i * P["min_turn_gap"], "tool": x["step"].split(":", 1)[1] if x["step"].startswith("tool:") else None}
                 for i, x in enumerate(chosen)]
        for c in conds:                                  # fault-kinds/1 (call-spec amendment 1.7): the kind of failure is drawn per plant
            if c["condition"].startswith("tool_fault:"):
                c["fault_type"] = fault_kind(c["condition"][11:], h(k, c["condition"], "fault"))
            if c["condition"].startswith("stt_confusion:"):   # A04.S01 (amendment 1.7): digit, word-boundary, or number-scale (amounts) errors
                prm = c["condition"].split(":", 1)[1]
                pool = ["digit", "word_boundary"] + (["number_scale"] if any(x in prm for x in ("amount", "km", "price")) else [])
                c["confusion_type"] = pool[h(k, c["condition"], "ctype") % len(pool)]
        if conds:                                        # decision 4: diagnostic calls reach their planted boundaries; no forced outcome
            outcome = None
        else:                                            # naturalistic calls follow the production outcome mix
            tot = sum(oc.values()) + 1
            # plan-outcomes/1 (owner 2026-11-30, GOLD-T5): excluded outcomes are never planned (planned drops are tested separately)
            outcome = max([o for o in OUTCOMES if o not in (exclude_outcomes or ())],
                          key=lambda o: (mix[o] * tot - oc.get(o, 0), -h(k, o)))
            oc[outcome] = oc.get(outcome, 0) + 1
        if not conds:                                    # a naturalistic call still takes its turn in the language balance
            lang_need[lang] = max(0, lang_need[lang] - 1)
        for c in conds:                                  # in-flight credit: one expected item per planted condition
            for key in ((c["sub_axis"], lang), (c["sub_axis"], None)):
                if key in defs: defs[key] = max(0, defs[key] - 1)
            lang_need[lang] = max(0, lang_need[lang] - 1)
        natural = {}
        if not conds:                                    # production-rates/1 (L1, R5): naturalistic calls carry events at their measured rates
            from zen.engine.production_rates import NATURAL_TEXT, rates_for
            R_ = rates_for(arch); import random as _rn; rr = _rn.Random(f"{seed}|natural|{k}")   # situation-patterns/1: per use case
            natural = {e: R_[e]["source"] for e in NATURAL_TEXT if e in R_ and rr.random() < R_[e]["share"]}
        import random as _r                               # circumstances/1: drawn per call, capped, recorded in the plan
        arch_n = sum(1 for p in plans if p["archetype"] == arch) + 1
        circ = draw_circumstance(C, c_counts, c_arch, arch, m["archetypes"][arch]["direction"], lang, n, arch_n, _r.Random(f"{seed}|circ|{k}"))
        c_counts[circ["id"]] = c_counts.get(circ["id"], 0) + 1; c_arch[(arch, circ["id"])] = c_arch.get((arch, circ["id"]), 0) + 1
        plans.append({"plan_id": f"P{seed}-{k:03d}", "archetype": arch, "direction": m["archetypes"][arch]["direction"], "language": lang,
                      "mode": "diagnostic" if conds else "naturalistic", "outcome_planned": outcome, "conditions": conds,
                      "frame_unit": {x: unit[x] for x in ("unit", "kind", "flow", "scenarios", "use_case", "why")},
                      "caller": caller(seed, f"P{seed}-{k:03d}", arch), "circumstance": circ, "natural_events": natural})
    for p_ in plans: plant_cap(p_)                    # v2.5 A9
    return plans
