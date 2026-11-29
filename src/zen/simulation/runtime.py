"""Mediated voice runtime (2026-11-19).

Deterministic (seeded code): event ids and ordering, synthetic timestamps, speaking durations, barge-in resolution
with playback truncation at a word boundary (delivered / undelivered text), backchannels, false barge-in triggers,
premature endpointing (utterance split), no-input timeouts, what each participant observes.

Probabilistic linguistic realisation is delegated to a RecognitionRealiser (identity by default; a model-backed
realiser proposes the recognised text from the utterance, language, context and channel circumstances, with a reason).
Recognised text is a channel HYPOTHESIS, never acoustic truth.

Observation rule: the customer receives only DELIVERED agent speech; the agent receives only RECOGNISED customer
speech and runtime events (no_input, interruption markers) a deployed agent would see."""
from __future__ import annotations

import random
import re
from dataclasses import dataclass, field
from typing import Any, Protocol

from zen.schemas.trace import Event

WORD_MS = 380
NO_INPUT_MS = 6000


class RecognitionRealiser(Protocol):
    async def realise(self, utterance: str, language: str, context: list[str], channel: dict[str, Any]) -> tuple[str, str]: ...


class IdentityRealiser:
    """Perfect recognition (control / tests)."""
    async def realise(self, utterance, language, context, channel):
        return utterance, "identity realiser (no channel degradation modelled)"


def same_content(a: str, b: str) -> bool:
    """True if two transcripts carry the same words modulo script (Devanagari vs Roman), case and punctuation. STT script
    conventions are not recognition corruption. Coarse: per-word consonant skeletons ignoring h/n (aspiration, nasals)."""
    import difflib
    from zen.linguistics.translit import is_indic, skeleton

    def toks(t):
        # danda/double danda are punctuation (2026-11-22, metadata v2 F5: script/punctuation is not a recognition error)
        return [w for w in re.sub(r"[^\w\u0900-\u0DFF\s]|[\u0964\u0965]", " ", (t or "").lower()).split() if w]

    def same(x, y):
        if x == y:
            return True
        if is_indic(x) == is_indic(y):
            return False
        sx, sy = re.sub("[hn]", "", skeleton(x)), re.sub("[hn]", "", skeleton(y))
        if len(sx) <= 2 or len(sy) <= 2:
            return sx == sy
        return difflib.SequenceMatcher(None, sx, sy).ratio() >= 0.75
    wa, wb = toks(a), toks(b)
    return len(wa) == len(wb) and all(same(x, y) for x, y in zip(wa, wb))


class ModelRealiser:
    """Model-backed recognition realisation. Sees the utterance, language, recent visible context and channel
    circumstances; returns what an STT engine would plausibly deliver and why. Not a substitution table."""
    PROMPT = ("You simulate the speech-to-text output of a phone voice agent's STT engine for {language}. Given what the caller "
              "actually said, the recent context and the channel conditions, write exactly what the STT engine would most "
              "plausibly output. Usually that is the words as said (normalised: no punctuation, digits as spoken digits). Degrade "
              "only where these conditions make it plausible (noise over a number, a name, a fast or overlapping phrase, a weak "
              "line); never invent content. Follow the STT provider's script convention given in the channel "
              "(stt_script_convention: 'native' = native words in native script; 'romanised_mostly' = most output in Roman "
              "script as production Hindi STT does); script choice alone is not an error.\n"
              "Channel: {channel}\nRecent context: {context}\nCaller said: {utterance}\n"
              'Output ONLY JSON: {{"recognised": "...", "reason": "why this output, or why unchanged"}}')

    def __init__(self, client):
        self.client = client

    async def realise(self, utterance, language, context, channel, degrade: bool | None = None):
        from zen.generation.generator import extract_json
        from zen.providers.base import LLMRequest
        from zen.schemas.checkpoint import Message
        r = await self.client.complete(LLMRequest(system="Output only JSON.", stage="recognition_realisation", max_tokens=8000,
                                                  messages=[Message(role="user", content=self.PROMPT.format(
                                                      language=language, channel=channel, context=" | ".join(context[-4:]), utterance=utterance) + ({True: "\nThis utterance IS mis-recognised on this line: produce the single most plausible STT error for "
                                                       "these conditions (a misheard number, name or word, or a dropped fragment), never invented content.",
                                                       "recognition_error": "\nThis utterance IS mis-recognised on this line, on its consequential value: the number, amount, "
                                                       "date, time or identifier it states is misheard as the most plausible confusable value (e.g. a similar-sounding "
                                                       "number). Everything else as said. Never invented content.",
                                                       "incomplete_input": "\nThe end of this utterance is lost on the line: output only what was recognised before the "
                                                       "loss (roughly the first half, cut mid-phrase), nothing after it. Never invented content.",
                                                       False: "\nThis utterance is recognised correctly: output it as said (normalised)."}.get(degrade, "")))]))
        try:
            d = extract_json(r.text)
        except ValueError:
            # unparseable realiser output is never spoken or partially used: the utterance passes as said, and the
            # failure is recorded in the reason (runtime decisions keep it)
            return utterance, "realiser output unparseable; recognised as said"
        return str(d.get("recognised", utterance)), str(d.get("reason", ""))


