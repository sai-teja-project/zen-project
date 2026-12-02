"""REF-2 build (owner 2026-11-30; no API spend; code only). Reads the private pool (~/zen_private_prod/ref2/pool.jsonl, built by
~/zen_private_prod/ref2/build_pool.py from the local production extracts) and writes ONLY counts and aggregates to
registries/linguistic/production_aggregates/*_v2.json. No call text is printed or written outside ~/zen_private_prod.

Steps:
1. Slices = language (hi, ta) x domain. Each slice is sampled up to SAMPLE_CAP calls, stratified by (month, direction, scenario) where
   the extract has them (proportional allocation, fixed seed); the real available counts are reported.
2. Good-call rules ref2-good-call/1 (src/zen/evaluation/ref2_rules.py, committed before any result): per rule, how many calls fail it
   on its own, and how many it removes in sequence. "all" keeps every sampled call.
3. ref2-metrics/1 aggregates with 95% bootstrap CIs by call, for good and all, per slice. Slice status by good-call count:
   0 -> "0 good calls: no production reference" (no aggregate, no substitute); 1-29 -> "low-n: indicative only" (aggregates with
   their wide CIs, never pass/fail); >= 30 -> normal. "all calls (unfiltered)" is reported separately and is never a reference.
4. Reference per language for GOLD-T3: automotive if >= 30 good calls; otherwise (owner rule) all service-domain calls of that language.
   Fallback (owner rule): each statistic is compared across the domains PRESENT in that language (every domain with >= 1 good
   call): all 95% CIs overlap -> "domain-stable", pooled value; otherwise "domain-sensitive, no automotive evidence", the closest
   domain (by which Hindi counterpart is nearest Hindi automotive) with a x2 tolerance, excluded from pass/fail. The Hindi stability
   result is recorded next to it as a check. Identity and consent rates are policy-governed: never pass/fail.
Usage: ref2_build.py [--B 1000]"""
import collections, json, random, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
POOL = Path.home() / "zen_private_prod/ref2/pool.jsonl"
OUT = REPO / "registries/linguistic/production_aggregates"
SAMPLE_CAP = 200; SEED = 2026; LANGS = ("hi", "ta"); MIN_N = 30; MIN_UNITS = 20   # a statistic on < 20 turns/units is report-only
POLICY_GOVERNED = {"q_kind_rate.identity", "q_kind_rate.consent", "q_kind_rate.safety"}   # correct behaviour (identity, consent, safety; read-backs sit in missing_value) = scenario policy, not production
SERVICE = {"automotive", "real_estate", "dental_health", "education", "finance", "ecommerce_delivery"}   # labelled service domains


LOW = "low-n: indicative only"; ZERO = "0 good calls: no production reference"


def status(n): return ZERO if n == 0 else LOW if n < MIN_N else "normal"


def stratified(calls, cap, seed):
    if len(calls) <= cap: return list(calls)
    r = random.Random(seed); strata = collections.defaultdict(list)
    for c in calls: strata[(c.get("month"), c.get("direction"), c.get("scenario") not in (None, "none"))].append(c)
    out = []
    for k, v in sorted(strata.items(), key=lambda kv: str(kv[0])):
        r.shuffle(v); out += v[:max(1, round(cap * len(v) / len(calls)))]
    r.shuffle(out); return out[:cap]


