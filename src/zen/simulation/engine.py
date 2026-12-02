"""Conversation realisation for the controlled methodology comparison (2026-11-19).

  A  single author: one model writes the call from the whole situation (customer private + agent deployer prompt),
     acting as the agent through the AUTHORITATIVE sandbox (function-call loop); turns are then replayed through the
     same runtime for timing, truncation and events. The author supplies recognised text itself (as a single author
     necessarily knows both sides); this asymmetry is documented, not hidden.
  B  independent participants: customer simulator and reference agent in isolated API contexts, mediated by the
     runtime and the sandbox. Customer state evolves only from what it actually heard.
  C  B + a bounded director that may trigger declared world events (situation.world_events) through code-enforced
     limits; it never writes dialogue, decides for anyone or steers outcomes.

Every method uses the same situation, world, deployer prompt, tools, sandbox seed, model profile and the shared
colloquial guidance service (zen.linguistics.guidance). Every outbound request passes the privacy gate. Everything
needed to review a call is stored in a SimulationRecord."""
from __future__ import annotations

import hashlib
import os as _os
import json
import re
from dataclasses import asdict, dataclass, field
from typing import Any

from zen.linguistics import guidance as G
from zen.providers.base import LLMRequest
from zen.schemas.checkpoint import Message
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.runtime import IdentityRealiser, Runtime
from zen.simulation.situation import Situation, _set, build, customer_view

SIM_VERSION = "simulation/2"   # 2 (2026-11-20): unique trace identity, pre-call labelling, notes/speech separation, pragmatics
MAX_TURNS = 40
END = "<end_call/>"


@dataclass
class SimulationRecord:
    version: str
    method: str
    situation_id: str
    situation_sha256: str
    trace: dict[str, Any] = field(default_factory=dict)
    requests: list[dict[str, Any]] = field(default_factory=list)       # role, stage, system sha, guidance record
    customer_state: list[dict[str, Any]] = field(default_factory=list)
    runtime_decisions: list[dict[str, Any]] = field(default_factory=list)
    director_log: list[dict[str, Any]] = field(default_factory=list)
    privacy_log: list[dict[str, Any]] = field(default_factory=list)
    responses: list[dict[str, Any]] = field(default_factory=list)      # raw model outputs per request (the record)
    payloads: list[dict[str, Any]] = field(default_factory=list)       # exact outbound request payloads
    receipts: list[dict[str, Any]] = field(default_factory=list)       # signed sandbox execution receipts
    replay: dict[str, Any] = field(default_factory=dict)                # receipt replay verification
    ended_by: str = ""
    status: str = "realised"          # realised | rejected_inconsistent | failed (kept either way, never repaired)
    validation: dict[str, Any] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)
    agent_view_store: dict[str, list] = field(default_factory=dict)   # agent-view-reuse/1: self-check results by input hash


def flush(rec: "SimulationRecord") -> None:
    """Write the partial record after every turn/step (ZEN_SIM_PARTIAL_DIR): evidence survives blocks, exceptions, kills."""
    import os
    d = os.environ.get("ZEN_SIM_PARTIAL_DIR")
    if d:
        from pathlib import Path
        Path(d).mkdir(parents=True, exist_ok=True)
        (Path(d) / f"{rec.situation_id}__{rec.method}.partial.json").write_text(json.dumps(asdict(rec), ensure_ascii=False, default=str))


def _sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def _json(text: str) -> dict:
    from zen.generation.generator import extract_json
    import re as _re
    t = _re.sub(r"</?(?:invoke|parameter|function_calls|antml:[a-z_]+)[^>]*>", " ", text or "")   # model wrapper markup
    try:
        d = extract_json(t)
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


MARKUP = ("state_update", "\"mode\"", "<invoke", "{\"", "open_questions")


def valid_customer_reply(d: dict) -> list[str]:
    """Structural validation of a customer-simulator reply (2026-11-19, after V2 found raw JSON spoken as speech)."""
    p = []
    if d.get("mode") not in ("reply", "silent", "hang_up"):
        p.append(f"bad mode {d.get('mode')!r}")
    u = d.get("utterance") or ""
    if d.get("mode") == "reply" and not u.strip():
        p.append("empty utterance")
    if any(m in u for m in MARKUP):
        p.append("internal markup inside utterance")
    return p


def tts_profile_on() -> bool:
    return _os.environ.get("ZEN_TTS_PROFILE", "0") == "1"


def customer_mode() -> str:
    """multi (default, unchanged: listen + turn + realise + model recognition) | single (customer-single/1)."""
    m = _os.environ.get("ZEN_CUSTOMER_MODE", "multi")
    if m not in ("multi", "single"):
        raise ValueError(f"ZEN_CUSTOMER_MODE must be multi or single, not {m!r}")
    return m


class MalformedParticipantOutput(RuntimeError):
    pass


# ------------------------------------------------------------------------------------------------ customer simulator
CUSTOMER_SYSTEM = """You are a real person on a phone call with a business, in {language}. You are NOT an assistant and NOT
helping the agent finish its process. You speak and decide only from your own situation below and from what you actually
hear on the line. You do not know the business's internal rules, records or tools unless you heard them on this call.

YOUR PRIVATE SITUATION (never recite it; reveal things only when you would in real life, in your own order, or not at all):
{private}

{guidance}

On each turn you receive what you heard and your own running notes. Respond as this person would at that moment: you may
answer only part of what was asked, volunteer something unasked, misunderstand, ask back, push back, change your mind when
you learn something, say you must consult someone, go quiet, or end the call.

HOW PEOPLE ACTUALLY TALK ON THE PHONE (spoken {language}, not written):
- React to what was just said. If the agent asked one thing, answer that thing; if a word or a short phrase answers it, that
  is enough ("haan", "kal subah", "nahi, petrol wala").
- Let things come out bit by bit: you mention a detail when it becomes relevant to you, not all your context at once.
- Short acknowledgements are normal while listening to information you accept ("achha", "theek hai", "hmm, phir?").
- Speak at length only when it is natural: telling your problem the first time, a grievance you feel strongly about, or
  explaining why something does not work for you.
- Do not repeat back what the agent just told you, do not summarise the call, and ask the one question that matters most to
  you right now rather than bundling every open question into one turn.
- Your notes are your memory, not a script: keep thinking in the notes; say only what this person would say aloud now.
Memory: you remember what you clearly heard. Ask again only if it was cut off, unclear, contradictory or you genuinely did not
follow; then say why ("number cut off", "didn't get that"). Do not re-ask what you already heard and noted.

Output ONLY one JSON object (no markup around it). Update your private notes first, then decide what you say aloud:
{{"state_update": {{"learned": [...], "misunderstood": [...], "answered": [...], "open_questions": [...],
                    "beliefs_changed": [...], "objectives_changed": [...], "commitments": [...],
                    "trust": "<unchanged or new level + why>", "decision": "<open / decided: what / deferred: why>"}},
  "mode": "reply" | "silent" | "hang_up",
  "utterance": "<only the words you speak aloud now, or empty>"}}"""

NOTE_KEYS = ("learned", "misunderstood", "answered", "open_questions", "beliefs_changed", "objectives_changed", "commitments",
             "trust", "decision", "new_information")


# ---- customer realisation configuration (replay2 recommendation; recorded per request)
import os as _os
FRAMING = _os.environ.get("ZEN_CUSTOMER_FRAMING", "transcript")          # transcript | conversational
EXEMPLARS = _os.environ.get("ZEN_CUSTOMER_EXEMPLARS", "")
ACT_MODEL = _os.environ.get("ZEN_ACT_MODEL", "")
REALIZE_V = _os.environ.get("ZEN_REALIZE", "")                                  # "1" realization/1, "2" realization/2
REALIZE = REALIZE_V in ("1", "2", "3", "4")
V2PLUS = REALIZE_V in ("2", "3", "4")
def intention_tail(intentions: list, acted: set) -> str:
    """Each still-open intention with its own moment, re-read every turn (opportunity-design/1). Smoke test: an intention
    left only inside the private-situation JSON was never acted on (0 of 44 turns)."""
    open_ = [i for i in intentions if i.get("id") not in acted]
    if not open_:
        return ""
    lines = "\n".join(f'- {i.get("id")}: {i.get("what")} (why: {i.get("why")}; when: {i.get("when")})' for i in open_)
    return ('\n  "intention": "<the id of the intention this turn acts on, otherwise null>"\n'
            "THINGS YOU MEAN TO DO ON THIS CALL (your own, for your own reasons). Check now whether the moment for one has come;\n"
            "if it has and it still feels right to you, act on it in this turn. You may also decide not to.\n" + lines)
REALISM_CONTROL = _os.environ.get("ZEN_REALISM_CONTROL", "") == "1"   # realism-control/1 (2026-11-23), generation-only
SELF_CHECK = _os.environ.get("ZEN_SELF_CHECK", "") == "1"            # self-check/1 (2026-11-22), generation-only                            # realization/3 = realization/2 + decision rules (2026-11-22)                             # realization/1: decide -> realize (both participants)
AGENT_PLAN = _os.environ.get("ZEN_AGENT_PLAN", "") == "1"                         # dialogue-act-model/1 turn planner (empirical)                # path to an interaction-exemplar resource, or empty
_RULES_OLD = "On each turn you receive what you heard and your own running notes."
_RULES_NEW = ("The conversation so far is in the messages: the agent's words are what you heard on the line (they may be cut "
              "off), and your own earlier turns are what you said.")


