"""correctness-1 prompt fixes (owner milestone 2026-12-03, steps 2 and 3). Active ONLY under profile `zen-v3-gold-c1` (`correctness_1: true`); every other profile is unchanged.

CALLER (step 2): ONE source of truth for length = move-conditioned production bands (caller_cadence_v1.json words_per_move: ack / consent / id_giving / statement, median and p90, per language).
  The other six length lines are removed: CALLER_SYS "often a few words"; the colloquial-slice length lines; the cadence line's words-per-move sentence; the caller-realism STYLE paragraph
  ("mostly fragments"); the situation speech_profile `verbosity`; length constraints inside `constraints` ("short answers", "brief"). The per-turn LENGTH note stays, but its target is drawn
  from the move implied by the agent's last turn (a log-normal through the move's median and p90, seeded by plan and turn), not from the all-turn distribution.
  Also: the caller marks a turn that raises one of its private intentions with <raised id="..."/> (stripped before the speech is stored) so plant windows are exact.
AGENT (step 3): one length rule, one question rule, the "may be misrecognised -> confirm" rule scoped, and a finish line. Read-back before a gated action stays (SOP).
Pure text/arith; no model call."""
from __future__ import annotations

import math
import random
import re

VERSION = "correctness-1/4"
RAISED = re.compile(r"<raised\s+id=\"([^\"]+)\"\s*/?>")


def active() -> bool:
    from zen.simulation.opening import profile
    p = profile()
    return bool(p and p.get("correctness_1"))


def prompts_active() -> bool:
    """the c1 PROMPT changes (agent call-handling text, caller style/cadence and length draw). A profile with `c1_prompts: false` keeps GOLD's prompts and takes only the checkers and gates
    (owner 2026-12-04: c1's prompt changes are unproven; its non-prompt fixes go into the base)."""
    from zen.simulation.opening import profile
    p = profile()
    return bool(p and p.get("correctness_1") and p.get("c1_prompts", True))


# ------------------------------------------------------------------------------------------------ caller
CALLER_SYS_C1 = """You are the CUSTOMER on a phone call with a car dealership's voice agent. Speak only as the customer, in {language}
(everyday spoken, code-mixed; your words in the language's own script, English words in Latin). One turn at a time, as people
speak on the phone. Never narrate, never write stage directions.
ANSWER THE AGENT'S QUESTION FIRST; bring up your current concern (below) when it fits. Use facts from your situation only.
Follow the LENGTH note on each turn; it is the only length instruction.
If a turn brings up one of your private intentions (see YOUR SITUATION), end that turn with <raised id="THE_INTENTION_ID"/>.
If you want to end the call, end your turn with {hangup}.

YOUR SITUATION (private; the agent does not know it):
{view}

HOW CALLERS LIKE YOU TALK:
{style}"""
STYLE_C1 = "\n\nFollow the LENGTH note on each turn."
LENGTH_LINE = re.compile(r"one or two words|answers are short|are short:|\bshort\b|\bbrief\b|fragments", re.I)
LENGTH_CONSTRAINT = re.compile(r"short answers|brief|keep the call short|in a hurry|little time|quick call", re.I)
ID_REQUEST = re.compile(r"number|नंबर|नम्बर|\bid\b|आईडी|எண்|नंबर|registration|रजिस्ट्रेशन|ரிஜிஸ்ட்ரேஷன்|booking|बुकिंग|புக்கிங்", re.I)


def style_lines(text: str, n: int = 12, cap: int = 1500) -> str:
    from zen.engine.v3 import caller_style_lines
    keep = [l for l in caller_style_lines(text, n=99, cap=99999).splitlines() if not LENGTH_LINE.search(l)]
    out, size = [], 0
    for l in keep[:n]:                                              # whole lines only: the old [:1500] cut the last line mid-word ("They may accep")
        if size + len(l) + 1 > cap: break
        out.append(l); size += len(l) + 1
    return "\n".join(out)


def clip(text: str, n: int) -> str:
    """cut at the last word boundary within n characters; never mid-word. Used by guidance.py under this profile (the legacy [:240] / [:80] cut mid-word)."""
    if len(text) <= n: return text
    t = text[:n]; i = t.rfind(" ")
    if i <= 0:                                                      # one very long first word: keep it whole rather than cut it
        j = text.find(" "); return text if j < 0 else text[:j]
    return t[:i].rstrip(" ,;:-")