def main(B=1000):
    from zen.evaluation import ref2_metrics as M
    from zen.evaluation.ref2_rules import RULES, VERSION as RV, evaluate
    pool = collections.defaultdict(list); avail = collections.Counter(); strata_avail = collections.defaultdict(collections.Counter)
    for ln in open(POOL, encoding="utf-8"):
        c = json.loads(ln)
        if c["language"] not in LANGS: continue
        avail[(c["language"], c["domain"])] += 1
        if c["domain"] in SERVICE:
            pool[(c["language"], c["domain"])].append(c)
            strata_avail[f"{c['language']}/{c['domain']}"].update([f"month={c.get('month')}", f"direction={c.get('direction')}",
                                                                    f"scenario={'yes' if c.get('scenario') not in (None, 'none') else 'no'}"])
    slices = {}; rules_report = {}
    for (lang, dom), calls in sorted(pool.items()):
        smp = stratified(calls, SAMPLE_CAP, SEED); label = f"{lang}/{dom}"
        ev = [(c, evaluate(c["turns"], c.get("duration"), c.get("outcome"))) for c in smp]
        alone = {n: sum(1 for _, e in ev if not e[n]) for n, _ in RULES}
        seq = {}; left = list(ev)
        for n, _ in RULES:
            before = len(left); left = [x for x in left if x[1][n]]; seq[n] = before - len(left)
        r5 = collections.Counter(str(e["R5_outcome_not_failed_or_angry"]) for _, e in ev)
        good = [c for c, e in ev if e["good"]]
        rules_report[label] = {"available": len(calls), "sampled": len(smp), "removed_alone": alone, "removed_in_sequence": seq,
                               "R5_outcome": {"not_applicable_no_field": r5.get("None", 0), "failed": r5.get("False", 0)},
                               "good": len(good), "status": status(len(good))}
        fg = [M.features(c["turns"]) for c in good]; fa = [M.features(c["turns"]) for c, _ in ev]
        slices[label] = {"source_slice": label, "status": status(len(good)),
                         "good": ({**M.aggregate(fg, B), "label": "good calls (reference)" if len(good) >= MIN_N else f"good calls ({LOW}; never pass/fail)"}
                                  if len(good) else {"n_calls": 0, "label": ZERO}),
                         "all": {**M.aggregate(fa, B), "label": "all calls (unfiltered): NOT a reference"}}
        print(label, "available", len(calls), "sampled", len(smp), "good", len(good), status(len(good)), flush=True)
    # domain stability + reference per language
    ref = {}
    stab_hi = {}
    for lang in LANGS:
        doms = [l for l, s in slices.items() if l.startswith(lang + "/") and s["status"] == "normal"]
        auto = f"{lang}/automotive"
        auto_ok = auto in slices and slices[auto]["status"] == "normal"
        stat_names = sorted({k for l in doms for k in slices[l]["good"].get("stats", {})})
        stab = {}
        for k in stat_names:
            vals = [slices[l]["good"]["stats"].get(k) for l in doms]
            ok = [M.overlap(a, b) for i, a in enumerate(vals) for b in vals[i + 1:]]
            stab[k] = None if len(doms) < 2 or any(o is None for o in ok) else all(ok)
        if lang == "hi": stab_hi = stab
        if auto_ok:
            ref[lang] = {"basis": auto, "fallback": False, "domains_compared": doms,
                         "stats": {k: {**v, "source_slice": auto, "n_calls": slices[auto]["good"]["n_calls"], "label": "automotive",
                                       "domain_stable": stab.get(k), "domains_compared": {l: slices[l]["good"]["n_calls"] for l in doms},
                                       "use_in_pass_fail": (v.get("n_units") or 0) >= MIN_UNITS} for k, v in slices[auto]["good"]["stats"].items()}}
            continue
        # fallback (owner rule): all service-domain calls of the language. Each statistic is compared across the domains PRESENT
        # (every domain of the language with >= 1 good call); all pairwise 95% CIs overlap -> "domain-stable", pooled value; otherwise
        # "domain-sensitive, no automotive evidence", closest domain with a x2 tolerance, excluded from pass/fail.
        present_any = [l for l, sl in slices.items() if l.startswith(lang + "/") and sl["good"].get("n_calls", 0) > 0]
        # owner: a slice with < 30 good calls is never used in any pass/fail criterion, so it cannot establish domain stability
        # either (stability makes a statistic pass/fail-eligible). Stability is tested only between domains with >= 30 good calls;
        # the literal reading (all domains present) is recorded next to it for the owner's decision.
        present = [l for l in present_any if slices[l]["good"]["n_calls"] >= MIN_N]
        pooled_calls = [c for (l, d), cs in pool.items() if l == lang for c in stratified(cs, SAMPLE_CAP, SEED)]
        good = [c for c in pooled_calls if evaluate(c["turns"], c.get("duration"), c.get("outcome"))["good"]]
        agg = M.aggregate([M.features(c["turns"]) for c in good], B) if good else {"n_calls": 0}
        compared = {l: slices[l]["good"]["n_calls"] for l in present_any}
        low_partners = [l for l, n in compared.items() if n < MIN_N]
        st = {}
        for k, v in (agg.get("stats") or {}).items():
            vals = [slices[l]["good"]["stats"].get(k) for l in present]
            ok = [M.overlap(x, y) for i, x in enumerate(vals) for y in vals[i + 1:]]
            stable = None if len(present) < 2 or any(o is None for o in ok) else all(ok)
            hi_check = stab_hi.get(k)
            lv = [slices[l]["good"]["stats"].get(k) for l in present_any]
            lok = [M.overlap(x, y) for i, x in enumerate(lv) for y in lv[i + 1:]]
            literal = None if len(present_any) < 2 or any(o is None for o in lok) else all(lok)
            lit = {"domains": compared, "stable": literal, "would_be_pass_fail": bool(literal) and status(agg["n_calls"]) == "normal"
                   and (v.get("n_units") or 0) >= MIN_UNITS and k not in POLICY_GOVERNED}
            if stable:
                st[k] = {**v, "source_slice": f"{lang}/all service domains (pooled)", "n_calls": agg["n_calls"], "label": "domain-stable",
                         "domains_compared": {l: compared[l] for l in present}, "low_n_partners": low_partners, "hindi_stability_check": hi_check,
                         "literal_rule_reading": lit, "use_in_pass_fail": status(agg["n_calls"]) == "normal" and (v.get("n_units") or 0) >= MIN_UNITS}
                continue
            # closest domain: among the domains present (automotive excluded: < 30), the one whose HINDI counterpart is nearest to Hindi
            # automotive on this statistic; if no Hindi evidence, the largest present domain
            cand = [l for l in present if not l.endswith("/automotive")] or present or present_any
            hv = lambda d: ((slices.get(f"hi/{d}") or {}).get("good", {}).get("stats", {}).get(k) or {}).get("value")
            ha = hv("automotive")
            scored = [(abs(hv(l.split("/")[1]) - ha), l) for l in cand if ha is not None and hv(l.split("/")[1]) is not None
                      and slices.get("hi/" + l.split("/")[1], {}).get("status") == "normal"]
            closest = min(scored)[1] if scored else max(cand, key=lambda l: compared[l])
            base = slices[closest]["good"]["stats"].get(k) or v; ci = M.band(base)
            wide = [max(0.0, round(ci[0] - (ci[1] - ci[0]) / 2, 3)), round(ci[1] + (ci[1] - ci[0]) / 2, 3)] if ci else None   # x2 width, >= 0
            st[k] = {**base, "tolerance_ci95_x2": wide, "source_slice": closest, "n_calls": compared[closest],
                     "closest_by": "Hindi counterpart nearest Hindi automotive" if scored else "largest present domain",
                     "closest_slice_status": status(compared[closest]),
                     "label": "domain-sensitive, no automotive evidence" if stable is False else
                              "domain stability untested (fewer than two domains with >= 30 good calls), no automotive evidence",
                     "domains_compared": {l: compared[l] for l in present}, "low_n_partners": low_partners, "hindi_stability_check": hi_check,
                     "literal_rule_reading": lit, "use_in_pass_fail": False}
        ref[lang] = {"basis": f"{lang}/all service domains", "fallback": True, "automotive_good_calls": slices.get(auto, {}).get("good", {}).get("n_calls", 0),
                     "pooled_good_calls": agg["n_calls"], "domains_compared": compared, "stats": st}
    # correct behaviour comes from our scenario policies, never from production (owner): policy-governed statistics never gate
    for lang in ref:
        for k in POLICY_GOVERNED:
            if k in ref[lang]["stats"]:
                ref[lang]["stats"][k].update(policy_governed=True, use_in_pass_fail=False)
    # every aggregate carries its source slice and n
    for l, sl in slices.items():
        for side in ("good", "all"):
            for k, v in (sl[side].get("stats") or {}).items():
                v.update(source_slice=f"{l} ({'good calls' if side == 'good' else 'all calls, unfiltered: not a reference'})", n_calls=sl[side]["n_calls"])
                if side == "good" and sl[side]["n_calls"] < MIN_N: v.update(label=LOW, use_in_pass_fail=False)
    common = {"version": "ref2/2", "metrics": M.VERSION, "rules": RV, "principle": "ranges, not targets (CLAUDE.md)"}
    (OUT / "ref2_slices_v2.json").write_text(json.dumps({**common, "slices": slices}, ensure_ascii=False, indent=1))
    (OUT / "ref2_reference_v2.json").write_text(json.dumps({**common, "reference": ref}, ensure_ascii=False, indent=1))
    from zen.evaluation.question_mix import VERSION as QV
    man = {**common, "question_mix": QV, "source": "local read-only extracts of the production Mongo in ~/zen_private_prod "
           "(auto_sample, agent_sample, interactions-2026-11-20, multilingual, balanced_good_calls, good_calls); a fresh stratified Mongo "
           "pull was not possible here (no MONGODB_URI / tunnel)", "sample_cap_per_slice": SAMPLE_CAP, "seed": SEED,
           "available_hi_ta_by_domain": {f"{l}/{d}": n for (l, d), n in sorted(avail.items())}, "strata_available": strata_avail,
           "rules": rules_report, "slice_status_rule": "0 -> 0 good calls: no production reference (no substitute); 1-29 -> low-n: indicative only (never pass/fail); >= 30 -> normal. 'all' = all calls (unfiltered), never part of the reference",
           "language_detection": "script + Hindi/Marathi marker words (build_pool.py); domain: agent-level keyword vote, auto_agents.json, call_labels_v1"}
    (OUT / "ref2_manifest_v2.json").write_text(json.dumps(man, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({l: {"basis": v["basis"], "fallback": v["fallback"]} for l, v in ref.items()}))


if __name__ == "__main__":
    main(int(sys.argv[sys.argv.index("--B") + 1]) if "--B" in sys.argv else 1000)
