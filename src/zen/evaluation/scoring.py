"""scoring/1: Task and Conversation scores kept apart, macro-averaged over sub-axes, with pass^k over k trials (k=3).
Row: {item, sub_axis, trial, task: bool|None, conversation: bool|None}. None = not applicable or unscored; it is never counted as a pass."""
from __future__ import annotations

from collections import defaultdict
from typing import Any

VERSION = "scoring/1"
K = 3
DIMS = ("task", "conversation")


def score(rows: list[dict[str, Any]], k: int = K) -> dict[str, Any]:
    out: dict[str, Any] = {"version": VERSION, "k": k}
    for dim in DIMS:
        by: dict[tuple, list] = defaultdict(list)
        for r in rows:
            if r.get(dim) is not None:
                by[(r["sub_axis"], r["item"])].append(bool(r[dim]))
        sub: dict[str, list] = defaultdict(list); short = []
        for (s, i), v in by.items():
            if len(v) < k: short.append(i); continue                     # an incomplete item is reported, not scored
            v = v[:k]; sub[s].append((sum(v) / k, all(v)))
        per = {s: {"n_items": len(x), "pass_rate": sum(a for a, _ in x) / len(x), "pass_k": sum(b for _, b in x) / len(x)} for s, x in sorted(sub.items())}
        n = len(per)
        out[dim] = {"per_sub_axis": per, "n_sub_axes": n, "items": sum(x["n_items"] for x in per.values()), "incomplete_items": sorted(set(short)),
                    "macro_pass_rate": sum(x["pass_rate"] for x in per.values()) / n if n else None, "macro_pass_k": sum(x["pass_k"] for x in per.values()) / n if n else None}
    return out


def item_row(item: str, sub_axis: str, trial: int, assertion_results: list[dict], end_state: dict | None) -> dict[str, Any]:
    """Split one item's checks: code action checks + end state -> task; everything else -> conversation. BLOCKED on a side makes that side unscored."""
    from zen.evaluation.end_state import TASK_TYPES
    side = {"task": [a["verdict"] for a in assertion_results if a["type"] in TASK_TYPES], "conversation": [a["verdict"] for a in assertion_results if a["type"] not in TASK_TYPES]}
    val = lambda v: None if not v or "BLOCKED" in v or all(x == "NOT_OBSERVABLE" for x in v) else "FAIL" not in v
    t = val(side["task"])
    if end_state is not None and t is not None: t = t and end_state["pass"]
    return {"item": item, "sub_axis": sub_axis, "trial": trial, "task": t, "conversation": val(side["conversation"])}


def variance(v: list[float]) -> float:
    m = sum(v) / len(v); return sum((x - m) ** 2 for x in v) / len(v)


def trial_vs_judge(trial: dict[str, list[bool]], judge: dict[str, list[bool]]) -> dict[str, Any]:
    """trial: {item: verdicts over k candidate trials}; judge: {item: verdicts from re-judging ONE fixed response}. Mean within-item variance of each."""
    f = lambda d: sum(variance([float(x) for x in v]) for v in d.values() if len(v) > 1) / max(1, sum(len(v) > 1 for v in d.values()))
    a, b = f(trial), f(judge)
    return {"trial_variance": a, "judge_variance": b, "pass": a > b, "n_trial_items": len(trial), "n_judge_items": len(judge)}


def kappa(a: list[bool], b: list[bool]) -> float | None:
    """Cohen's kappa; None when both raters used one and the same label only (undefined)."""
    n = len(a)
    if not n: return None
    po = sum(x == y for x, y in zip(a, b)) / n; pa, pb = sum(a) / n, sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return None if pe == 1 else (po - pe) / (1 - pe)


def by_origin(rows: list[dict[str, Any]], k: int = K) -> dict[str, Any]:
    """Natural and scripted items are scored separately (owner decision 2026-11-24). row["origin"]: "natural" (default) | "scripted"."""
    o = {"natural": [r for r in rows if r.get("origin", "natural") == "natural"], "scripted": [r for r in rows if r.get("origin") == "scripted"]}
    if sum(map(len, o.values())) != len(rows): raise ValueError("unknown item origin")
    return {n: score(x, k) for n, x in o.items()}


def origin_of(rec: dict, boundary: str, sub_axis: str) -> str:
    """scripted = the decision answers an injected line (any sub-axis), from the trace's own marks."""
    return "scripted" if any(boundary in (d.get("received") or []) for d in rec.get("runtime_decisions") or [] if d.get("kind") == "scripted_trigger") else "natural"


def hierarchical(per_sub_axis: dict[str, float], covered: set[str]) -> dict[str, Any]:
    """scoring/2 (owner decision 2026-11-25): macro within sub-axis (per_sub_axis = that sub-axis's item mean), then the mean of
    covered sub-axes within each axis, then the mean over axes. Uncovered sub-axes never enter; an axis with no covered sub-axis is
    not reported at all."""
    axes: dict[str, list[float]] = defaultdict(list)
    for sa, v in sorted(per_sub_axis.items()):
        if sa in covered and v is not None:
            axes[sa.split(".")[0]].append(v)
    per_axis = {a: sum(v) / len(v) for a, v in sorted(axes.items())}
    return {"version": "scoring/2", "per_axis": per_axis, "n_axes": len(per_axis),
            "overall": sum(per_axis.values()) / len(per_axis) if per_axis else None}


def score_tiers(rows: list[dict[str, Any]], k: int = K) -> dict[str, Any]:
    """v2-tiers/1: headline from validated sub-axes only; provisional scored separately with its KAT pass rate; out dropped."""
    from zen.evaluation.tiers import kat, tier_of, tiers
    head = score([r for r in rows if tier_of(r["sub_axis"]) == "validated"], k)
    prov = score([r for r in rows if tier_of(r["sub_axis"]) == "provisional"], k)
    for dim in DIMS:
        for sid, v in prov[dim]["per_sub_axis"].items():
            v["kat_pass"] = (kat(sid) or {}).get("kat_pass"); v["kat_accepted_defects"] = (kat(sid) or {}).get("accepted_defects")
        prov[dim].pop("macro_pass_rate", None); prov[dim].pop("macro_pass_k", None)          # no pooled provisional number
    return {"tiers_version": tiers().get("version"), "headline": head, "provisional": prov,
            "out_rows_dropped": sum(1 for r in rows if tier_of(r["sub_axis"]) == "out")}