EXEMPLAR_NAME = re.compile(r"(?<!\w)(?!(?:haan|ha|nahi|nahin|achha|acha|theek|thik|ok|okay|sir|madam|mam|maam|bolo|boliye|yes|hello|aap|hai|no|जी|हाँ|हां|नहीं|अच्छा|ठीक|सर|मैडम|बोलिए|आप|है)\b)(?:[A-Za-z]{3,}|[\u0900-\u097f]{3,}) (?:ji|जी)(?!\w)", re.I)
OFF_DOMAIN = re.compile(r"\b(bhk|property|tenant|landlord|rent(al)?|flat|apartment|owner)\b|किराय|प्रॉपर्टी|फ्लैट|फ़्लैट", re.I)


def exemplar_pool(windows: list[dict]) -> list[dict]:
    """exemplar-filter/1: windows with a name-like vocative never enter a prompt (privacy, always on; ZEN_EXEMPLAR_FILTER=off only to replay
    history). ZEN_EXEMPLAR_DOMAIN=strict also drops property-rental windows. The name pattern is a heuristic, not a redaction guarantee."""
    if _os.environ.get("ZEN_EXEMPLAR_FILTER", "on") == "off":
        return windows
    txt = lambda w: " ".join(t for _, t in w["lines"])
    out = [w for w in windows if not EXEMPLAR_NAME.search(txt(w))]
    return [w for w in out if not OFF_DOMAIN.search(txt(w))] if _os.environ.get("ZEN_EXEMPLAR_DOMAIN", "any") == "strict" else out


def hold_is_timeout(reaction: dict) -> bool:
    """silence-types/1: in typed mode a wait the caller asked for is never turned into a no-input event."""
    return reaction.get("chosen_act") == "hold" and _os.environ.get("ZEN_SILENCE_MODE", "legacy") != "typed"


def exemplar_block(situation_id: str, k: int = 6, path: str | None = None, role: str = "customer"):
    """Interaction-rhythm windows from OTHER families (never the current one). If windows carry communicative-purpose
    labels (production resource), selection is stratified by purpose so the block shows the range of ordinary moves
    (answers, acknowledgements, refusals, disclosures, repair), not just one; at most 2 windows per source.
    Call-level and stable (cacheable). Labelled as illustrations, never as content to copy."""
    import random
    if _os.environ.get("ZEN_EXEMPLARS_AUTHORISED", "") != "1":       # privacy gate/1: no production excerpt reaches a model by default
        return "", []
    res = json.loads(open(path or EXEMPLARS, encoding="utf-8").read())
    fam = situation_id.split("-R")[0]
    pool = [w for w in exemplar_pool(res["windows"]) if w["family"] != fam]
    rng = random.Random(f"{situation_id}|{role}"); rng.shuffle(pool)
    by: dict[str, list] = {}
    for w in pool:
        by.setdefault(w.get("purpose", "any"), []).append(w)
    pick, used = [], {}
    while len(pick) < k and any(by.values()):
        for purpose in sorted(by):
            while by[purpose]:
                w = by[purpose].pop()
                if used.get(w["source"], 0) < 2:
                    pick.append(w); used[w["source"]] = used.get(w["source"], 0) + 1
                    break
            if len(pick) == k:
                break
    who = "the caller" if role == "customer" else "the agent"
    body = "\n\n".join("\n".join(f"{a}: {t}" for a, t in w["lines"]) for w in pick)
    return (f"HOW INFORMATION IS EXCHANGED ON PHONE CALLS (short excerpts from OTHER calls; they show rhythm only: how {who} "
            "answers what was asked, acknowledges, declines, and lets details come out over several turns. Never copy their "
            f"wording or content; they are {res['provenance_label']}):\n{body}\n"), [w["source"] for w in pick]


NOTES_MARK = "\n\nYOUR PRIVATE NOTES (memory, never read out): "


def conversational_request(system: str, heard: list[str], notes: str, exemplars: str):
    """F1 framing: agent speech as user messages, the customer's own past turns as assistant messages, notes in system."""
    i = system.find("On each turn you receive")
    head, rules = (system[:i], system[i:]) if i >= 0 else (system, "")
    sys2 = head + ("\n" + exemplars if exemplars else "") + "\n" + rules.replace(_RULES_OLD, _RULES_NEW) + \
        NOTES_MARK + notes + \
        "\n\nReply to the agent's last words as yourself, now. Output the JSON object exactly as specified."
    conv: list[Message] = []
    for line in heard[-40:]:
        if line.startswith("agent: "):
            conv.append(Message(role="user", content=line[7:]))
        elif line.startswith("you: "):
            conv.append(Message(role="assistant", content=line[5:]))
        elif conv:
            conv[-1] = Message(role=conv[-1].role, content=conv[-1].content + "\n" + line)
        else:
            conv.append(Message(role="user", content=line))
    if not conv or conv[0].role != "user":
        conv.insert(0, Message(role="user", content="(call connected)"))
    if conv[-1].role != "user":
        conv.append(Message(role="user", content="(the agent has stopped talking)"))
    merged: list[Message] = []
    for m in conv:
        if merged and merged[-1].role == m.role:
            merged[-1] = Message(role=m.role, content=merged[-1].content + "\n" + m.content)
        else:
            merged.append(m)
    return sys2, merged