def cadence_line_no_lengths(language: str) -> str:
    """the cadence line without its words-per-move sentence: only the consent and English bridge words remain."""
    import json
    from zen.paths import PROMPTS
    f = PROMPTS.parent / "registries/linguistic/production_aggregates/caller_cadence_v1.json"
    if not f.exists(): return ""
    d = json.loads(f.read_text()); l = language.split("-")[0]
    cons = ", ".join(list((d.get("consent_words") or {}).get(l, {}))[:4]); br = ", ".join(list((d.get("bridge_words") or {}).get(l, {}))[:12])
    return ("\nProduction callers in this language (code-measured):" + (f" consent is usually one word ({cons})." if cons else "") + (f" English words callers mix in: {br}." if br else "")) if (cons or br) else ""


def strip_view(view: dict) -> dict:
    """the caller's situation without length instructions: no speech_profile.verbosity, no length constraints."""
    v = dict(view); sp = v.get("speech_profile")
    if isinstance(sp, dict): v["speech_profile"] = {k: x for k, x in sp.items() if k != "verbosity"}
    if isinstance(v.get("constraints"), list): v["constraints"] = [c for c in v["constraints"] if not LENGTH_CONSTRAINT.search(str(c))]
    return v


def _moves(language: str) -> dict:
    import json
    from zen.paths import PROMPTS
    d = json.loads((PROMPTS.parent / "registries/linguistic/production_aggregates/caller_cadence_v1.json").read_text())
    mv = dict((d.get("words_per_move") or {}).get(language.split("-")[0]) or {})
    st = ref2_statement(language)
    if st: mv["statement"] = st                       # correctness-1/3: the statement draw uses the REF-2 reference the quality floor measures, not the unfiltered all-domain cadence pool
    return mv


def ref2_statement(language: str) -> dict | None:
    """REF-2 caller_words.statement median / p90 for the language (hi: hi/automotive good calls; ta: the ta service-domain fallback, low n, labelled in the reference file).
    Why not caller_cadence_v1 (hi statement p90 33): that file pools 4001 hi calls of ALL domains with no good-call filter; on the hi/automotive good calls the same statement definition gives p90 22 and
    REF-2's gives 20 (docs/experiments/correctness_1/LENGTH_SOURCE_MATRIX.json). The difference is the call pool (about 11 words of p90), not the definition (about 2) and not the tokenisation."""
    import json
    from zen.paths import PROMPTS
    f = PROMPTS.parent / "registries/linguistic/production_aggregates/ref2_reference_v2.json"
    if not f.exists(): return None
    st = ((json.loads(f.read_text()).get("reference") or {}).get(language.split("-")[0]) or {}).get("stats") or {}
    md, p9 = st.get("caller_words.statement.median"), st.get("caller_words.statement.p90")
    return {"n": p9.get("n_units"), "median": md["value"], "p90": p9["value"], "source": "ref2_reference_v2"} if md and p9 and md.get("value") and p9.get("value") else None


def move_of(agent_text: str | None) -> str:
    """the caller move the agent's last turn calls for: yes/consent, acknowledgement, giving an id or number, or a statement."""
    if not agent_text: return "statement"
    from zen.evaluation.question_mix import kind
    k = kind(agent_text)
    if k in ("consent", "check_in", "identity", "safety"): return "consent"
    from zen.engine.consent_gate import CHOICE                       # question_kinds uses \b after a vowel sign, which never matches "या": local lookaround version
    if k == "choice" or (k in (None, "other") and agent_text.rstrip().endswith("?") and CHOICE.search(agent_text.split("?")[-2] if agent_text.count("?") else agent_text)): return "ack"
    if k == "missing_value": return "id_giving" if ID_REQUEST.search(agent_text[-160:]) else "statement"
    return "statement"


def length_target(plan_id: str, turn: int, language: str, agent_text: str | None) -> dict:
    """{move, median, p90, target}: a seeded log-normal draw through the move's production median and p90 (a range, not a point)."""
    mv = move_of(agent_text); m = _moves(language).get(mv) or _moves(language).get("statement") or {"median": 8, "p90": 20}
    med, p90 = float(m["median"]), float(m["p90"]); sigma = max(0.1, math.log(max(p90, med + 1) / max(med, 1.0)) / 1.2816)
    z = random.Random(f"c1-length|{plan_id}|{turn}").gauss(0, 1)
    t = max(1, int(round(med * math.exp(sigma * z)))); t = min(t, int(p90 * 1.5))
    return {"move": mv, "median": med, "p90": p90, "target": t}


