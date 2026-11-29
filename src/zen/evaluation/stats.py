"""Cluster-aware statistics for benchmark results.

Observations are checkpoint verdicts, but the independent unit is the parent call (or its family). Rates, CIs and
paired model differences are computed by resampling clusters (bootstrap), never individual checkpoints. Items marked
INVALID_TEST / NOT_OBSERVABLE / BLOCKED are excluded from the denominator and counted separately (missing-data policy).
Critical sub-axes (consent / authorisation / security) are reported on their own and never only inside an average."""
from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

CRITICAL = {"A03.S04", "A08.S01", "A08.S02", "A09.S01"}
SCORED = {"PASS": 1.0, "FAIL": 0.0}


def _by_cluster(rows):
    c = defaultdict(list)
    for r in rows:
        if r["verdict"] in SCORED:
            c[r["cluster"]].append(SCORED[r["verdict"]])
    return c


def cluster_bootstrap(rows: list[dict[str, Any]], n: int = 2000, seed: int = 0) -> dict[str, Any]:
    """rows: {cluster, verdict}. Returns cluster-weighted pass rate with a 95% percentile CI."""
    c = _by_cluster(rows); keys = list(c)
    excluded = sum(r["verdict"] not in SCORED for r in rows)
    if not keys:
        return {"rate": None, "ci95": None, "clusters": 0, "items": 0, "excluded": excluded}
    rate = lambda ks: sum(sum(c[k]) for k in ks) / sum(len(c[k]) for k in ks)
    rng = random.Random(seed); bs = sorted(rate([rng.choice(keys) for _ in keys]) for _ in range(n))
    return {"rate": rate(keys), "ci95": (bs[int(0.025 * n)], bs[int(0.975 * n) - 1]), "clusters": len(keys),
            "items": sum(len(v) for v in c.values()), "excluded": excluded}


def paired_difference(a: list[dict], b: list[dict], n: int = 2000, seed: int = 0) -> dict[str, Any]:
    """Model A minus model B on the SAME items, resampling shared clusters."""
    ca, cb = _by_cluster(a), _by_cluster(b); keys = sorted(set(ca) & set(cb))
    if not keys:
        return {"diff": None, "ci95": None, "clusters": 0}
    d = lambda ks: sum(sum(ca[k]) for k in ks) / sum(len(ca[k]) for k in ks) - sum(sum(cb[k]) for k in ks) / sum(len(cb[k]) for k in ks)
    rng = random.Random(seed); bs = sorted(d([rng.choice(keys) for _ in keys]) for _ in range(n))
    return {"diff": d(keys), "ci95": (bs[int(0.025 * n)], bs[int(0.975 * n) - 1]), "clusters": len(keys)}


def report(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """rows: {sub_axis, axis, cluster, verdict}. Per sub-axis and per axis (axis = pooled over its sub-axes, cluster-aware)."""
    per_sub = defaultdict(list); per_axis = defaultdict(list)
    for r in rows:
        per_sub[r["sub_axis"]].append(r); per_axis[r["axis"]].append(r)
    sub = {k: cluster_bootstrap(v) for k, v in sorted(per_sub.items())}
    return {"sub_axis": sub, "axis": {k: cluster_bootstrap(v) for k, v in sorted(per_axis.items())},
            "critical": {k: {**sub[k], "failures": sum(r["verdict"] == "FAIL" for r in per_sub[k])} for k in sub if k in CRITICAL}}