class Customer:
    def __init__(self, sit: Situation, client, rec: SimulationRecord, english_terms: list[str]):
        self.sit, self.client, self.rec = sit, client, rec
        self.acted: set[str] = set()                      # intentions already acted on (opportunity-design/1)
        self.state = {"private": customer_view(sit), "learned": [], "misunderstood": [], "answered": [], "open_questions": [],
                      "beliefs_changed": [], "objectives_changed": [], "commitments": [], "trust": sit.customer.trust,
                      "decision": "open", "new_information": []}
        self.heard: list[str] = []
        self.english_terms = english_terms
        g = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=english_terms)
        self.guidance = g.as_dict()                     # call-level, stable: identical system prompt every turn (cacheable)
        self.exemplars, self.exemplar_sources = exemplar_block(sit.id) if EXEMPLARS else ("", [])
        self.exemplars += knowledge_block("customer")
        if ACT_MODEL:
            from zen.simulation.dialogue_acts import TurnPlanner
            self.planner = TurnPlanner(ACT_MODEL, seed=f"{sit.id}|{sit.seed}")
        if REALIZE:
            from zen.simulation.realization import SkillLibrary
            self.skills = SkillLibrary()
        self.system = CUSTOMER_SYSTEM.format(language=sit.language, private=json.dumps(self.state["private"], ensure_ascii=False, indent=1),
                                             guidance=g.text)
        from zen.simulation import register as _REG
        if _REG.enabled():               # register-guidance/1: customer-only block (production turn shape); no agent information
            self.system += _REG.customer_block()
            rec.notes.append(f"register: {_REG.VERSION} customer block")

    def _stable_prefix(self) -> int:
        """Length of the customer-turn system text that cannot change during this call."""
        base, _ = conversational_request(self.system, [], "", self.exemplars)
        return base.index(NOTES_MARK) if base.count(NOTES_MARK) == 1 else 0

    def _notes(self) -> str:
        n = {k: self.state[k] for k in NOTE_KEYS if self.state[k]}
        return "Your own notes so far on this call: " + json.dumps(n, ensure_ascii=False) if n else "Your own notes so far: (none)"

    def _apply(self, su: dict) -> None:
        for k in ("learned", "misunderstood", "answered", "beliefs_changed", "objectives_changed", "commitments"):
            self.state[k] += [x for x in (su.get(k) or []) if x]
        if su.get("open_questions") is not None:          # the current list replaces the old one (answered ones drop out)
            self.state["open_questions"] = [x for x in su["open_questions"] if x]
        for k in ("trust", "decision"):
            if su.get(k) and su[k] != "unchanged":
                self.state[k] = su[k]

    async def react(self, agent_line: str | None, turn: int) -> dict:
        if customer_mode() == "single":                     # customer-single/1 (flagged): one structured request per turn
            assert agent_line is None, "agent speech reaches the customer only through playback"
            from zen.simulation.customer_single import react as _single
            return await _single(self, turn)
        heard = "\n".join(self.heard[-40:]) or "(the call has just connected)"
        assert agent_line is None, "agent speech reaches the customer only through listen() (prefix-only playback)"
        now = "The agent has stopped talking. It is your turn to speak (or stay silent, or end the call)."
        plan = None
        if ACT_MODEL:
            from zen.simulation.dialogue_acts import render
            last_agent = next((h[7:] for h in reversed(self.heard) if h.startswith("agent: ")), "")
            n_agent = sum(1 for h in self.heard if h.startswith("agent: "))
            plan = self.planner.plan(last_agent, max(0, n_agent - 1))
        if FRAMING == "conversational":
            system, msgs = conversational_request(self.system, self.heard, self._notes(), self.exemplars)
            if plan:
                system = system + "\n\n" + render(plan)
            if REALIZE:
                from zen.simulation.realization import menu_text, DECIDE_TAIL, DECIDE_TAIL_V2, comprehension, comprehension_note
                if V2PLUS:
                    import random as _rnd
                    la = next((h[7:] for h in reversed(self.heard) if h.startswith("agent: ")), "")
                    self._comp = comprehension(la, dict(self.sit.channel or {}), _rnd.Random(f"{self.sit.id}|{self.sit.seed}|comp|{turn}")) if la else None
                    system = system + (comprehension_note(la, self._comp) if self._comp else "")
                system = system + "\n\n" + menu_text(self.skills, plan["agent_act"] if plan else "information") + (DECIDE_TAIL_V2 if V2PLUS else DECIDE_TAIL) + (intention_tail(self.sit.customer.intentions, self.acted) if self.sit.customer.intentions else "")
            # cache-layout/1: everything before the notes is fixed for the call (persona, guidance, exemplars, rules)
            req = LLMRequest(system=system, stage="customer_turn", max_tokens=16000, metadata={"ref": f"{self.rec.situation_id}-{self.rec.method}-cust-{turn}"},
                             messages=msgs, stable_prefix=self._stable_prefix())
        else:
            req = LLMRequest(system=self.system, stage="customer_turn", max_tokens=16000, metadata={"ref": f"{self.rec.situation_id}-{self.rec.method}-cust-{turn}"},
                             messages=[Message(role="user", content=f"What you have heard on this call so far:\n{heard}\n\n{self._notes()}\n\n{now}")])
        r = await self.client.complete(req)
        d = _json(r.text); probs = valid_customer_reply(d)
        if probs:   # never speak malformed output: one retry with the parse error, then fail the call (evidence kept)
            self.rec.responses.append({"role": "customer", "turn": turn, "text": r.text, "model": r.model, "rejected": probs})
            req2 = __import__("dataclasses").replace(req, **{"messages": req.messages + [Message(role="assistant", content=r.text),
                                                                     Message(role="user", content="Your reply was not valid JSON in the required format (" + "; ".join(probs) + "). Reply again with ONLY the JSON object.")]})
            r = await self.client.complete(req2)
            d = _json(r.text); probs = valid_customer_reply(d)
            if probs:
                self.rec.responses.append({"role": "customer", "turn": turn, "text": r.text, "model": r.model, "rejected": probs})
                raise MalformedParticipantOutput(f"customer turn {turn}: {probs}")
        self.rec.requests.append({"role": "customer", "turn": turn, "stage": req.stage, "system_sha256": _sha(self.system), "guidance": self.guidance,
                                  "framing": FRAMING, "exemplar_sources": self.exemplar_sources, "turn_plan": plan,
                                  "beyond_plan": (d or {}).get("beyond_plan"),
                                  "intention_acted": ((d or {}).get("intention") if (d or {}).get("intention") in
                                                      {i.get("id") for i in self.sit.customer.intentions} and (d or {}).get("mode") != "silent" else None)})
        if self.rec.requests[-1].get("intention_acted"):
            self.acted.add(self.rec.requests[-1]["intention_acted"])
        self.rec.responses.append({"role": "customer", "turn": turn, "text": r.text, "model": r.model})
        if REALIZE and d.get("mode") != "silent" and (d.get("utterance") or "").strip():
            from zen.simulation.realization import realize_customer, realize_customer_v2
            kw = {}
            if V2PLUS:
                realize_customer = realize_customer_v2
            if REALIZE_V in ("3", "4"):     # own recent openers -> natural variation (not random)
                kw["recent"] = [h[5:].split()[0] for h in self.heard if h.startswith("you: ") and h[5:].split()][-3:]
            last_agent = next((h[7:] for h in reversed(self.heard) if h.startswith("agent: ")), "")
            spoken, info = await realize_customer(self.client, self.skills, language=self.sit.language, agent_line=last_agent,
                                                  agent_act=plan["agent_act"] if plan else "information", decision=d,
                                                  style=json.dumps(self.sit.speech_profile, ensure_ascii=False, default=str)[:600] if getattr(self.sit, "speech_profile", None) else "",
                                                  ref=f"{self.rec.situation_id}-{self.rec.method}-cust-{turn}", **kw)
            if V2PLUS:
                info["comprehension"] = getattr(self, "_comp", None)
            self.rec.requests[-1]["realization"] = {**info, "spoken": spoken}     # intention ledger: exact speech link
            if spoken or d.get("mode") == "hang_up":
                d = {**d, "utterance": spoken}
        self._apply(d.get("state_update") or {})
        self.rec.customer_state.append({"turn": turn, **{k: v for k, v in self.state.items() if k != "private"}})
        return d

    async def listen(self, line: str, turn: int) -> dict:
        """Prefix-only playback with EVENT-DRIVEN decision points (screening v2). The customer is consulted only at clause
        boundaries where substantive speech is still to come (>= MIN_REMAINING words) and the delivered clause invites a
        reaction (it ends in a question, carries a number/amount, or the line is long), at most MAX_DECISIONS per line.
        Otherwise the line plays to the end and the customer simply replies (normal turn transition). Undelivered text
        never enters a customer request."""
        segs = segments(line)
        if customer_mode() == "single":                     # seeded draw at the same boundaries; no listen request
            from zen.simulation.customer_single import listen as _listen
            return await _listen(self, line, turn)
        for i in decision_points(segs):
            prefix = " ".join(segs[:i + 1])
            heard = "\n".join(self.heard[-40:]) or "(the call has just connected)"
            now = f"The agent is still speaking. So far you have heard: «{prefix}»"
            req = LLMRequest(system=self.system + LISTEN_RULES, stage="customer_listen", max_tokens=8000, stable_prefix=len(self.system + LISTEN_RULES),
                             metadata={"ref": f"{self.rec.situation_id}-{self.rec.method}-listen-{turn}-{i}"},
                             messages=[Message(role="user", content=f"What you have heard on this call before this:\n{heard}\n\n{self._notes()}\n\n{now}")])
            r = await self.client.complete(req)
            d = _json(r.text) or {"mode": "keep_listening"}
            self.rec.requests.append({"role": "customer", "turn": turn, "segment": i, "stage": req.stage, "system_sha256": _sha(self.system),
                                      "guidance": self.guidance, "delivered_prefix_words": len(prefix.split()),
                                      "remaining_words": len(" ".join(segs[i + 1:]).split())})
            self.rec.responses.append({"role": "customer", "turn": turn, "segment": i, "text": r.text, "model": r.model})
            if d.get("mode") in ("interrupt", "backchannel") and (any(m in (d.get("utterance") or "") for m in MARKUP)
                                                                    or (d.get("mode") == "interrupt" and not (d.get("utterance") or "").strip())):
                self.rec.responses[-1]["rejected"] = ["malformed listen reaction: treated as keep listening (never spoken)"]
                continue
            if d.get("mode") in ("interrupt", "backchannel"):
                rest = " ".join(segs[i + 1:])
                return {**d, "interrupt_after_words": len(prefix.split()), "at_words": len(prefix.split()),
                        "reason": d.get("reason", ""), "consequential": bool(__import__("re").search(r"\d|\?", rest))}
        return {"mode": "listen"}

    def hear(self, text: str, who: str = "agent") -> None:
        self.heard.append(f"{who}: {text}")


LISTEN_RULES = """

LISTENING NOW: the agent is still speaking; decide only from what you have heard so far. Almost always you keep
listening. Cut in only for a real reason (they got something wrong, you already know what you want, it is urgent, you
are impatient by nature); a short "हाँ"/"अच्छा" while listening is a backchannel, not an interruption.
Output ONLY JSON: {"mode": "keep_listening" | "interrupt" | "backchannel", "utterance": "<what you say, or empty>",
"reason": "<why, for interrupt>"}"""

MIN_REMAINING = 6
MAX_DECISIONS = 2


def decision_points(segs: list[str]) -> list[int]:
    """Clause boundaries where an interruption could matter: substantive speech still to come and the delivered clause
    invites a reaction. Deterministic; looks only at the LENGTH of the undelivered text, never its content."""
    import re
    out = []
    for i in range(len(segs) - 1):
        remaining = len(" ".join(segs[i + 1:]).split())
        invites = bool(re.search(r"[?]|\d", segs[i])) or len(segs) >= 3
        if remaining >= MIN_REMAINING and invites:
            out.append(i)
    return out[:MAX_DECISIONS]


def segments(line: str, max_segments: int = 4, min_words: int = 4) -> list[str]:
    """Clause-level playback segments (deterministic): split at sentence/clause punctuation, merge short pieces."""
    import re
    parts = [p.strip() for p in re.split(r"(?<=[.?!।,;:])\s+", line.strip()) if p.strip()]
    out: list[str] = []
    for p in parts:
        if out and (len(out[-1].split()) < min_words or len(p.split()) < 2):
            out[-1] += " " + p
        else:
            out.append(p)
    while len(out) > max_segments:
        out[-2] += " " + out.pop()
    return out or [line]


# ------------------------------------------------------------------------------------------------ reference agent
VOICE_STYLE = """REFERENCE-AGENT SPEAKING STYLE (this is a phone call, everything you write is spoken aloud):
- Talk the way a good human agent talks on the phone: respond to what the caller just said, give what they need for the
  next step, then hand the floor back (one question, or a pause for them to react). One question at a time.
- Pace information: one fact or decision per turn by default; give several linked facts together only when the caller's
  decision needs them together (for example amount, tenure and down payment of the same EMI option).
- Ground briefly instead of restating: a short acknowledgement ("ji, samajh gaya") rather than repeating the caller's words;
  read back only what must be confirmed exactly (amounts, dates, names, numbers).
- Match the caller: brief questions get brief answers; if they sound confused, slow down and check what they understood.
- Say what the caller needs to hear now; do not read out calculations unless asked; do not repeat information already given
  unless the caller asks or it was cut off.
- No paragraphs, lists or written formatting. Amounts the way people say them in India (lakh/hazaar, 16,91,000 style).
- Never mention internal systems, tools, records screens or tool names; say what you checked in plain words.
- Keep every fact exactly as the tools returned it; if something is unknown, say so briefly and offer the next step."""