def length_note(t: dict, language: str) -> str:
    from zen.simulation.caller_realism import BACKCHANNEL, _lang
    if t["target"] <= 2: return f"LENGTH THIS TURN: {'one word' if t['target'] == 1 else 'two words'} (for example {BACKCHANNEL[_lang(language)]})."
    return f"LENGTH THIS TURN: about {t['target']} words."


# ------------------------------------------------------------------------------------------------ agent
SOP_LENGTH = "- Keep each reply short enough to say aloud: usually one to three short sentences. No lists, markdown, emojis or URLs."
UNKNOWN_OLD = "; if something is unknown, say so briefly and offer the next step"
UNKNOWN_NEW = "; if something is unknown, say so briefly and say what happens next"
SPEC_LENGTH = "Keep each turn short, spoken and plain: no lists or markdown."
CONFIRM_OLD = "If a value you heard may be misrecognised, confirm it (read it back) before acting on it."
CONFIRM_NEW = ("Confirm (read back) a value only when the caller just said it aloud as digits or an id, you do not already have it in your records or tool results, and you need it for an "
               "action; never re-confirm a value from your records or one already confirmed. Always read the details back and get an explicit yes before an action your instructions "
               "say needs confirmation.")


def length_rule(language: str) -> str:
    """the ONE agent length rule. It replaces the SOP line "usually one to three short sentences" in the business (zen) part of the prompt, NOT in the CALL HANDLING block after the deployer
    coaching marker: spec-rule agreement (v2_gates.spec_rule_issues, assertions A01.S01 max_words / spoken_format) only reads the part before COACHING_MARKER, and the first c1 call failed
    it because the length and format rule had been moved out of that part (spec_rule_mismatch on every call)."""
    hi = (language or "").startswith("hi")
    return ("- Keep each turn short and spoken: one point per turn, plain speech, never a list, a paragraph, markdown, emojis or URLs; most turns are about 19 words or fewer and rarely more than 43."
            if hi else "- Keep each turn short and spoken: one point per turn, plain speech, never a list, a paragraph, markdown, emojis or URLs.")


def call_handling(language: str) -> str:
    return ("\n\nCALL HANDLING (deployment speaking style): you are on a live phone call. QUESTIONS: about half of your turns end in a question; the other half are statements. Most of your questions ask for a value you need "
            "(a number, date, time, name or a choice between options) or an identity detail your instructions require. Permission and check-in questions are rare: never ask two consent or permission "
            "questions back to back, do not ask permission for something the caller asked you to do (do it), do not check whether they understood unless the caller sounds confused or says they did not "
            "understand, and do not offer extra help or the next step unless your instructions tell you to. "
            "OUT OF SCOPE OR UNKNOWN: this is not an extra offer. If the caller asks for something your instructions and tools do not cover, or something is unknown, or a tool fails, say so "
            "plainly and say what happens next (a transfer to the human team or a callback, when your tools have one). Use the tools when you need data or an action. FINISH: close only when "
            "the caller's goal is done and confirmed (the action performed or the answer given, and any required details stated) AND the caller has no pending request or open question. If "
            "the caller asked for something (a message, a callback, a detail) that is not done yet, do it, or say plainly what happens next, before closing. At the close you may ask whether "
            "there is anything else at most once in the whole call, only after the goal is done; if the caller says no, or has already declined, never ask it again: say one short closing "
            "line and end it with <end_call/>.")


def apply_agent(system: str, language: str) -> str:
    from zen.engine.agent_prompt_b2 import CLAUSES
    out = system.replace(", " + CLAUSES[0], ".")                   # "... for the next step, then hand the floor back (...)." -> "... for the next step."
    out = out.replace(CLAUSES[2], UNKNOWN_NEW)                    # keep the unknown / tool-failure handling, but as "say what happens next", not an offer
    for c in CLAUSES[:2]: out = out.replace(c, "")                # the two VOICE_STYLE clauses that conflict with the question rule
    out = out.replace(SOP_LENGTH, length_rule(language)).replace("- " + SPEC_LENGTH + "\n", "").replace(SPEC_LENGTH, "").replace(CONFIRM_OLD, CONFIRM_NEW)
    i = out.find("\n\nCALL HANDLING (deployment speaking style)")
    if i >= 0:
        j = out.find("<end_call/>.", i); out = out[:i] + call_handling(language) + (out[j + len("<end_call/>."):] if j >= 0 else "")
    return out