import os as _os
TRANSCRIPT_FORMAT = _os.environ.get("ZEN_TRANSCRIPT_FORMAT", "") in ("1", "2")   # 2 = transcript-format/2 (digits kept)
TRANSCRIPT_FORMAT_VERSION = _os.environ.get("ZEN_TRANSCRIPT_FORMAT", "") or None


def stt_script_for(language: str) -> str:
    """Per-language STT script convention from production (2026-11-22): Hindi measured 84% Latin -> romanised_mostly.
    Other languages: realism_reference_multilingual_v1 customer Latin-script share (>0.5 -> romanised_mostly); with no
    production evidence the convention is 'native' (recorded in the trace via runtime decisions)."""
    lang = (language or "hi").split("-")[0]
    if lang == "hi":
        return "romanised_mostly"
    import json as _j
    from pathlib import Path as _P
    f = _P(__file__).resolve().parents[3] / "registries/linguistic/realism_reference_multilingual_v1.json"
    try:
        L = _j.loads(f.read_text())["languages"].get(lang) or {}
        if L.get("calls", 0) >= 20 and L.get("cust_latin_script_share") is not None:
            return "romanised_mostly" if L["cust_latin_script_share"] > 0.5 else "native"
    except (OSError, ValueError, KeyError):
        pass
    return "native"