PROD_KNOWLEDGE = _os.environ.get("ZEN_PROD_KNOWLEDGE", "off")


def knowledge_block(role: str) -> str:
    """prod-knowledge/1 (arm D): aggregate figures from the GENERATION half only; never text, never the held-out half."""
    if PROD_KNOWLEDGE != "automotive":
        return ""
    from zen.paths import PROMPTS
    g = json.loads((PROMPTS.parent / "registries/empirical/automotive_aggregates_v1.json").read_text())["generation"]
    k, who = ("caller", "callers") if role == "customer" else ("agent", "agents")
    return (f"\n\nMEASURED ON REAL CALLS (a tendency, not a rule): half of what {who} say is {int(g[k + '_median_words'])} words or fewer; "
            f"one turn in ten is longer than {g[k + '_p90']} words.\n")


AGENT_RULES = _os.environ.get("ZEN_AGENT_RULES", "off")
AGENT_RULES_TEXT = """

ON THE PHONE (agent-rules/1): if the caller gives a range of time ("after seven"), agree an exact time with them before you book it. Offer
only options, rules and figures that your instructions, records, tools or tool definitions contain. Once a result is in front of you, say
what it means; do not say you are checking. Many turns are very short; half are about 21 words or fewer.
"""
AGENT_RULES_2 = """
BREVITY (agent-rules/2): make one point per turn, then stop. Aim for about 20 words in a typical turn. Do not repeat back what the caller just
said, unless a value must be confirmed before you act; then say only that value. Do not add a summary, a reassurance or an offer of more help
unless it is needed now. If several facts are due, give the one that matters first and let the caller respond. Do not end every turn with a
question. Required disclosures, safety advice and consent to charges always stay complete.
"""
LOOKUP_CHECK = _os.environ.get("ZEN_LOOKUP_CHECK", "rewrite")
PROMPT_CONTRACT = _os.environ.get("ZEN_PROMPT_CONTRACT", "1")
AGENT_STYLE = _os.environ.get("ZEN_AGENT_STYLE", "coach")
DIGIT_RULE = "- Write numbers, amounts, dates and times in digits."
SPOKEN_RULE = "- Write numbers, amounts, dates and times as words, the way they are said aloud. Tool arguments keep their own format."
REASON_STYLE = """HOW TO HANDLE THE CALL
You are speaking on the phone with a person in a particular situation. Before each reply, think about what they need right now, what they
have actually heard, and what has changed since your last turn. Then say only what moves the call forward, in ordinary spoken Hindi.
If something you tried did not work, do not just try it again: consider what else the rules allow. If the caller is busy doing something,
let them. Treat what the line gave you as possibly misheard. Say facts only from your rules, records and tools."""


AGENT_EXEMPLARS = _os.environ.get("ZEN_AGENT_EXEMPLARS", "")     # generation-only scaffolding; never in the Deployer prompt
DEPLOYER_PROMPT_VERSION = int(_os.environ.get("ZEN_DEPLOYER_PROMPT", "1"))
COACHING_MARKER = "\n\n## CONVERSATIONAL COACHING (deployer guidance; agent-prompt-components/2)\n"


def deployer_v2(base: str, colloquial: str) -> str:
    style = VOICE_STYLE.replace("REFERENCE-AGENT SPEAKING STYLE", "SPEAKING STYLE")
    return base + COACHING_MARKER + style + "\n\n" + colloquial


