"""Agreement and discovery metrics for annotation/1 exports. No labels are invented; "uncertain" is excluded from agreement and reported."""
from __future__ import annotations

from typing import Any

Pair = tuple[str, str, str]                        # (call, boundary, sub_axis)


def labels(exports: list[dict]) -> dict[Pair, str]:
    if any(x.get("human") is False or "not a human" in str(x.get("annotator", "")).lower() for x in exports):
        raise ValueError("AI-produced exports cannot be used as human labels")
    return {(x["call"], b, s): j["v"] for x in exports for b, a in x["answers"].items() for s, j in (a.get("j") or {}).items() if j["v"] != "not applicable"}


def agreement(a: list[dict], b: list[dict], sub_axes: list[str]) -> dict[str, Any]:
    done = lambda xs: {(x["call"], k) for x in xs for k, v in x["answers"].items() if v.get("done")}
    la, lb = labels(a), labels(b); pp = nn = pn = np_ = unc = 0
    for c, k in done(a) & done(b):
        for s in sub_axes:
            x, y = la.get((c, k, s), "no"), lb.get((c, k, s), "no")
            if "uncertain" in (x, y):
                unc += 1
            elif x == y == "applicable":
                pp += 1
            elif x == y:
                nn += 1
            elif x == "applicable":
                pn += 1
            else:
                np_ += 1
    n = pp + nn + pn + np_; d = pn + np_
    pe = (((pp + pn) * (pp + np_) + (nn + np_) * (nn + pn)) / n**2) if n else None
    return {"pairs": n, "uncertain": unc, "positive_agreement": 2 * pp / (2 * pp + d) if pp + d else None, "negative_agreement": 2 * nn / (2 * nn + d) if nn + d else None,
            "kappa": ((pp + nn) / n - pe) / (1 - pe) if n and pe != 1 else None, "disagreements": d}


def discovery_metrics(truth: set[Pair], found: set[Pair], anchors: dict[Pair, Pair] | None = None) -> dict[str, Any]:
    """truth: adjudicated applicable pairs (must come from exhaustive annotation, not from the system's own proposals).
    anchors: adjudicated corrections {wrong pair: right pair}; a corrected find counts for recall but not for anchor accuracy."""
    anchors = anchors or {}; exact = truth & found; moved = {p for p in found - truth if anchors.get(p) in truth}
    hit = exact | {anchors[p] for p in moved}; matched = len(exact) + len(moved)
    return {"precision_exact": len(exact) / len(found) if found else None, "precision_any_anchor": matched / len(found) if found else None,
            "recall_exact": len(exact) / len(truth) if truth else None, "recall_any_anchor": len(hit) / len(truth) if truth else None,
            "anchor_accuracy": len(exact) / matched if matched else None, "n_truth": len(truth), "n_found": len(found)}