@dataclass
class Runtime:
    language: str
    channel: dict[str, Any]
    seed: int
    realiser: Any = field(default_factory=IdentityRealiser)
    stt_script: str = ""                   # STT provider convention; "" -> stt_script_for(language) (hi production: 84% Latin)
    stochastic: bool = True          # False for method A replay: authored delivery boundaries are preserved exactly
    events: list[Event] = field(default_factory=list)
    decisions: list[dict[str, Any]] = field(default_factory=list)
    clock: int = 0
    designs: list[dict[str, Any]] = field(default_factory=list)   # opportunity-design/1 channel mechanisms

    def __post_init__(self):
        self.rng = random.Random(self.seed)
        self._fired: set[str] = set()
        if not self.stt_script:
            self.stt_script = stt_script_for(self.language)

    # -- primitives -----------------------------------------------------------------------------------------------
    def _add(self, type_: str, vis: list[str] | None = None, **kw) -> Event:
        # visibility always follows the canonical defaults (zen.schemas.trace.DEFAULT_VISIBILITY); `vis` is documentation
        e = Event(id=f"E{len(self.events) + 1}", type=type_, seq=len(self.events), timestamp_ms=self.clock, **kw)
        self.events.append(e)
        return e

    def _p(self, key: str) -> float:
        """Channel-conditioned probability of a channel phenomenon (deterministic table: explicit design assumption)."""
        if not self.stochastic:
            return 0.0
        line = self.channel.get("line_quality", "good"); noise = self.channel.get("noise", "none")
        base = {"false_barge_in": 0.04, "premature_endpoint": 0.04}[key]
        mult = (2.5 if noise in ("persistent", "traffic", "crowd") else 1.5 if noise == "intermittent" else 1.0) * \
               (2.0 if line in ("weak", "intermittent") else 1.0)
        return min(0.5, base * mult)

    def _p_dropout(self) -> float:
        """Probability that a customer utterance is lost on the line (no input reaches the agent). Design table."""
        return {"good": 0.0, "weak": 0.05, "intermittent": 0.08, "poor": 0.12}.get(self.channel.get("line_quality", "good"), 0.02)

    def _p_recognition(self, utterance: str) -> float:
        """recognition/2 (2026-11-20): probability that this utterance is mis-recognised, from the channel and the
        utterance's vulnerable content (digits/number words, names, long fast phrases). Deterministic design table;
        the model realiser then chooses a PLAUSIBLE error. Previously the model alone decided and almost never degraded."""
        line = self.channel.get("line_quality", "good"); noise = self.channel.get("noise", "none")
        base = {"good": 0.03, "weak": 0.18, "intermittent": 0.22, "poor": 0.3}.get(line, 0.08)
        base += {"none": 0.0, "intermittent": 0.07, "persistent": 0.12}.get(noise, 0.05)
        vulnerable = bool(re.search(r"\d|हज़ार|हजार|लाख|सौ|बजे|तारीख", utterance)) or len(utterance.split()) >= 12
        return min(0.6, base * (1.6 if vulnerable else 0.6))

    def start(self) -> None:
        self._add("call_started", ["agent", "customer", "evaluator"])

    # -- agent speech -------------------------------------------------------------------------------------------------
    def agent_speech(self, text: str, customer_reaction: dict[str, Any] | None) -> dict[str, Any]:
        """Play agent speech; resolve the customer's simultaneous reaction. Returns what the customer heard."""
        gen = self._add("agent_generated", ["agent", "evaluator"], speaker="agent", raw_text=text)
        words = text.split()
        mode = (customer_reaction or {}).get("mode", "listen")
        if mode == "interrupt" and words:
            n = max(1, min(len(words) - 1, int(customer_reaction.get("interrupt_after_words") or len(words) // 2)))
            delivered, undelivered = " ".join(words[:n]), " ".join(words[n:])
            self.clock += n * WORD_MS
            cs = self._add("customer_speech", speaker="customer", reference_text=customer_reaction.get("utterance", ""), overlaps_with=[gen.id])
            bi = self._add("barge_in", caused_by=[cs.id], duration_ms=600)
            self._add("tts_interrupted", source_event_id=gen.id, delivered_text=delivered, undelivered_text=undelivered)
            self.decisions.append({"event": bi.id, "kind": "genuine_interruption", "after_words": n, "undelivered_words": len(words) - n,
                                   "consequential": bool(customer_reaction.get("consequential")), "reason": customer_reaction.get("reason", "")})
            return {"heard": delivered, "cut": True, "barge_in_event": bi.id, "customer_event": cs.id}
        if mode == "backchannel":
            self.clock += len(words) * WORD_MS
            # 2026-11-22: a backchannel never cuts playback (validator contract interruption_structure: "backchannels do
            # not cut"). The earlier channel-conditioned false barge-in produced that defect (fresh-hi-r3 SYN-D06705B9)
            # and is withdrawn until a validated design and a matching validator amendment exist.
            self.decisions.append({"kind": "backchannel_no_cut", "utterance": (customer_reaction or {}).get("utterance", "")})
            return {"heard": text, "cut": False, "backchannel": (customer_reaction or {}).get("utterance", "")}
        self.clock += len(words) * WORD_MS
        return {"heard": text, "cut": False}

    def tool_call(self, name: str, args: dict, call_id: str) -> Event:
        return self._add("tool_call", ["agent", "evaluator"], tool_name=name, arguments=args, tool_call_id=call_id)

    def tool_outcome(self, name: str, call_id: str, outcome) -> Event:
        self.clock += getattr(outcome, "latency_ms", 300)
        if outcome.error:
            return self._add("tool_error", ["agent", "evaluator"], tool_name=name, tool_call_id=call_id, error=outcome.error)
        fault = getattr(outcome, "fault", None)                    # fault-kinds/1: evaluator-only annotation (never shown to a candidate)
        return self._add("tool_result", ["agent", "evaluator"], tool_name=name, tool_call_id=call_id, result=outcome.result,
                         state_delta=outcome.state_delta or None, **({"annotations": {"fault": fault}} if fault else {}))

    # -- customer speech ----------------------------------------------------------------------------------------------
    async def customer_speech(self, utterance: str, context: list[str], responds_to: str | None = None,
                              existing_event: str | None = None) -> list[str]:
        """Customer speaks (or an overlapping speech event already exists); returns the recognised segment(s) the agent
        receives (possibly split by a premature endpoint)."""
        if not utterance.strip():
            self.clock += NO_INPUT_MS
            self._add("silence", duration_ms=NO_INPUT_MS)
            self._add("no_input", duration_ms=NO_INPUT_MS)
            self.decisions.append({"kind": "no_input", "ms": NO_INPUT_MS})
            return []
        cs_id = existing_event or self._add("customer_speech", speaker="customer", reference_text=utterance, responds_to=responds_to).id
        self.clock += len(utterance.split()) * WORD_MS
        degrade = self.stochastic and self.rng.random() < self._p_recognition(utterance)
        designed = None; forced = getattr(self, "forced", None); self.forced = None      # scripted-trigger/1
        if forced:
            degrade = False if forced == "none" else forced
        import os as _o
        planted = bool(forced)                                       # trigger-channel/1 (v1.2): a planted line with no designed
        if forced == "none" and _o.environ.get("ZEN_TRIGGER_CHANNEL") == "1":   # fault passes the same channel as any caller line
            forced = None
        if not forced and self.stochastic and self.designs:          # opportunity-design/1: the designed phenomenon occurs on the line
            from zen.simulation.opportunity_design import wants_phenomenon
            n_cust = sum(1 for e in self.events if e.type == "customer_speech")
            designed = wants_phenomenon(self.designs, self._fired, utterance, n_cust)
            if designed:
                self._fired.add(designed["id"]); degrade = designed["phenomenon"]
        if self.stochastic and not designed and not forced and not getattr(self, "closing", False) and self.rng.random() < self._p_dropout():
            # line dropout: the caller spoke but nothing reached the STT; the agent receives no input (external event)
            self.clock += NO_INPUT_MS
            self._add("no_input", duration_ms=NO_INPUT_MS, annotations={"cause": "line_dropout", "lost_event": cs_id, "source": "designed", "calibrated": False})
            self.decisions.append({"event": cs_id, "kind": "line_dropout", "p": self._p_dropout(), "source": "designed", "calibrated": False})
            return []
        from zen.simulation.channel_det import DeterministicRealiser
        det = isinstance(self.realiser, DeterministicRealiser)
        if det or isinstance(self.realiser, ModelRealiser):
            rec, why = await self.realiser.realise(utterance, self.language, context, {**self.channel, "stt_script_convention": self.stt_script}, degrade=degrade)
        else:
            rec, why = await self.realiser.realise(utterance, self.language, context, self.channel)
        # the deterministic channel knows what it changed; text comparison across scripts is only needed for a model
        changed = self.realiser.changed if det else not same_content(rec, utterance)          # script conversion / punctuation are NOT recognition errors
        if getattr(self.realiser, "rendering_only", False):     # stt-tags/1 (owner, 2026-11-27): digit rendering ("ek minute" -> "1 minute") is not a confusion
            changed = False
        if designed:
            self.decisions.append({"event": cs_id, "kind": "designed_phenomenon", "design": designed["id"],
                                   "phenomenon": designed["phenomenon"], "changed": changed, "reason": why,
                                   "source": "designed", "calibrated": False})
        # stt-numeric/2 (2026-11-23): numeric when digits OR spoken number values differ (shared parser; F18 evidence kept)
        from zen.validation.spoken_numbers import numeric_change
        num_ev = (self.realiser.numeric if det else numeric_change(utterance, rec)) if changed else None
        etype = "numeric" if num_ev else "phonetic"
        if TRANSCRIPT_FORMAT and not det:                   # production transcript convention (formatting, not errors)
            from zen.simulation.transcript_format import production_format
            rec = production_format(rec, self.language, TRANSCRIPT_FORMAT_VERSION or "1") or rec
        elif det:                                           # channel-det/1 always renders transcript-format/2
            from zen.simulation.transcript_format import production_format
            rec = production_format(rec, self.language, "2") or rec
        words = rec.split()
        parts = [rec]
        if not forced and len(words) >= 6 and self.rng.random() < self._p("premature_endpoint"):
            k = len(words) // 2
            parts = [" ".join(words[:k]), " ".join(words[k:])]
            self.decisions.append({"event": cs_id, "kind": "premature_endpoint", "split_at": k, "p": self._p("premature_endpoint"), "source": "designed", "calibrated": False})
        for i, p in enumerate(parts):
            # fault provenance (metadata v2 contracts/faults.yaml): text-level simulation, never a waveform/audio claim
            # author-mode/1: errors written by a whole-call author are labelled "authored" (default behaviour unchanged)
            prov = {"provenance": "designed_synthetic",
                    "selection": getattr(self, "selection_override", None) or ("scripted_trigger" if planted else "opportunity_design" if designed else "stochastic_channel"),
                    "simulation": "text_level", "real_audio": False}
            if prov["selection"] != "authored":              # owner decision 2026-11-24: never read as production-calibrated
                prov.update(source="designed", calibrated=False)
            errs = [{"type": etype, "description": why, "recoverability": "needs_confirmation", **prov,
                     # what actually happened; `type` keeps its old coarse vocabulary (numeric | phonetic) for discovery
                     **({"mechanism": self.realiser.mechanism} if det and self.realiser.mechanism else {}),
                     **({"numeral_evidence": num_ev} if num_ev else {})}] if changed and i == 0 else []
            if len(parts) > 1 and i == 0:
                errs = errs + [{"type": "premature_endpoint", "description": "endpoint detected mid-utterance", "recoverability": "from_context",
                                "provenance": "designed_synthetic", "selection": "stochastic_channel", "simulation": "text_level", "real_audio": False,
                                "source": "designed", "calibrated": False}]
            self._add("stt_final", source_event_id=cs_id, text=p, segment=i if len(parts) > 1 else None, stt_errors=errs)
        self.decisions.append({"event": cs_id, "kind": "recognition", "changed": changed, "reason": why,
                               **({"source": "designed", "calibrated": False} if changed and not getattr(self, "selection_override", None) else {})})
        return parts

    def end(self) -> None:
        self._add("call_ended", ["agent", "customer", "evaluator"])


def _norm(s: str) -> str:
    return re.sub(r"[\W_]+", "", (s or "").lower())