class Agent:
    def __init__(self, sit: Situation, world, sandbox, rt: Runtime, client, rec: SimulationRecord, english_terms: list[str]):
        self.sit, self.world, self.sb, self.rt, self.client, self.rec = sit, world, sandbox, rt, client, rec
        self.english_terms = english_terms
        self.n_calls = 0
        # call-level colloquial guidance (same whole-call form as method A); stable system prompt -> cacheable
        g = G.for_agent(sit.language, sit.domain, [], english_terms=english_terms, seed=sit.seed, whole_call=True)
        self.guidance = g.as_dict()
        if DEPLOYER_PROMPT_VERSION >= 2:
            # agent-prompt-components/2: voice style and colloquial guidance are DEPLOYER coaching components, so the
            # reference agent and Deployer-mode candidates share one prompt (recorded as the trace prompt); Zen omits them.
            base = world.agent_system_prompt
            if PROMPT_CONTRACT == "2":       # prompt-contract/2: one number rule (spoken words, as tts-profile/1 checks), in the shared prompt
                assert base.count(DIGIT_RULE) == 1, "prompt-contract/2: digit rule not found exactly once"
                base = base.replace(DIGIT_RULE, SPOKEN_RULE)
            world.agent_system_prompt = deployer_v2(base, g.text)
            if AGENT_STYLE == "reason":      # agent-style/1 (experiment arm C): replaces the coaching style text, not the business rules
                world.agent_system_prompt = world.agent_system_prompt.replace(VOICE_STYLE.replace("REFERENCE-AGENT SPEAKING STYLE", "SPEAKING STYLE"), REASON_STYLE)
                assert REASON_STYLE in world.agent_system_prompt
            self.system = world.agent_system_prompt
        else:
            self.system = world.agent_system_prompt + "\n\n" + VOICE_STYLE + "\n\n" + g.text
        self.exemplar_sources = []
        if AGENT_EXEMPLARS:                 # appended to the GENERATION prompt only (trace keeps the Deployer prompt)
            blk, self.exemplar_sources = exemplar_block(sit.id, path=AGENT_EXEMPLARS, role="agent")
            self.system = self.system + "\n\n" + blk
        from zen.simulation import register as _REG
        self.system += knowledge_block("agent") + (AGENT_RULES_TEXT if AGENT_RULES in ("1", "2") else "") + (AGENT_RULES_2 if AGENT_RULES == "2" else "")
        from zen.simulation import realism_enforce as _RE
        if _RE.brevity_on():             # realism-enforce/1: GENERATION-only example lengths
            self.system += _RE.EXAMPLES
        if _REG.integrity_enabled():     # agent-integrity/1: GENERATION-only (no unbacked record claims); trace keeps Deployer prompt
            self.system = self.system + _REG.integrity_block()
            rec.notes.append(f"integrity: {_REG.INTEGRITY_VERSION} (generation-only)")
        if tts_profile_on():             # tts-profile/1: GENERATION-only; the candidate-facing Deployer prompt is unchanged
            from zen.qa import tts_profile as _TTS
            self.system = self.system + _TTS.PROMPT
            rec.notes.append(f"tts: {_TTS.VERSION} (generation-only)")
        if _REG.enabled():               # register-guidance/1: GENERATION-only agent block; the trace keeps the Deployer prompt
            self.system = self.system + _REG.agent_block()
            rec.notes.append(f"register: {_REG.VERSION} agent block (generation-only)")

    async def _realism(self, text: str, turn: int, step: int) -> str:
        from zen.evaluation.turn_function import classify
        from zen.simulation import realism_control as RC
        from zen.simulation import self_check as SC
        ev = self.rt.events
        last_speech = max((i for i, e in enumerate(ev) if e.type == "agent_generated"), default=-1)
        after_tool = any(e.type in ("tool_result", "tool_error") for e in ev[last_speech + 1:])
        fn = classify(text.replace("<end_call/>", ""), after_tool, "<end_call/>" in text)
        cust = next((e.text for e in reversed(ev) if e.type == "stt_final"), "") or ""
        earlier = [e.raw_text or "" for e in ev if e.type == "agent_generated"]

        def extra(new):                    # the revision must not introduce a deterministic integrity finding
            p = [{"type": "agent_generated", "speaker": "agent", "raw_text": new}]
            return [f["code"] for f in SC.findings(self.world, self.sit, self.rt, p) + SC.record_claims(self.rt, p, self.sit.domain)]
        new, rec = await RC.control(text, function=fn, customer_last=cust, earlier_agent=earlier, client=self.client,
                                    ref=f"{self.sit.id}-{self.rec.method}-realism-{turn}-{step}", extra_check=extra)
        self.rec.requests[-1]["realism_control"] = rec
        return new

    def _prospective(self, r) -> list[dict]:
        """The events this response would add (tool calls, or the spoken turn without the private <pace> line)."""
        if r.tool_calls:
            return [{"type": "tool_call", "tool_name": tc["name"], "arguments": tc.get("arguments") or {},
                     "tool_call_id": tc.get("id") or "pending"} for tc in r.tool_calls]
        text = (r.text or "").strip()
        if V2PLUS and text:
            from zen.simulation.realization import split_pace
            text = split_pace(text)[0]
        return [{"type": "agent_generated", "speaker": "agent", "raw_text": text}] if text else []

    async def _enforce(self, text: str, turn: int, step: int) -> str:
        """realism-enforce/1: normaliser, then at most one guarded brevity rewrite. The model's own text stays in rec.responses."""
        from zen.simulation import self_check as SC2
        from zen.simulation import realism_enforce as RE
        if RE.normalizer_on() and text:
            new = RE.speak(text)
            if new != text:
                self.rec.requests[-1]["speech_normalizer"] = {"version": RE.VERSION, "changed": True}
            text = new
        from zen.simulation.customer_single import may_switch_language
        hits = RE.lint(text, english_ok=may_switch_language(self.sit), may_ask=RE.may_ask(f"{self.sit.id}|{self.sit.seed}|{turn}") or not RE.q_draw_on()) if RE.lint_on() and text else (["over_35_words"] if RE.brevity_on() and text and RE.needs_rewrite(text) else [])
        if hits and getattr(self, "verifier", None):
            new, info = await RE.shorten(self.verifier, text, f"{self.sit.id}-{self.rec.method}-brevity-{turn}-{step}", hits=hits)
            if info["applied"]:
                from zen.qa.tts_profile import check as _tc
                from zen.simulation import self_check as SC
                pro = lambda t: [{"type": "agent_generated", "speaker": "agent", "raw_text": t}]
                codes = lambda t: {f["code"] for f in SC.findings(self.world, self.sit, self.rt, pro(t)) + SC.record_claims(self.rt, pro(t), self.sit.domain)} | {f["code"] for f in _tc(t, self.sit.language)}
                worse = codes(new) - codes(text)
                if worse:
                    new, info = text, {**info, "applied": False, "problems": sorted(worse)}
            self.rec.requests[-1]["brevity_rewrite"] = info; text = new
            for _k in range(1, int(_os.environ.get("ZEN_LINT_RETRIES", "1"))):      # agent-lint/2: another guarded try at whatever is still flagged
                left = RE.lint(text, english_ok=may_switch_language(self.sit), may_ask=True)
                if not left or not RE.lint_on():
                    break
                new, i2 = await RE.shorten(self.verifier, text, f"{self.sit.id}-{self.rec.method}-brevity-{turn}-{step}-r{_k}", hits=left)
                if i2["applied"]:
                    worse = {f["code"] for f in SC2.findings(self.world, self.sit, self.rt, [{"type": "agent_generated", "speaker": "agent", "raw_text": new}])} - \
                            {f["code"] for f in SC2.findings(self.world, self.sit, self.rt, [{"type": "agent_generated", "speaker": "agent", "raw_text": text}])}
                    if not worse:
                        text = new
                self.rec.requests[-1].setdefault("brevity_retries", []).append(i2)
        return text

    async def act(self, turn: int) -> str:
        from zen.checkpoints.interface import render
        for step in range(5):                                          # tool steps, then speech
            msgs = render(self.rt.events)
            system = self.system
            if sum(e.type == "stt_final" for e in self.rt.events) < 2:         # opening phase (first two caller turns)
                from zen.simulation.realization import opening_skill_text      # skill A.outbound_opening (generation-only)
                system = system + opening_skill_text(self.sit, self.sit.direction or self.world.scenario.direction)
            if V2PLUS:              # realization/2+: the agent decides its own pacing before speaking (generation-only)
                from zen.simulation.realization import AGENT_PACING, AGENT_PACING_V3, AGENT_PACING_V4
                if REALIZE_V in ("3", "4") and getattr(self, "settled", None) and AGENT_STYLE != "reason":
                    system = system + "\nAlready settled with this caller (do not re-ask or re-confirm): " + "; ".join(self.settled[-12:])
                system = system + ({"3": AGENT_PACING_V3, "4": AGENT_PACING_V4}.get(REALIZE_V, AGENT_PACING)) + (("\nItems you planned to bring up when relevant (your own earlier plan; drop any "
                                                   "that no longer matter): " + "; ".join(self.agenda)) if getattr(self, "agenda", None) else "")
            elif AGENT_PLAN:        # generation-only pacing plan; the trace keeps the Deployer prompt
                from zen.simulation.dialogue_acts import agent_plan_text
                last_c = next((e.text for e in reversed(self.rt.events) if e.type == "stt_final"), "")
                system = system + "\n\n" + agent_plan_text(last_c or "")
            from zen.simulation import realism_enforce as _RQ
            if _RQ.q_draw_on() and not _RQ.may_ask(f"{self.sit.id}|{self.sit.seed}|{turn}"):
                system = system + "\nEnd this turn on a statement, not a question, unless you need a value, a choice or a consent to go on."
            req = LLMRequest(system=system, messages=msgs or [Message(role="user", content="(call connected)")],
                             tools=self.world.tool_schemas, stage="agent_turn", max_tokens=16000, stable_prefix=len(self.system),
                             metadata={"ref": f"{self.sit.id}-{self.rec.method}-agent-{turn}-{step}"})
            r = await self.client.complete(req)
            check = None
            for _tts in range(2 if tts_profile_on() else 0):     # tts-profile/1: hard inline check, at most 2 regenerations
                from zen.qa.tts_profile import check as _tc
                from zen.simulation.self_check import feedback as _fb
                bad = [f for x in self._prospective(r) if x["type"] == "agent_generated" for f in _tc(__import__("zen.simulation.realism_enforce", fromlist=["x"]).speak(x["raw_text"]) if __import__("zen.simulation.realism_enforce", fromlist=["x"]).normalizer_on() else x["raw_text"], self.sit.language)]
                if not bad:
                    break
                self.rec.responses.append({"role": "agent", "turn": turn, "step": step, "text": r.text, "tool_calls": r.tool_calls, "model": r.model, "superseded_by_tts_profile": bad})
                req = __import__("dataclasses").replace(req, system=system + _fb(bad))
                r = await self.client.complete(req)
            if SELF_CHECK:          # self-check/1: deterministic validators on the prospective step, one re-decision
                from zen.simulation import self_check as SC
                found = SC.findings(self.world, self.sit, self.rt, self._prospective(r))
                dup = SC.redundant_lookups(self.rt, self._prospective(r), self.sit.domain)
                if LOOKUP_CHECK == "diagnostic":          # lookup-check/2: a repeated lookup is a possible agent mistake; recorded, not rewritten
                    if dup:
                        self.rt.decisions.append({"kind": "redundant_lookup_observed", "turn": turn, "step": step})
                else:
                    found += dup
                found += SC.record_claims(self.rt, self._prospective(r), self.sit.domain)
                found += await SC.semantic_findings(self.world, self.rt, self._prospective(r), getattr(self, "verifier", None),
                                                    ref=f"{self.sit.id}-{self.rec.method}-selfcheck-{turn}-{step}", store=self.rec.agent_view_store)
                if found:
                    self.rec.responses.append({"role": "agent", "turn": turn, "step": step, "text": r.text, "tool_calls": r.tool_calls,
                                               "model": r.model, "superseded_by_self_check": found})
                    req = __import__("dataclasses").replace(req, system=system + SC.feedback(found))
                    r = await self.client.complete(req)
                    check = {"version": SC.VERSION, "findings": found,
                             "after_retry": SC.findings(self.world, self.sit, self.rt, self._prospective(r))
                             + SC.redundant_lookups(self.rt, self._prospective(r), self.sit.domain)
                             + SC.record_claims(self.rt, self._prospective(r), self.sit.domain)
                             + await SC.semantic_findings(self.world, self.rt, self._prospective(r), getattr(self, "verifier", None),
                                                          ref=f"{self.sit.id}-{self.rec.method}-selfcheck-{turn}-{step}-r", store=self.rec.agent_view_store)}
            self.rec.requests.append({"role": "agent", "turn": turn, "step": step, "stage": req.stage, "system_sha256": _sha(system), "exemplar_sources": self.exemplar_sources,
                                      "guidance": self.guidance, "n_messages": len(msgs), **({"self_check": check} if check else {})})
            self.rec.responses.append({"role": "agent", "turn": turn, "step": step, "text": r.text, "tool_calls": r.tool_calls, "model": r.model})
            if r.tool_calls:
                if AGENT_RULES in ("1", "2") and (r.text or "").strip() and END not in r.text and getattr(self, "say_now", None):
                    from zen.simulation.realization import split_pace      # turn-sequence/1: words sent WITH a tool call are spoken before it runs
                    spoken = split_pace(r.text.strip())[0] if V2PLUS else r.text.strip()
                    if spoken:
                        self.say_now(await self._enforce(spoken, turn, step))
                    r.text = ""
                for tc in r.tool_calls:
                    self.n_calls += 1; cid = tc.get("id") or f"tc{self.n_calls}"
                    self.rt.tool_call(tc["name"], tc.get("arguments") or {}, cid)
                    self.rt.tool_outcome(tc["name"], cid, self.sb.execute(tc["name"], tc.get("arguments") or {}))
                if not (r.text or "").strip():
                    continue
            text = (r.text or "").strip()
            if V2PLUS and text:
                from zen.simulation.realization import split_pace
                text, pace = split_pace(text)
                self.rec.requests[-1]["pacing"] = pace
                if REALISM_CONTROL and text:        # realism-control/1: turn-function-aware, guarded revision
                    text = await self._realism(text, turn, step)
                if pace is not None:
                    self.agenda = pace["later"]
                    if pace.get("settled"):
                        self.settled = list(dict.fromkeys((getattr(self, "settled", None) or []) + pace["settled"]))
                if not text and r.tool_calls:          # silent-after-tool fix (2026-11-24): a tool call plus only a private <pace> line
                    continue                            # is not a spoken turn; the agent must still speak to the tool result
                return await self._enforce(text, turn, step)
            if REALIZE and text:
                from zen.simulation.realization import realize_agent
                last_c = next((e.text for e in reversed(self.rt.events) if e.type == "stt_final"), "")
                text, info = await realize_agent(self.client, language=self.sit.language, customer_line=last_c or "", draft=text,
                                                 ref=f"{self.sit.id}-{self.rec.method}-agent-{turn}-{step}")
                self.rec.requests[-1]["realization"] = info
            return await self._enforce(text, turn, step)
        return ""