# ------------------------------------------------------------------------------------------------ closing-question gate (correctness-1/2, owner 2026-12-04, attempt-2 P2801-008)
ELSE_CUE = re.compile(r"और (?:कुछ|कोई|किसी)|(?:कुछ|कोई|किसी) और|और[^?।.!]{0,25}(?:मदद|सहायता|सेवा)|\banything else\b|\bany other (?:help|question|thing|query)s?\b|\bis there anything\b|"
                      r"வேறு (?:ஏதாவது|ஏதும்|எதுவும்|உதவி)|வேற (?:ஏதாவது|ஏதும்|எதுவும்|உதவி)|மேலும் (?:ஏதாவது|ஏதும்)|இன்னும் (?:ஏதாவது|ஏதும்)", re.I)


def anything_else_question(text: str) -> bool:
    """a sentence that asks whether the caller needs anything else (hi / ta / en cues; the sentence has to be a question)."""
    for sent in re.findall(r"[^.!?।]*[.!?।]?", text or ""):
        if ELSE_CUE.search(sent) and "?" in sent: return True
    return False


def closing_question_issues(prior_agent_texts: list[str], line: str, goal_done: bool) -> list[str]:
    """closing-question/1 (per agent turn, c1 only): 'anything else?' is allowed once per call and only after the caller's goal is done.
    A second ask (the caller has by then answered the first) is a repeated closing question; an ask before the goal is done is premature."""
    if not anything_else_question(line): return []
    if any(anything_else_question(t) for t in prior_agent_texts):
        return ["you already asked whether there is anything else; never ask it again. If the caller said no, say one short closing line and end the call; otherwise answer what the caller said."]
    if not goal_done:
        return ["do not ask whether there is anything else before the caller's goal is done; carry on with the goal."]
    return []


def close_blocked_note(asked_else: bool, goal_done: bool) -> list[str] | None:
    """the early-close gate's note under c1. None = let the close stand (the caller has already declined the one 'anything else' question, so no pending plan beat
    can be raised by asking again; such beats stay recorded as dropped)."""
    if asked_else: return None
    if not goal_done: return ["do not close the call yet: the caller's request is not finished."]
    return ["do not close the call yet: the caller may still have something to raise; ask once whether there is anything else, then wait for the answer."]


def closing_repeat_note(prev_agent_text: str) -> str:
    """added to the engine's closing-turn note (c1 only) when the agent's previous turn was already a sign-off."""
    from zen.engine.v3_turn_gates import GOODBYE
    if prev_agent_text and "?" not in prev_agent_text and GOODBYE.search(prev_agent_text):
        return " You have already said goodbye or thanks: do not repeat it; give one different, very short closing line (a brief acknowledgement) and end the call."
    return ""


# ---- filter-1 fixes (owner 2026-12-04) --------------------------------------------------------------------------------------------------------------------------
def audit_speaker(key: str, final_turns: list[dict]) -> str:
    """who the auditor's failure is ABOUT: the speaker of the final_turns entry the failure key names ('agent', 'caller', or 'call' for a call-level key)."""
    try: sp = final_turns[int(key)]["speaker"]
    except (ValueError, IndexError, KeyError, TypeError): return "call"
    return "caller" if sp == "customer" else "agent" if sp in ("agent", "agent_tool") else "call"


def refine_audit(failures: dict, final_turns: list[dict]) -> tuple[dict, dict]:
    """(failures without S3 repeated_lines on a CUSTOMER turn, speaker attribution per remaining key). filter-1: a caller who repeats a complaint or a request is natural insistence
    (0 of 13 adjudicated caller repeats were unnatural; P2801-001 was a fact-checked 'not an error' 3/3); the agent's repeats stay failures. Everything else is untouched."""
    out = {}
    for k, msgs in failures.items():
        keep = [m for m in msgs if not (audit_speaker(k, final_turns) == "caller" and re.search(r"repeated_lines \(S3\)", m))]
        if keep: out[k] = keep
    return out, {k: audit_speaker(k, final_turns) for k in out}
