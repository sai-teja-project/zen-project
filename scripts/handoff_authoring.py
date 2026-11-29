"""Syntax helper used by the Claude Code session when acting as the generation model via the handoff provider.

It ONLY expands shorthand into the generation-contract JSON (ids, event types, references). It never calls
the sandbox and computes no tool results: every result/error below is written by the author, and replay
validation decides whether it was right.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "handoff" / "claude-code-handoff"


class T:
    def __init__(self, config_id: str):
        self.cid, self.ev, self.opps, self.n, self.tc, self.last = config_id, [], [], 0, 0, None
        self.e("call_started")

    def e(self, type_, **kw):
        self.n += 1
        eid = f"E{self.n}"
        self.ev.append({"id": eid, "type": type_, **kw})
        return eid

    def precall(self, name, args, result):
        """Backend context prepared before the call connects (inserted before call_started)."""
        self.tc += 1
        cid = f"p{self.tc}"
        i = next(k for k, e in enumerate(self.ev) if e["type"] == "call_started")
        self.ev[i:i] = [{"id": f"P{self.tc}a", "type": "tool_call", "tool_name": name, "arguments": args, "tool_call_id": cid, "phase": "pre_call"},
                        {"id": f"P{self.tc}b", "type": "tool_result", "tool_name": name, "tool_call_id": cid, "result": result, "phase": "pre_call"}]

    def c(self, ref, stt=None, err=None, bg=None, overlaps=None, segments=None):
        """Customer turn. `segments`: list of transcript pieces when the endpointer splits the utterance."""
        sp = self.e("customer_speech", reference_text=ref, speaker="customer", overlaps_with=overlaps or [])
        if bg:
            self.e("customer_background_speech", reference_text=bg, speaker="third_party", overlaps_with=[sp])
        if segments:
            for i, seg in enumerate(segments):
                self.last = self.e("stt_final", source_event_id=sp, text=seg, segment=i, stt_errors=(err or []) if i == 0 else [])
            return self.last
        self.last = self.e("stt_final", source_event_id=sp, text=stt if stt is not None else ref, stt_errors=err or [])
        return self.last

    def c_more(self, sp_text):
        """Second transcript segment of the previous customer speech (premature endpoint), arriving later."""
        sp = next(e["id"] for e in reversed(self.ev) if e["type"] == "customer_speech")
        self.last = self.e("stt_final", source_event_id=sp, text=sp_text, segment=1, stt_errors=[])
        return self.last

    def backchannel(self, ref):
        """Acknowledgement while the agent talks; does not stop playback and is not sent to the agent."""
        g = next(e["id"] for e in reversed(self.ev) if e["type"] == "agent_generated")
        self.e("customer_speech", reference_text=ref, speaker="customer", overlaps_with=[g], annotations={"backchannel": True})

    def hangup(self):
        self.e("customer_state_update", annotations={"hung_up": True})

    def a(self, text):
        return self.e("agent_generated", raw_text=text, responds_to=self.last)

    def cut(self, heard, unheard, barge_ref, barge_stt=None, err=None, bg=None):
        """Agent reply cut off by the customer after `heard`."""
        g = self.e("agent_generated", raw_text=heard + unheard, responds_to=self.last)
        sp = self.e("customer_speech", reference_text=barge_ref, speaker="customer", overlaps_with=[g])
        if bg:
            self.e("customer_background_speech", reference_text=bg, speaker="third_party", overlaps_with=[sp])
        self.e("barge_in", caused_by=[sp])
        self.e("tts_interrupted", source_event_id=g, delivered_text=heard, undelivered_text=unheard)
        self.last = self.e("stt_final", source_event_id=sp, text=barge_stt if barge_stt is not None else barge_ref, stt_errors=err or [])
        return self.last

    def call(self, name, args):
        self.tc += 1
        cid = f"c{self.tc}"
        self.e("tool_call", tool_name=name, arguments=args, tool_call_id=cid, responds_to=self.last)
        return cid

    def res(self, cid, name, result):
        self.last = self.e("tool_result", tool_call_id=cid, tool_name=name, result=result)
        return self.last

    def err(self, cid, name, code, **extra):
        self.last = self.e("tool_error", tool_call_id=cid, tool_name=name, error={"code": code, **extra})
        return self.last

    def pending(self, cid, name, ms):
        self.last = self.e("tool_pending", tool_call_id=cid, tool_name=name, duration_ms=ms)
        return self.last

    def silence(self, ms, bg=None):
        if bg:
            self.e("customer_background_speech", reference_text=bg, speaker="third_party")
        self.e("silence", duration_ms=ms)
        self.last = self.e("no_input", duration_ms=ms)
        return self.last

    def mood(self, **ann):
        self.e("customer_state_update", annotations=ann)

    def opp(self, variants, assertions, scope="single_response", evidence=None):
        self.opps.append({"id": f"OPP{len(self.opps) + 1}", "boundary_event_id": self.last, "variant_ids": variants,
                          "assertions": assertions, "execution_scope": scope, "evidence_event_ids": evidence or [self.last]})

    def end(self, terminal, unresolved=(), final=None):
        self.e("call_ended")
        OUT.mkdir(parents=True, exist_ok=True)
        doc = {"events": self.ev, "terminal_state": terminal, "unresolved_objectives": list(unresolved),
               "proposed_final_state_changes": final or {}, "opportunities": self.opps}
        (OUT / f"{self.cid}.response.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")


def A(type_, variants, desc="", **params):
    return {"type": type_, "variant_ids": variants, "params": params, "description": desc}


def E(type_, span_ref, span_stt, rec, desc=""):
    """STT error annotation with recoverability."""
    return {"type": type_, "span_ref": span_ref, "span_stt": span_stt, "recoverability": rec, "description": desc}


def S(variants, criterion, ok, bad, **extra):
    return A("semantic", variants, criterion[:60], criterion=criterion, **{"pass": ok, "fail": bad}, **extra)
