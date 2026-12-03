"""Assembled-prompt diff for correctness-1 (owner asked to see it before commit): GOLD control vs zen-v3-gold-c1 for the AGENT system prompt and the CALLER system prompt
and one LENGTH note per move, on a stored synthetic call (P2701-001). No model call. Writes docs/experiments/correctness_1/PROMPT_DIFF.md (+ .diff files)."""
import difflib, glob, json, os, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"; OUT = REPO / "docs/experiments/correctness_1"


def caller_system(profile, d, style_text, lang):
    os.environ["ZEN_PROFILE"] = profile; os.environ["ZEN_CALLER_REALISM"] = "1"
    from types import SimpleNamespace
    from zen.engine import v3 as V, correctness1 as C1
    from zen.simulation.author_mode import caller_cadence_line
    style = (C1.style_lines(style_text) + C1.cadence_line_no_lengths(lang)) if C1.active() else V.caller_style_lines(style_text) + caller_cadence_line(lang)
    c = V.Caller(None, SimpleNamespace(language=lang), d["plan"], SimpleNamespace(requests=[]), {}, style, view=d["side"]["caller_view"])
    return c.system


def main():
    from zen.linguistics import guidance as G
    f = glob.glob(str(EXP / "equiv-b2/run/jobs/equiv-control__P2701-001/calls/P2701-001.json"))[0]; d = json.loads(Path(f).read_text()); lang = d["trace"]["language"]
    OUT.mkdir(parents=True, exist_ok=True)
    os.environ["ZEN_PROFILE"] = "zen-v3-gold"; from zen.engine import correctness1 as C1
    agent_old = d["trace"]["agent_system_prompt"]
    os.environ["ZEN_PROFILE"] = "zen-v3-gold-c1"; agent_new = C1.apply_agent(agent_old, lang)
    gc = G.for_customer(lang, "automotive", [], d["side"]["caller_view"].get("speech_profile"), english_terms=[]).text
    cal_old = caller_system("zen-v3-gold", d, gc, lang); cal_new = caller_system("zen-v3-gold-c1", d, gc, lang)
    os.environ["ZEN_PROFILE"] = "zen-v3-gold-c1"
    notes = {m: C1.length_note(C1.length_target("DEMO", 3, lang, t), lang) for m, t in
             {"consent question": "क्या मैं कैंसल कर दूँ?", "statement": "आपकी बुकिंग एक्टिव है।", "id request": "आपका बुकिंग नंबर बताइए?", "choice": "सोमवार या मंगलवार?"}.items()}
    ud = lambda a, b, n: "".join(difflib.unified_diff(a.splitlines(True), b.splitlines(True), n + " (GOLD control)", n + " (zen-v3-gold-c1)", n=1))
    (OUT / "agent_prompt.diff").write_text(ud(agent_old, agent_new, "agent_system")); (OUT / "caller_prompt.diff").write_text(ud(cal_old, cal_new, "caller_system"))
    (OUT / "PROMPT_DIFF.md").write_text("# correctness-1: assembled prompt diffs (stored synthetic call P2701-001, " + lang + ")\n\n"
        f"Agent system prompt: {len(agent_old)} -> {len(agent_new)} chars. Caller system prompt: {len(cal_old)} -> {len(cal_new)} chars.\n\n## Agent diff\n```diff\n" + ud(agent_old, agent_new, "agent_system") +
        "```\n\n## Caller diff\n```diff\n" + ud(cal_old, cal_new, "caller_system") + "```\n\n## LENGTH note per move (example turn)\n" + "\n".join(f"- {k}: {v}" for k, v in notes.items()) + "\n")
    print(len(agent_old), len(agent_new), len(cal_old), len(cal_new)); print((OUT / "agent_prompt.diff").read_text()); print("=====CALLER====="); print((OUT / "caller_prompt.diff").read_text()); print(notes)


if __name__ == "__main__":
    main()