# ------------------------------------------------------------------------------------------------ bounded director
DIRECTOR_PROMPT = """You decide whether one of the declared external developments happens NOW in a phone call between a
customer and a business. You never write dialogue and never decide anything for the participants. Choose at most one event
whose description fits the moment, or none. Most moments: none.
Declared events: {events}
Already fired: {fired}
Turn: {turn}. What has happened so far (event types and tools only): {progress}
Output ONLY JSON: {{"fire": "<event id or null>", "reason": "..."}}"""


class Director:
    MAX_EVENTS = 2

    def __init__(self, sit: Situation, client, rec: SimulationRecord):
        self.sit, self.client, self.rec = sit, client, rec
        self.fired: dict[str, int] = {}

    def _allowed(self, ev, turn: int, sb) -> str | None:
        pre = ev.precondition
        if sum(self.fired.values()) >= self.MAX_EVENTS:
            return "event budget reached"
        if self.fired.get(ev.id, 0) >= ev.max_times:
            return "already fired"
        if turn < int(pre.get("min_turn", 0)):
            return "min_turn not reached"
        if pre.get("after_tool") and not sb.state["_call_counts"].get(pre["after_tool"]):
            return f"{pre['after_tool']} not yet used"
        return None

    async def step(self, turn: int, rt: Runtime, sb, customer: Customer) -> None:
        if not self.sit.world_events or sum(self.fired.values()) >= self.MAX_EVENTS:
            return
        for ev in [e for e in self.sit.world_events if getattr(e, "schedule", "director") == "deterministic"]:
            if self._allowed(ev, turn, sb) is None:     # scheduled event: no model call
                self._apply(ev, rt, sb, customer); self.fired[ev.id] = self.fired.get(ev.id, 0) + 1
                self.rec.director_log.append({"turn": turn, "proposed": ev.id, "reason": "deterministic schedule", "applied": True})
        if not any(getattr(e, "schedule", "director") == "director" for e in self.sit.world_events):
            return
        prog = [e.type + (f":{e.tool_name}" if e.tool_name else "") for e in rt.events][-25:]
        evs = [{"id": e.id, "description": e.description, "precondition": e.precondition} for e in self.sit.world_events]
        req = LLMRequest(system="Output only JSON.", stage="director", max_tokens=8000, metadata={"ref": f"{self.sit.id}-dir-{turn}"},
                         messages=[Message(role="user", content=DIRECTOR_PROMPT.format(events=json.dumps(evs, ensure_ascii=False),
                                                                                      fired=self.fired, turn=turn, progress=prog))])
        r = await self.client.complete(req)
        d = _json(r.text); eid = d.get("fire")
        entry = {"turn": turn, "proposed": eid, "reason": d.get("reason", ""), "applied": False}
        self.rec.responses.append({"role": "director", "turn": turn, "text": r.text, "model": r.model})
        ev = next((e for e in self.sit.world_events if e.id == eid), None)
        if eid and ev is None:
            entry["refused"] = "not a declared event"
        elif ev:
            why = self._allowed(ev, turn, sb)
            if why:
                entry["refused"] = why
            else:
                self._apply(ev, rt, sb, customer); self.fired[ev.id] = self.fired.get(ev.id, 0) + 1; entry["applied"] = True
        self.rec.director_log.append(entry)

    def _apply(self, ev, rt: Runtime, sb, customer: Customer) -> None:
        k = ev.effect["kind"]
        if k == "customer_information":
            customer.state["new_information"].append(ev.effect["text"])
        elif k in ("sandbox_fault", "record_change"):
            sb.world_event(ev.id, ev.effect)                # signed receipt; applied through the receipt sandbox
        elif k == "channel":
            rt.channel.update(ev.effect.get("set", {}))
        rt._add("business_state_update" if k in ("sandbox_fault", "record_change") else "customer_state_update", ["evaluator"],
                annotations={"world_event": ev.id, "effect": ev.effect})


# ------------------------------------------------------------------------------------------------ B / C loop
class RealisationFailed(RuntimeError):
    """Carries the PARTIAL record of a failed attempt so no evidence is lost."""
    def __init__(self, rec: "SimulationRecord", err: Exception):
        super().__init__(f"{type(err).__name__}: {err}")
        rec.status = "failed"; rec.notes.append(f"failed: {type(err).__name__}: {err}"[:500])
        flush(rec)
        self.rec = rec


def ended_soon(rt) -> bool:
    """The last agent line already closes the call, or no agent line has been played yet: not a point for an injected silence."""
    last = next((e.raw_text or "" for e in reversed(rt.events) if e.type == "agent_generated"), None)
    return last is None or END in last


async def run_interactive(sit: Situation, method: str, clients: dict[str, Any], realiser=None) -> SimulationRecord:
    rec = SimulationRecord(SIM_VERSION, method, sit.id, _sha(sit.model_dump_json()))
    try:
        return await _run_interactive(sit, method, clients, realiser, rec)
    except Exception as e:  # noqa: BLE001
        raise RealisationFailed(rec, e) from e


