"""Offline comparison of two candidate over-asking fixes by prompt ASSEMBLY (no model calls, no production text, counts only).
Control = the stored GOLD agent system prompt of a run call. Variant (a) rewrites the conflicting VOICE_STYLE clauses with new wording. Variant (b) removes those
clauses, adds the existing agent-rules text (rules/1 as the owner specified; rules/2 shown as b2) and, for hi-IN only, a REF-2 same-slice aggregate line.
Checks per variant: size delta, pro-question vs anti-question instruction count (the conflict), new-text 6-gram overlap files for prod_overlap_check, which resources are
wired into the GOLD (v3) agent. Usage: compare_overasking_fixes.py <call.json hi> <call.json ta> <out_dir>"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
CLAUSE1 = ("then hand the floor back (one question, or a pause for them to react). One question at a time.")
CLAUSE2 = "; if they sound confused, slow down and check what they understood"
CLAUSE3 = "; if something is unknown, say so briefly and offer the next step"
A_NEW = ("End a turn with a question only when you need a value or a decision you cannot proceed without; otherwise say what you found or did and stop. "
         "Do not ask permission to do something your instructions tell you to do, and do not offer something the caller has not raised unless your instructions require it.")
PRO = [r"hand the floor back", r"check what they understood", r"offer the next step"]
ANTI = [r"most turns do not end in a question", r"do not end every turn with a question", r"only when you need a value", r"offer only options", r"do not ask permission", r"do not offer something"]


flat = lambda t: re.sub(r"\s+", " ", t)


def hi_line() -> str:
    r = json.loads((REPO / "registries/linguistic/production_aggregates/ref2_reference_v2.json").read_text())["reference"]["hi"]["stats"]
    q = lambda k: r[k]["ci95"]; pct = lambda lo_hi: f"{round(lo_hi[0] * 100)}-{round(lo_hi[1] * 100)}%"
    return ("\nProduction agents in this language (code-measured on good Hindi automotive calls; a tendency, not a rule): asking permission or consent is about "
            f"{pct(q('q_kind_rate.consent'))} of turns, checking understanding {pct(q('q_kind_rate.check_in'))}, asking for a missing value {pct(q('q_kind_rate.missing_value'))}, "
            f"asking for identity {pct(q('q_kind_rate.identity'))}; about {pct(q('question_ending_rate'))} of turns end in a question, mostly to get a value or a decision.")


def build(prompt: str, lang: str) -> dict:
    from zen.simulation import engine as EN
    ctrl = prompt
    cut = lambda p: p.replace(CLAUSE1, "").replace(CLAUSE2, "").replace(CLAUSE3, "")
    a = ctrl.replace(CLAUSE1, A_NEW).replace(CLAUSE2, "").replace(CLAUSE3, "")
    base_b = cut(ctrl); line = hi_line() if lang.startswith("hi") else ""
    b = base_b + EN.AGENT_RULES_TEXT + line
    b2 = base_b + EN.AGENT_RULES_TEXT + EN.AGENT_RULES_2 + line
    return {"control": ctrl, "a_rewrite": a, "b_resource_rules1": b, "b2_resource_rules1_plus_rules2": b2,
            "_added": {"a": A_NEW, "b": EN.AGENT_RULES_TEXT + line, "b2": EN.AGENT_RULES_TEXT + EN.AGENT_RULES_2 + line}}


def main(hi: Path, ta: Path, out: Path):
    out.mkdir(parents=True, exist_ok=True); res = {}
    for lang, f in (("hi-IN", hi), ("ta-IN", ta)):
        p = json.loads(f.read_text())["trace"]["agent_system_prompt"]; v = build(p, lang); added = v.pop("_added"); res[lang] = {}
        for k, t in v.items():
            res[lang][k] = {"chars": len(t), "delta_chars_vs_control": len(t) - len(p), "est_tokens_delta": round((len(t) - len(p)) * 0.3),
                            "pro_question_instructions": sum(len(re.findall(x, flat(t), re.I)) for x in PRO), "anti_question_instructions": sum(len(re.findall(x, flat(t), re.I)) for x in ANTI),
                            "clause_conflict_present": bool(CLAUSE1 in t), "sop_confirmation_lines_kept": len(re.findall(r"explicit confirmation|read back", t, re.I))}
        for k, t in added.items(): (out / f"{lang}_{k}_added_text.txt").write_text(t)
    res["wiring"] = {"agent_rules_in_v3_refagent": False, "note": "AGENT_RULES / knowledge_block are applied in simulation/engine.py Agent.__init__ (Engine W); the GOLD RefAgent (engine/v3.py) builds deployer_v2(...) + AGENT_NOTES and never applies them: turning on agent-rules needs a v3 wiring change"}
    (out / "comparison.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
