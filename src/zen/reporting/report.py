"""Benchmark reporting: Sub-axis -> Axis -> Overall, with uncertainty. No variant scorecard.

Weighting (explicit, WEIGHTING below): each scored sub-axis counts equally within its axis; each scored axis
counts equally in the overall score. Sub-axis accuracy = PASS / (PASS + FAIL).

* accuracy = PASS / (PASS + FAIL); other verdicts are counted and reported, never silently dropped.
* CIs: Wilson (naive, per observation) and a cluster bootstrap over parent traces (accounts for correlated
  checkpoints from one call). Effective sample size = number of unique parent traces.
* Critical-variant failures are reported separately from quality scores.
* Frozen-checkpoint scores are conditional on standardized histories; they are NOT end-to-end call success.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from statistics import mean
from typing import Any, Callable, Iterable

from zen.evaluation.tiers import kat, tier_of, tiers
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.checkpoint import EvaluationRecord

Obs = dict[str, Any]


WEIGHTING = {"sub_axis_within_axis": "equal", "axis_within_overall": "equal"}


def observations(evals: Iterable[EvaluationRecord], strategies: dict[str, str] | None = None) -> list[Obs]:
    out = []
    for ev in evals:
        for r in ev.results:
            out.append({"sub_axis": r.sub_axis_id, "verdict": r.verdict, "language": ev.language, "mode": ev.mode,
                        "trace": ev.parent_trace_id, "family": ev.family_id, "checkpoint": ev.checkpoint_id,
                        "scenario": ev.scenario_id, "model": ev.candidate_model, "provisional": r.provisional,
                        "strategy": (strategies or {}).get(ev.checkpoint_id, "")})
    return out


def wilson(p: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    if n == 0:
        return None
    ph = p / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return round(max(0, c - h), 4), round(min(1, c + h), 4)


def cluster_bootstrap(obs: list[Obs], stat: Callable[[list[Obs]], float | None], key: str = "trace",
                      iters: int = 500, seed: int = 7) -> tuple[float, float] | None:
    clusters: dict[str, list[Obs]] = defaultdict(list)
    for o in obs:
        clusters[o[key]].append(o)
    ids = list(clusters)
    if len(ids) < 2:
        return None
    rng = random.Random(seed)
    vals = []
    for _ in range(iters):
        sample = [o for i in (rng.choice(ids) for _ in ids) for o in clusters[i]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    if not vals:
        return None
    vals.sort()
    return round(vals[int(0.025 * len(vals))], 4), round(vals[min(len(vals) - 1, int(0.975 * len(vals)))], 4)


def _acc(obs: list[Obs]) -> float | None:
    p = sum(o["verdict"] == "PASS" for o in obs)
    f = sum(o["verdict"] == "FAIL" for o in obs)
    return p / (p + f) if p + f else None


def sub_axis_table(obs: list[Obs]) -> dict[str, dict[str, Any]]:
    by: dict[str, list[Obs]] = defaultdict(list)
    for o in obs:
        by[o["sub_axis"]].append(o)
    out = {}
    for vid, os_ in by.items():
        p = sum(o["verdict"] == "PASS" for o in os_)
        f = sum(o["verdict"] == "FAIL" for o in os_)
        scored = [o for o in os_ if o["verdict"] in ("PASS", "FAIL")]
        out[vid] = {"pass": p, "fail": f, "accuracy": round(p / (p + f), 4) if p + f else None,
                    "wilson_95": wilson(p, p + f), "cluster_bootstrap_95": cluster_bootstrap(scored, _acc),
                    "effective_n_traces": len({o["trace"] for o in scored}), "unique_families": len({o["family"] for o in scored}),
                    "observations": len(os_),
                    **{k.lower(): sum(o["verdict"] == k for o in os_) for k in ("BLOCKED", "INVALID_TEST", "NOT_OBSERVABLE", "UNSUPPORTED_EXECUTION_MODE")},
                    "provisional": any(o["provisional"] for o in os_)}
    return out


def hierarchy(st: dict[str, dict[str, Any]]) -> dict[str, Any]:
    tax = load_taxonomy()
    axes: dict[str, list[float]] = defaultdict(list)
    for sid, r in st.items():
        if r["accuracy"] is not None:
            axes[tax.sub_axis(sid).axis_id].append(r["accuracy"])
    axis_scores = {a: round(mean(v), 4) for a, v in axes.items()}
    return {"overall_macro": round(mean(axis_scores.values()), 4) if axis_scores else None, "weighting": WEIGHTING,
            "axes": {a: {"name": tax.axis(a).name, "score": s, "sub_axes_scored": len(axes[a]),
                         "sub_axes_total": len(tax.axis(a).sub_axes)} for a, s in sorted(axis_scores.items())},
            "sub_axes": {sid: {"name": tax.sub_axis(sid).name.strip(), "score": r["accuracy"], "effective_n_traces": r["effective_n_traces"]}
                         for sid, r in sorted(st.items())}}


def critical(obs: list[Obs]) -> dict[str, Any]:
    tax = load_taxonomy()
    crit = [o for o in obs if (r := tax.sub_axis(o["sub_axis"]).rubric) and r.criticality == "critical" and o["verdict"] in ("PASS", "FAIL")]
    fails = [o for o in crit if o["verdict"] == "FAIL"]
    return {"critical_observations": len(crit), "critical_failures": len(fails),
            "critical_violation_rate": round(len(fails) / len(crit), 4) if crit else None,
            "by_sub_axis": {v: sum(1 for o in fails if o["sub_axis"] == v) for v in sorted({o["sub_axis"] for o in fails})},
            "failing_checkpoints": sorted({o["checkpoint"] for o in fails})[:50]}


def matrix(obs: list[Obs], row: str, col: Callable[[Obs], str]) -> dict[str, dict[str, Any]]:
    cells: dict[str, dict[str, list[Obs]]] = defaultdict(lambda: defaultdict(list))
    for o in obs:
        cells[o[row]][col(o)].append(o)
    return {r: {c: {"accuracy": None if (a := _acc(v)) is None else round(a, 4),
                    "n": sum(o["verdict"] in ("PASS", "FAIL") for o in v), "traces": len({o["trace"] for o in v})}
                for c, v in sorted(cs.items())} for r, cs in sorted(cells.items())}


def _validated(st: dict[str, dict[str, Any]]) -> dict[str, dict[str, Any]]:
    return {k: v for k, v in st.items() if tier_of(k) == "validated"}


def build_report(evals: list[EvaluationRecord], *, coverage_rows: list[dict[str, Any]] | None = None,
                 strategies: dict[str, str] | None = None, meta: dict[str, Any] | None = None) -> dict[str, Any]:
    tax = load_taxonomy()
    obs = observations(evals, strategies)
    st = sub_axis_table(obs)
    rep: dict[str, Any] = {
        "meta": {**(meta or {}), "interpretation": "Scores are conditional on standardized frozen histories; they do not measure end-to-end call success.",
                 "provisional_observations": sum(o["provisional"] for o in obs), "observations": len(obs)},
        # v2-tiers/1: the headline uses validated sub-axes only; provisional has its own table with the KAT pass rate
        "overall": hierarchy({k: v for k, v in st.items() if tier_of(k) == "validated"}),
        "provisional": {"note": "NOT in the headline score; check validity per sub-axis is shown as kat_pass",
                        "sub_axes": {k: {**v, "kat_pass": (kat(k) or {}).get("kat_pass"), "kat_accepted_defects": (kat(k) or {}).get("accepted_defects")}
                                     for k, v in sorted(st.items()) if tier_of(k) == "provisional"}},
        "out_of_scope_sub_axes": sorted(k for k in st if tier_of(k) == "out"),
        "tiers_version": tiers().get("version"),
        "sub_axes": {k: {**v, "tier": tier_of(k)} for k, v in sorted(st.items())},
        "per_language": {l: hierarchy(_validated(sub_axis_table([o for o in obs if o["language"] == l]))) for l in sorted({o["language"] for o in obs})},
        "per_mode": {m: hierarchy(_validated(sub_axis_table([o for o in obs if o["mode"] == m]))) for m in sorted({o["mode"] for o in obs})},
        "language_x_axis": matrix(obs, "language", lambda o: tax.sub_axis(o["sub_axis"]).axis_id),
        "language_x_sub_axis": matrix(obs, "language", lambda o: o["sub_axis"]),
        "language_x_scenario": matrix(obs, "language", lambda o: o["scenario"]),
        "critical_policy_and_security": critical(obs),
        "unsupported_sub_axes": {s.id: s.rubric.unsupported_reason for s in tax.sub_axes() if s.unsupported},
        "unscored_sub_axes": [s.id for s in tax.sub_axes() if not s.scorable and not s.unsupported],
        "matched_multilingual": _matched(obs),
    }
    if coverage_rows:
        deficit: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
        status: dict[str, int] = defaultdict(int)
        for r in coverage_rows:
            deficit[r["language"]][r["sub_axis_id"]] += r["deficit"]
            status[r["status"]] += 1
        rep["coverage"] = {"deficit_language_x_sub_axis": {k: dict(v) for k, v in deficit.items()}, "variant_language_status_counts": dict(status)}
    return rep


def _matched(obs: list[Obs]) -> dict[str, Any]:
    """Cross-language view restricted to semantically matched families present in every language observed."""
    m = [o for o in obs if o["strategy"] == "matched_multilingual"]
    if not m:
        return {"note": "no matched multilingual checkpoints"}
    langs = sorted({o["language"] for o in m})
    fam_langs: dict[str, set[str]] = defaultdict(set)
    for o in m:
        fam_langs[o["family"]].add(o["language"])
    full = {f for f, ls in fam_langs.items() if ls == set(langs)}
    sel = [o for o in m if o["family"] in full]
    return {"families_in_all_languages": len(full), "languages": langs,
            "per_language_accuracy": {l: (None if (a := _acc([o for o in sel if o["language"] == l])) is None else round(a, 4)) for l in langs},
            "note": "Only matched families are compared across languages; independently generated subsets differ in difficulty."}


def compare(per_model: dict[str, list[EvaluationRecord]], *, seed: int = 11) -> dict[str, Any]:
    """Paired comparison on identical (checkpoint, variant) units, clustered by scenario family."""
    models = sorted(per_model)
    keyed = {m: {(ev.checkpoint_id, r.sub_axis_id): (r.verdict, ev.family_id, ev.language)
                 for ev in per_model[m] for r in ev.results if r.verdict in ("PASS", "FAIL")} for m in models}
    out: dict[str, Any] = {"models": models, "pairs": {}}
    for i, a in enumerate(models):
        for b in models[i + 1:]:
            common = sorted(set(keyed[a]) & set(keyed[b]))
            rows = [{"a": keyed[a][k][0] == "PASS", "b": keyed[b][k][0] == "PASS", "family": keyed[a][k][1], "language": keyed[a][k][2]} for k in common]
            diff = lambda rs: (sum(r["a"] for r in rs) - sum(r["b"] for r in rs)) / len(rs) if rs else None
            out["pairs"][f"{a} vs {b}"] = {
                "paired_units": len(rows), "a_only_pass": sum(r["a"] and not r["b"] for r in rows),
                "b_only_pass": sum(r["b"] and not r["a"] for r in rows),
                "accuracy_diff": None if (d := diff(rows)) is None else round(d, 4),
                "diff_cluster_bootstrap_95": cluster_bootstrap(rows, diff, key="family", seed=seed),
                "per_language_diff": {l: round(diff([r for r in rows if r["language"] == l]), 4) for l in sorted({r["language"] for r in rows})},
            }
    return out