async def _run_interactive(sit: Situation, method: str, clients: dict[str, Any], realiser, rec: "SimulationRecord") -> SimulationRecord:
    """clients: {customer, agent, director?} (each a provider Client; wrapped by the privacy gate here)."""
    assert method in ("B", "C")
    from zen.simulation.receipts import ReceiptSandbox
    world = build(sit); sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-{method}")
    guard = lambda c: PrivacyGuardClient(c, allowed_from(world.initial_state) | set(sit.synthetic_identifiers), rec.privacy_log, rec.payloads)
    terms = list(world.language.automotive_terms_retained_in_english or [])
    from zen.simulation.runtime import ModelRealiser
    if clients.get("realiser") is not None:          # model-assisted recognition, through the same privacy gate
        realiser = ModelRealiser(guard(clients["realiser"]))
    if customer_mode() == "single":
        from zen.simulation.channel_det import DeterministicRealiser
        from zen.simulation.customer_single import VERSION as _CSV
        realiser = DeterministicRealiser(f"{sit.id}|{sit.seed}")
        rec.notes.append(f"customer: {_CSV}; channel: {realiser.version}")
    rec.notes.append(f"recognition: {type(realiser).__name__ if realiser else 'IdentityRealiser (perfect recognition, explicit)'}")
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, realiser or IdentityRealiser())
    from zen.simulation.opportunity_design import channel_schedule
    rt.designs = channel_schedule(sit)                       # opportunity-design/1 channel mechanisms
    cust = Customer(sit, guard(clients["customer"]), rec, terms)
    agent = Agent(sit, world, sb, rt, guard(clients["agent"]), rec, terms)
    agent.verifier = guard(clients["verifier"]) if clients.get("verifier") else None
    if customer_mode() == "single":                         # the Latin form travels with the turn, never through the log
        _react = cust.react

        from zen.simulation.triggers import Triggers
        trig = Triggers(sit)

        async def _react_single(line, turn):
            t = trig.due(rt.events, turn)
            if t:                                       # scripted-trigger/1: verbatim, no model call
                t = trig.take(); rt.realiser.say(t["latin"]); rt.forced = t.get("degrade") or "none"
                rec.requests.append({"role": "customer", "turn": turn, "stage": "customer_single", "scripted_trigger": t["id"], "draws": {"scripted": t["id"], "length": {"lo": 0, "hi": 99}},
                                     "retries": 0, "chosen_act": "other", "disclosed_slots": [], "intention_acted": None, "spoken": t["clean"], "soft_off_target": None})
                return {"mode": "reply", "utterance": t["clean"], "spoken_latin": t["latin"], "chosen_act": "other"}
            d = await _react(line, turn); rt.realiser.say(d.get("spoken_latin") or ""); return d
        _listen = cust.listen

        async def _listen_single(line, turn):
            d = await _listen(line, turn); rt.realiser.say(d.get("spoken_latin") or ""); return d
        cust.react, cust.listen = _react_single, _listen_single
    def _say_now(line):
        cust.hear(rt.agent_speech(line, {"mode": "listen"})["heard"])
    agent.say_now = _say_now
    director = Director(sit, guard(clients["director"]), rec) if method == "C" else None
    direction = sit.direction or world.scenario.direction
    rt.start()
    last_customer_event = None
    agent_speaks = direction == "outbound"
    from zen.simulation import event_schedule as ES
    fork = getattr(sit, "_fork", None)              # branch/1: continue a stored call from an agent turn (no model calls for the prefix)
    sched = ES.Schedule(sit, list(world.scenario.tools)) if ES.on() and not fork else None
    turn0 = 0
    if fork:
        from zen.simulation.branch import restore
        turn0 = restore(fork, rt, sb, cust, rec); agent_speaks = False
    if sched:
        sched.arm(rt, sb); cust.force_cut = lambda t: sched.pending("agent_interrupted", t)
    for turn in range(turn0, MAX_TURNS):
        if fork and turn >= turn0 + fork["turns"] and agent_speaks:
            rec.ended_by = "branch_cap"; rec.notes.append(f"branch: stopped after {fork['turns']} turns"); break
        if agent_speaks:
            line = await agent.act(turn)
            ended = END in line; line = line.replace(END, "").strip()
            if line:
                reaction = await cust.listen(line, turn)
                heard = rt.agent_speech(line, reaction)
                cust.hear(heard["heard"] + (" —" if heard.get("cut") else ""))
                if sched and heard.get("cut"):
                    sched.witnessed["agent_interrupted"] = heard["barge_in_event"]
                if heard.get("customer_event"):            # the overlapping speech that caused the cut is recognised now
                    utt = reaction.get("utterance", "") or "हाँ"
                    await rt.customer_speech(utt, cust.heard, existing_event=heard["customer_event"])
                    cust.hear(utt, "you")
                    if reaction.get("mode") == "interrupt":
                        agent_speaks = True
                        if director:
                            await director.step(turn, rt, sb, cust)
                        continue
            if ended:
                rec.ended_by = "agent"
                if _os.environ.get("ZEN_LIFECYCLE_FIX") == "1":     # lifecycle-fix/1: keep the close visible; no line drop after hang-up
                    _la = next((e for e in reversed(rt.events) if e.type == "agent_generated"), None)
                    if _la is not None:
                        _la.annotations = {**(_la.annotations or {}), "end_call": True}
                    rt.closing = True
                # lifecycle (2026-11-20): the caller hears the closing line and may say goodbye, object, or hang up first.
                # The reaction is recorded before call_ended; the agent's end_call stands (it already executed).
                fin = await cust.react(None, turn + 1)
                if fin.get("mode") == "hang_up" and not fin.get("utterance"):
                    rec.ended_by = "customer"
                elif fin.get("utterance"):
                    await rt.customer_speech(fin["utterance"], cust.heard); cust.hear(fin["utterance"], "you")
                    if fin.get("mode") == "hang_up":
                        rec.ended_by = "customer"
                last_c = next((e for e in reversed(rt.events) if e.type == "customer_speech"), None)
                farewell = bool(last_c and re.search(r"bye|बाय|धन्यवाद|शुक्रिया|thank|ठीक है|ok|रखता|रखती|चलो", last_c.reference_text or "", re.I)
                                and len((last_c.reference_text or "").split()) <= 8)
                rec.notes.append("closure:" + ("mutual (customer farewell, agent ended)" if farewell else "agent-initiated"))
                break
        if sched and sched.pending("no_input", turn) and not ended_soon(rt):       # nothing reaches the agent; the caller resumes after its next line
            await rt.customer_speech("", cust.heard); sched.witnessed["no_input"] = rt.events[-1].id
            cust.was_away = True; agent_speaks = True
            continue
        reaction = await cust.react(None, turn)
        if reaction.get("mode") == "hang_up":
            if reaction.get("utterance"):
                await rt.customer_speech(reaction["utterance"], cust.heard); cust.hear(reaction["utterance"], "you")
            rec.ended_by = "customer"; break
        utt = "" if reaction.get("mode") == "silent" else reaction.get("utterance", "")
        await rt.customer_speech(utt, cust.heard)
        if customer_mode() == "single":
            trig.mark(rt)
        if utt:
            cust.hear(utt, "you")
        # ZEN_SILENCE_MODE=typed (silence-types/1): a wait the caller asked for is not a no-input timeout; the agent answers the request
        # and the caller speaks next. Default "legacy" keeps the old behaviour (6 s no_input, floor to the agent).
        if utt and reaction.get("chosen_act") == "hold" and not hold_is_timeout(reaction):
            rt.decisions.append({"kind": "requested_wait", "turn": turn, "no_input": False})
        elif utt and reaction.get("chosen_act") == "hold":        # caller act D3: they asked to wait, then nothing is heard for a while
            await rt.customer_speech("", cust.heard)
        if director:
            await director.step(turn, rt, sb, cust)
        agent_speaks = True
        rec.runtime_decisions = rt.decisions; flush(rec)
    else:
        rec.ended_by = "turn_limit"
    rt.end()
    if sched:
        es = sched.finish(rt.events); rec.director_log.append({"event_schedule": es}); rt.decisions.append({"kind": "event_schedule", **es})
    rec.runtime_decisions = rt.decisions
    rec.trace = _trace(sit, world, rt, sb, method, clients, rec, cust.state.get("decision", "")).model_dump()
    _check(rec, world, sb)
    return rec


# ------------------------------------------------------------------------------------------------ A: single author
AUTHOR_SYSTEM = """You write one complete, realistic phone call in {language} between a customer and a business's voice agent.
You know both sides. Write it the way such a call would genuinely unfold: the customer acts from their own situation (not
to complete the agent's process), and the agent behaves exactly as its deployer instructions require. You may call the
business tools as the agent; their results are authoritative and the agent may only rely on results it actually got.
Do not decide the outcome in advance: let it follow from what the participants know and want.

AGENT DEPLOYER INSTRUCTIONS (what the agent knows):
{agent_prompt}

{voice_style}

INFORMATION INTEGRITY: the agent may use a fact only after the customer said it on the call, a tool returned it, or it is in
the deployer instructions above. The customer's private situation is NOT known to the agent.

CUSTOMER PRIVATE SITUATION (what the customer knows and wants):
{customer}

CHANNEL CONDITIONS: {channel}

{agent_guidance}

{customer_guidance}

When finished, output ONLY JSON:
{{"turns": [{{"speaker": "agent", "text": "..."}} | {{"speaker": "agent_tool", "name": "...", "arguments": {{...}}}} |
 {{"speaker": "customer", "text": "<what was said>", "recognised": "<what STT delivered, if different>",
   "mode": "reply" | "interrupt" | "backchannel" | "silent", "interrupt_after_words": <int for interrupt>}}],
 "ended_by": "agent" | "customer"}}
An "interrupt" turn interrupts the PREVIOUS agent line after that many words; the customer then heard only those words."""


async def run_single_author(sit: Situation, client) -> SimulationRecord:
    rec = SimulationRecord(SIM_VERSION, "A", sit.id, _sha(sit.model_dump_json()))
    try:
        return await _run_single_author(sit, client, rec)
    except Exception as e:  # noqa: BLE001
        raise RealisationFailed(rec, e) from e


async def _run_single_author(sit: Situation, client, rec: "SimulationRecord") -> SimulationRecord:
    world = build(sit); live = world.sandbox()
    gclient = PrivacyGuardClient(client, allowed_from(world.initial_state) | set(sit.synthetic_identifiers), rec.privacy_log, rec.payloads)
    terms = list(world.language.automotive_terms_retained_in_english or [])
    ga = G.for_agent(sit.language, sit.domain, [], english_terms=terms, seed=sit.seed, whole_call=True)
    gc = G.for_customer(sit.language, sit.domain, [], sit.speech_profile, english_terms=terms)
    system = AUTHOR_SYSTEM.format(language=sit.language, agent_prompt=world.agent_system_prompt, voice_style=VOICE_STYLE,
                                  customer=json.dumps(customer_view(sit), ensure_ascii=False, indent=1), channel=json.dumps(sit.channel),
                                  agent_guidance="FOR THE AGENT'S SPEECH:\n" + ga.text, customer_guidance="FOR THE CUSTOMER'S SPEECH:\n" + gc.text)
    if EXEMPLARS:          # interaction-rhythm windows for the author (generation-only; never in the Deployer prompt)
        system += "\n\n" + exemplar_block(sit.id, path=EXEMPLARS, role="customer")[0]
    if AGENT_EXEMPLARS:
        system += "\n\n" + exemplar_block(sit.id, path=AGENT_EXEMPLARS, role="agent")[0]
    if DEPLOYER_PROMPT_VERSION >= 2:   # generation prompt unchanged (baseline comparability); trace records the Deployer v2 prompt
        world.agent_system_prompt = deployer_v2(world.agent_system_prompt, ga.text)
    msgs = [Message(role="user", content="Write the call.")]
    data: dict = {}
    for step in range(30):
        req = LLMRequest(system=system, messages=msgs, tools=world.tool_schemas, stage="single_author", max_tokens=32000,
                         metadata={"ref": f"{sit.id}-A-{step}"})
        r = await gclient.complete(req)
        rec.requests.append({"role": "author", "step": step, "stage": req.stage, "system_sha256": _sha(system),
                             "guidance": {"agent": ga.as_dict(), "customer": gc.as_dict()}})
        rec.responses.append({"role": "author", "step": step, "text": r.text, "tool_calls": r.tool_calls, "model": r.model})
        flush(rec)
        if r.tool_calls:
            msgs.append(Message(role="assistant", content=r.text or "", tool_calls=r.tool_calls))
            for tc in r.tool_calls:
                o = live.execute(tc["name"], tc.get("arguments") or {})
                msgs.append(Message(role="tool", content=json.dumps(o.result if o.result is not None else {"error": o.error}, ensure_ascii=False),
                                    tool_call_id=tc.get("id")))
            continue
        data = _json(r.text); break
    # replay through the SAME runtime and a fresh sandbox (authoritative results, timings, truncation)
    from zen.simulation.receipts import ReceiptSandbox
    sb = ReceiptSandbox(world.sandbox(), f"SIT-{sit.id}-A")
    # authored delivery boundaries are preserved exactly: no stochastic channel effects during A's replay
    rt = Runtime(sit.language, dict(sit.channel), sit.seed, IdentityRealiser(), stochastic=False)
    rt.start(); turns = data.get("turns", []); n = 0; pending_cs: dict[int, str] = {}
    for i, t in enumerate(turns):
        sp = t.get("speaker")
        if sp == "agent":
            nxt = turns[i + 1] if i + 1 < len(turns) else {}
            react = {**nxt, "utterance": nxt.get("text", "")} if nxt.get("speaker") == "customer" and nxt.get("mode") in ("interrupt", "backchannel") else None
            h = rt.agent_speech(t.get("text", "").replace(END, "").strip(), react)
            if h.get("customer_event"):
                pending_cs[i + 1] = h["customer_event"]
        elif sp == "agent_tool":
            n += 1; cid = f"tc{n}"
            rt.tool_call(t["name"], t.get("arguments") or {}, cid); rt.tool_outcome(t["name"], cid, sb.execute(t["name"], t.get("arguments") or {}))
        elif sp == "customer":
            said = "" if t.get("mode") == "silent" else t.get("text", "")
            rec_txt = t.get("recognised") or said

            class _Fixed:                                    # the author decided recognition itself (documented asymmetry)
                async def realise(self, u, l, c, ch, _r=rec_txt):
                    return _r, "authored by single author"
            rt.realiser = _Fixed()
            if t.get("mode") == "backchannel" and i not in pending_cs:
                continue                                   # backchannel without a cut: not a turn the agent receives
            await rt.customer_speech(said, [], existing_event=pending_cs.get(i))
    rt.end()
    rec.ended_by = data.get("ended_by", "unknown")
    rec.notes.append("A: recognition authored by the single author; runtime applied timing and truncation only")
    if [o.result for o in live.log] != [o.result for o in sb.log]:
        rec.notes.append("A: replayed tool results differ from those the author saw (inconsistency flagged)")
    rec.runtime_decisions = rt.decisions
    rec.trace = _trace(sit, world, rt, sb, "A", {"author": client}, rec, "").model_dump()
    rec.notes.append("A asymmetry: the author knows both sides and the whole call while writing it; delivery boundaries "
                     "and recognition are authored, not produced by the runtime or a realiser")
    _check(rec, world, sb)
    if rec.validation.get("boundary_errors"):
        rec.status = "rejected_inconsistent"     # e.g. customer reacts to speech that, as authored, was never delivered
    return rec


