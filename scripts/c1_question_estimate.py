"""correctness-1 final prep (owner 2026-12-04) item 1: question features of the stored c1 / control agent turns (hi-IN) and a what-if estimate of the question-ending rate if the unwarranted
consent/offer questions (consent_gate classifier, hindsight) became statements. No model call; counts only."""
import glob, json, sys, collections
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.evaluation import ref2_metrics as M
from zen.engine import consent_gate as CG
R = Path.home() / "zen_experiments/correctness-1"
SETS = {"c1 (attempt 2 + round 4)": ["run/jobs/c1__*/calls/P*.json", "round4/jobs/c1__*/calls/P*.json", "round4_rerun007/jobs/c1__*/calls/P*.json"],
        "control (attempt 2 + round 4)": ["run/jobs/c1-control__*/calls/P*.json", "round4/jobs/c1-control__*/calls/P*.json"]}


def main():
    res = {}
    for name, pats in SETS.items():
        turns = q = fired_q = b2b = 0; kinds = collections.Counter(); n = 0
        for pat in pats:
            for f in glob.glob(str(R / pat)):
                d = json.load(open(f)); tr = d["trace"]
                if not (tr.get("language") or "").startswith("hi"): continue
                n += 1; ev = tr["events"]; feat = M.features(M.turns_from_trace(tr)); turns += feat["agent_turns"]; q += feat["q_end"]; kinds.update(feat["kinds"]); b2b += feat["consent_b2b"]
                from zen.registries.domain import load_tools
                tl = load_tools(tr.get("domain") or "automotive"); G = {k for k, s in tl.items() if s.mutating and getattr(s, "requires_confirmation", False)}
                for i, e in enumerate(ev):
                    if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip().endswith("?"):
                        c = CG.classify(ev[:i + 1], tr.get("language"), G, tr.get("agent_system_prompt"))
                        if c["fires"]: fired_q += 1
        res[name] = {"hi_calls": n, "agent_turns": turns, "question_ending_rate": round(q / turns, 3), "kind_rates": {k: round(v / turns, 3) for k, v in sorted(kinds.items())},
                     "consent_back_to_back_rate": round(b2b / turns, 3), "unwarranted_consent_offer_question_turns": fired_q,
                     "what_if_those_become_statements": round((q - fired_q) / turns, 3)}
    res["production_hi_automotive"] = {"question_ending_rate": 0.577, "band": [0.534, 0.623], "kind_rates": {"missing_value": 0.295, "identity": 0.109, "choice": 0.069, "other": 0.037, "check_in": 0.036, "consent": 0.03, "safety": 0.001}, "consent_back_to_back_rate": 0.003}
    out = REPO / "docs/experiments/correctness_1/QUESTION_RULE_ESTIMATE.json"; out.write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))

main()
