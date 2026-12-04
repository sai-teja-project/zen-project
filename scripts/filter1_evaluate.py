"""FILTER-1 metrics from stored judge results (registries/evaluation/filter_1.yaml). Counts and ids only; judge text is never printed.
Usage: filter1_evaluate.py [--results DIR] [--manifest FILE] [--out FILE]"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

HOME = Path.home()


def wilson(k: int, n: int, z: float = 1.645) -> list | None:
    if not n: return None
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; r = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d; return [round(max(0, c - r), 3), round(min(1, c + r), 3)]


def cp_upper(k: int, n: int, conf: float = 0.90) -> float | None:
    """one-sided Clopper-Pearson upper bound (bisection on the binomial CDF)"""
    if not n: return None
    if k >= n: return 1.0
    lo, hi = k / n, 1.0
    cdf = lambda p: sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1))
    for _ in range(80):
        mid = (lo + hi) / 2
        if cdf(mid) > 1 - conf: lo = mid
        else: hi = mid
    return round(hi, 3)


def verdict(j: dict | None) -> bool | None:
    """True = panel says WRONG, False = usable, None = no answer"""
    r = (j or {}).get("result")
    return None if not r else (not r["usable"])


def evaluate(manifest: list[dict], results: dict[str, dict[str, dict]]) -> dict:
    rows = []
    for m in manifest:
        v = {j: verdict(results.get(j, {}).get(m["id"])) for j in ("opus", "deepseek", "glm")}
        o, d, g = v["opus"], v["deepseek"], v["glm"]
        if o is None or d is None: panel = None
        elif o == d: panel = o
        else: panel = g                                      # 3rd vote; None if it has not been run / gave no answer
        rows.append({**m, "j1": o, "j2": d, "j3": g, "panel_wrong": panel})
    judged = [r for r in rows if r["panel_wrong"] is not None]; sp = [r for r in judged if r["stored_spotless"]]; fl = [r for r in judged if not r["stored_spotless"]]
    esc = [r for r in sp if r["panel_wrong"]]; tp = [r for r in fl if r["panel_wrong"]]; wrong = [r for r in judged if r["panel_wrong"]]

    def per_judge(key: str) -> dict:
        s = [r for r in rows if r["stored_spotless"] and r[key] is not None]; f = [r for r in rows if not r["stored_spotless"] and r[key] is not None]
        e = sum(1 for r in s if r[key]); t = sum(1 for r in f if r[key]); w = e + t
        return {"spotless_judged": len(s), "escapes": e, "escape_rate": round(e / len(s), 3) if s else None, "escape_ub90": cp_upper(e, len(s)), "fails_judged": len(f), "fails_panel_wrong": t,
                "precision_of_fails": round(t / len(f), 3) if f else None, "recall": round(t / w, 3) if w else None}
    both = [r for r in rows if r["j1"] is not None and r["j2"] is not None]; agree = sum(1 for r in both if r["j1"] == r["j2"])
    pa = agree / len(both) if both else None
    p1 = sum(1 for r in both if r["j1"]) / len(both) if both else 0; p2 = sum(1 for r in both if r["j2"]) / len(both) if both else 0
    pe = p1 * p2 + (1 - p1) * (1 - p2); kappa = round((pa - pe) / (1 - pe), 3) if both and pe < 1 else None
    by = {}
    for r in judged:
        k = f"{r['source']}/{r['setting']}"; b = by.setdefault(k, {"spotless": 0, "escapes": 0, "fails": 0, "fails_panel_wrong": 0})
        if r["stored_spotless"]: b["spotless"] += 1; b["escapes"] += bool(r["panel_wrong"])
        else: b["fails"] += 1; b["fails_panel_wrong"] += bool(r["panel_wrong"])
    kinds = {}
    for r in esc:
        for j in ("opus", "deepseek", "glm"):
            for df in ((results.get(j, {}).get(r["id"]) or {}).get("result") or {}).get("defects", []): kinds[df.get("kind", "?")] = kinds.get(df.get("kind", "?"), 0) + 1
    rate = round(len(esc) / len(sp), 3) if sp else None
    return {"version": "filter-1/1", "calls": len(rows), "judged_by_panel": len(judged), "no_answer_or_pending": [r["id"] for r in rows if r["panel_wrong"] is None],
            "third_votes_used": sum(1 for r in rows if r["j1"] is not None and r["j2"] is not None and r["j1"] != r["j2"]),
            "agreement_j1_j2": {"n": len(both), "raw": round(pa, 3) if pa is not None else None, "kappa": kappa},
            "primary": {"stored_spotless_judged": len(sp), "escapes": len(esc), "escape_rate": rate, "escape_ub90_one_sided_cp": cp_upper(len(esc), len(sp)), "pass_point_estimate_le_5pct": (rate is not None and rate <= 0.05),
                        "escape_ids": [r["id"] for r in esc], "escape_defect_kinds": kinds},
            "secondary": {"stored_failed_judged": len(fl), "precision_of_fails": round(len(tp) / len(fl), 3) if fl else None, "precision_wilson90": wilson(len(tp), len(fl)),
                          "recall": round(len(tp) / len(wrong), 3) if wrong else None, "recall_wilson90": wilson(len(tp), len(wrong)), "panel_wrong_total": len(wrong)},
            "per_judge": {"opus": per_judge("j1"), "deepseek": per_judge("j2")}, "by_source_setting": by,
            "rows": [{k: r.get(k) for k in ("id", "source", "setting", "stored_spotless", "stored_gates", "j1", "j2", "j3", "panel_wrong")} for r in rows]}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("--results", default=str(HOME / "zen_experiments/filter1/results")); ap.add_argument("--manifest", default=str(HOME / "zen_experiments/filter1/MANIFEST.json"))
    ap.add_argument("--out", default=str(HOME / "zen_experiments/filter1/FILTER1_RESULT.json")); a = ap.parse_args()
    man = json.loads(Path(a.manifest).read_text()); res: dict = {}
    for f in Path(a.results).glob("*.json"):
        d = json.loads(f.read_text()); res.setdefault(d["judge"], {})[d["id"]] = d
    r = evaluate(man, res); Path(a.out).write_text(json.dumps(r, indent=1)); print(json.dumps({k: r[k] for k in ("calls", "judged_by_panel", "agreement_j1_j2", "primary", "secondary", "per_judge")}, indent=1))


if __name__ == "__main__":
    main()