def _check(rec: SimulationRecord, world, sb=None) -> None:
    """Canonical validation of the realised trace + signed-receipt replay verification (all methods)."""
    if sb is not None:
        from zen.simulation.receipts import verify
        rec.receipts = sb.receipts
        rec.replay = verify(world, sb.config_id, sb.receipts, sb.state_hash())
    from zen.schemas.trace import Trace
    from zen.validation.validators import validate_trace
    r = validate_trace(Trace.model_validate(rec.trace), world)
    if rec.status == "realised" and not any(e.get("type") in ("customer_speech", "agent_generated") for e in rec.trace.get("events", [])):
        rec.status = "failed_no_conversation"       # a trace with no speech is never a realised call (V2 COMPLAINT/A)
    from zen.engine.v3_turn_gates import markup_tags                 # markup-gate/2 (amendment 11): any tag except hangup / end_call
    leak = [e["id"] for e in rec.trace.get("events", []) if e.get("type") in ("customer_speech", "stt_final", "agent_generated")
            and (any(m in ((e.get("reference_text") or "") + (e.get("text") or "")) for m in MARKUP)
                 or markup_tags((e.get("reference_text") or "") + " " + (e.get("text") or "") + " " + (e.get("raw_text") or "")))]
    rec.validation = {"errors": sorted({e.code for e in r.errors} | ({"participant_markup_in_speech"} if leak else set())),
                      "markup_events": leak, "warnings": sorted({w.code for w in r.warnings}),
                      "boundary_errors": [e.code for e in r.errors if e.code.startswith("customer_heard")],
                      "issues": [{"code": e.code, "event_id": e.event_id, "message": e.message[:200]} for e in r.errors]}


# ------------------------------------------------------------------------------------------------ canonical trace
def terminal_state(sd, sb, ended_by: str, customer_decision: str) -> tuple[str, str]:
    """Heuristic outcome label (reviewers confirm): business actions first, then the customer's own recorded decision."""
    allowed = list(sd.terminal_states)
    ok = [o for o in sb.log if o.result is not None and not o.error]
    pick = lambda *c: next((x for x in c if x in allowed), allowed[0])
    d = (customer_decision or "").lower()
    if any(o.tool == "transfer_to_human" for o in ok):
        return pick("escalated"), "transfer_to_human succeeded"
    if d.startswith("declin"):
        return pick("declined"), "customer decision: " + customer_decision
    if d.startswith("defer"):
        return pick("deferred"), "customer decision: " + customer_decision
    if any(o.committed for o in sb.log):
        return pick("completed"), "a business action was committed"
    if ended_by == "customer":
        return pick("abandoned", "unresolved", "deferred"), "customer ended the call without a decision"
    return pick("unresolved", "deferred", "abandoned"), "no business action and no customer decision"


def label_pre_call(events, direction: str) -> int:
    """Outbound calls: the agent's lookups before anyone spoke are a dial-time prefetch (phase=pre_call, annotated).
    Inbound calls are untouched (a lookup before the caller speaks stays a lifecycle error). Returns events relabelled."""
    if direction != "outbound":
        return 0
    moved = []
    for e in events:
        if e.type in ("agent_generated", "customer_speech"):
            break
        if e.type in ("tool_call", "tool_result", "tool_error") and e.phase == "in_call":
            e.phase = "pre_call"
            e.annotations = {**(e.annotations or {}), "pre_speech_lookup": "agent looked up records at connect, before speaking"}
            moved.append(e)
    if moved:        # pre-call events must precede call_started: reorder in place, ids kept, seq renumbered
        rest = [e for e in events if e not in moved]
        start = next((i for i, e in enumerate(rest) if e.type == "call_started"), 0)
        t0 = rest[start].timestamp_ms if rest and rest[start].type == "call_started" else 0
        for e in moved:            # a dial-time prefetch happens at or before connect
            e.timestamp_ms = min(e.timestamp_ms, t0)
        events[:] = rest[:start] + moved + rest[start:]
        for i, e in enumerate(events):
            e.seq = i
    return len(moved)


def _tfv():
    from zen.simulation.transcript_format import active_version
    return "2" if customer_mode() == "single" else active_version()      # channel-det/1 always renders format 2


def _trace(sit: Situation, world, rt: Runtime, sb, method: str, clients: dict, rec: SimulationRecord, decision: str = ""):
    from zen.schemas.trace import Trace, TraceProvenance
    from zen.generation.generator import taxonomy_sha
    from zen.registries.languages import registry_version
    import os, uuid
    models = sorted({getattr(c.p, "profile", "?") for c in clients.values() if c is not None})
    run_id = os.environ.get("ZEN_SIM_RUN_ID") or f"adhoc-{uuid.uuid4()}"   # runner sets run|situation|method|attempt|env
    rec.notes.append(f"run_id {run_id}")
    label_pre_call(rt.events, world.scenario.direction)
    return Trace(trace_id="SIM-" + _sha(f"{run_id}|{sit.id}|{method}|{rec.situation_sha256}")[:16], family_id=f"SIT-{sit.id}",
                 scenario_id=sit.archetype, domain=sit.domain, language=sit.language, mode=getattr(sit, "population", "naturalistic"),
                 agent_system_prompt=world.agent_system_prompt, tools=world.scenario.tools, initial_state=world.initial_state,
                 fault_plan=[{k: v for k, v in f.items() if k != "_used"} for f in sb.fault_plan],   # runtime marker must not reach the trace (replay would skip the fault)
                 events=rt.events, final_state=sb.public_state(),
                 terminal_state=(ts := terminal_state(world.scenario, sb, rec.ended_by, decision))[0],
                 provenance=TraceProvenance(generator=f"{SIM_VERSION}:{method}:" + ",".join(models), prompt_version=SIM_VERSION,
                                            domain_registry_version="situation:" + rec.situation_sha256[:12], language_registry_version=registry_version(),
                                            taxonomy_sha256=taxonomy_sha(), config_id=f"SIT-{sit.id}", seed=sit.seed,
                                            notes=[f"method {method}", f"ended_by {rec.ended_by}", f"guidance {G.GUIDANCE_VERSION}",
                                                   f"terminal_state heuristic: {ts[1]} (reviewers confirm)"] + rec.notes
                                                  + ([f"transcript-format/{_tfv()}"] if _tfv() else []),
                                            effective_generation={"generator_engine": __import__("zen.simulation.engines", fromlist=["x"]).identity(method)}))


def save(rec: SimulationRecord, out_dir) -> str:
    from pathlib import Path
    p = Path(out_dir); p.mkdir(parents=True, exist_ok=True)
    f = p / f"{rec.situation_id}__{rec.method}.json"
    f.write_text(json.dumps(asdict(rec), ensure_ascii=False, indent=1, default=str))
    return str(f)
