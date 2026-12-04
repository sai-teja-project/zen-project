"""FILTER-1 item 1: four filter configurations vs the fact-checked labels. current = fixed gates (RESCORE_2D); + semantic repeat check; + DeepSeek auditor (J2 stored verdicts); both. Counts and ids only."""
import json
from pathlib import Path
F = Path.home() / "zen_experiments/filter1"
rs = {r["id"]: r for r in json.loads((F / "RESCORE_2D.json").read_text())["rows"]}; rw = {r["id"]: r for r in json.loads((F / "FILTER1_RESULT.json").read_text())["rows"]}
sem = {p.stem: json.loads(p.read_text()) for p in (F / "semrepeat").glob("*.json")}
ids = list(rs); T = {i: rs[i]["truth_wrong"] for i in ids}
S = {i: bool(sem[i.replace(":", "_")]["repeat"]) for i in ids}; D = {i: bool(rw[i]["j2"]) for i in ids}; G = {i: rs[i]["new_fail"] for i in ids}
CFG = {"current (fixed gates+audit)": lambda i: G[i], "+ semantic repeat": lambda i: G[i] or S[i], "+ DeepSeek auditor": lambda i: G[i] or D[i], "both": lambda i: G[i] or S[i] or D[i]}
wrong = [i for i in ids if T[i]]; good = [i for i in ids if not T[i]]; out = {}
for n, f in CFG.items():
    kept = [i for i in ids if not f(i)]; esc = [i for i in kept if T[i]]
    out[n] = {"recall": f"{sum(f(i) for i in wrong)}/{len(wrong)}", "false_fails": f"{sum(f(i) for i in good)}/{len(good)}", "kept(yield)": f"{len(kept)}/{len(ids)}", "escapes": len(esc), "escape_rate_of_kept": round(len(esc) / len(kept), 3) if kept else None, "precision": f"{sum(f(i) for i in wrong)}/{sum(f(i) for i in ids)}"}
rep = ["attempt2:c1__P2801-004", "round4:c1-control__P2801-008", "round4:c1__P2801-006"]            # the confirmed repeat errors (2 escapes + 1 stored true positive)
out["semantic_repeat_on_confirmed_repeats"] = {i: S[i] for i in rep}
out["semantic_repeat_flags"] = {"flagged": sum(S.values()), "of_truth_good": sum(S[i] for i in good), "of_truth_wrong": sum(S[i] for i in wrong), "stored_false_positive_S3_calls": {i: S[i] for i in ("attempt2:c1__P2801-001", "final:c1__P2901-001")}}
out["deepseek_auditor_note"] = "J2 verdicts are part of the panel that set truth on the 39 non-disagreement calls: recall is partly circular; the 14 disagreement calls are independent"
(F / "FILTER1_CONFIGS.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
