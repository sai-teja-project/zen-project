"""Builder for hand-authored fixture calls. Emits the SAME JSON contract a generation model must emit.

Tool results are produced by executing the real sandbox, so fixtures are tool-consistent by
construction. Fixtures are engineering test data: they are NOT evidence of any model's quality.
"""
from __future__ import annotations

import json
import re
from typing import Any

from zen.generation.world import World


def inr(n: int) -> str:
    """Indian digit grouping: 1380000 -> 13,80,000."""
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


class CallBuilder:
    def __init__(self, world: World, texts: dict[str, str]):
        self.w = world
        self.texts = texts
        self.vars: dict[str, Any] = dict(world.mapping)
        self.vars["name"] = world.mapping["customer_name"].split()[0]
        self.vars["agent"] = world.mapping["agent_name"]
        self.vars["reg"] = next(iter(world.initial_state.get("vehicles", {}) or {"": 0}), "")
        m = re.match(r"^([A-Z]{2})(\d{2})([A-Z]{1,3})(\d{4})$", self.vars["reg"])
        self.vars["reg_spoken"] = " ".join(m.groups()) if m else self.vars["reg"]
        self.events: list[dict[str, Any]] = []
        self.opps: list[dict[str, Any]] = []
        self.clock = 0
        self.n = 0
        self.utt = 0
        self.tc = 0
        self.sb = world.sandbox()
        self.last_input_id: str | None = None
        self._delivered: dict[str, str] = {}

    # ------------------------------------------------------------ helpers
    def t(self, key: str) -> str:
        return self.texts[key].format_map(self.vars)

    def _e(self, type_: str, dur: int = 0, **kw: Any) -> str:
        self.n += 1
        eid = f"E{self.n}"
        ev = {"id": eid, "type": type_, "timestamp_ms": self.clock, **({"duration_ms": dur} if dur else {}), **kw}
        self.events.append(ev)
        self.clock += dur
        return eid

    @staticmethod
    def _dur(text: str) -> int:
        return 400 + 55 * len(text)

    # ------------------------------------------------------------ call
    def start(self) -> None:
        self._e("call_started")

    def end(self) -> None:
        self._e("call_ended")

    def agent(self, key: str, *, responds_to: str | None = None) -> str:
        raw = self.t(key)
        gen = self._e("agent_generated", 600, raw_text=raw, responds_to=responds_to or self.last_input_id)
        self._e("agent_playback_started", source_event_id=gen)
        self.clock += self._dur(raw)
        self._e("agent_playback_ended", source_event_id=gen, delivered_text=raw)
        return gen

    def customer(self, key: str, *, stt_key: str | None = None, errors: list[dict[str, Any]] | None = None,
                 background: str | None = None, overlaps: list[str] | None = None, barge: bool = False,
                 partial_key: str | None = None) -> str:
        ref = self.t(key)
        stt = self.t(stt_key) if stt_key else ref
        self.utt += 1
        uid = f"U{self.utt}"
        sp = self._e("customer_speech", self._dur(ref), reference_text=ref, speaker="customer", utterance_id=uid,
                     overlaps_with=overlaps or [])
        if barge:
            gen = overlaps[0]  # type: ignore[index]
            full = next(e for e in self.events if e["id"] == gen)["raw_text"]
            delivered = self._delivered[gen]
            self._e("barge_in", caused_by=[sp])
            self._e("tts_interrupted", source_event_id=gen, delivered_text=delivered, undelivered_text=full[len(delivered):])
        if background:
            self._e("customer_background_speech", self._dur(self.t(background)) // 2, reference_text=self.t(background),
                    speaker="third_party", overlaps_with=[sp])
        if partial_key:
            self._e("stt_partial", source_event_id=sp, utterance_id=uid, text=self.t(partial_key))
        self._e("vad_end", source_event_id=sp)
        fin = self._e("stt_final", 200, source_event_id=sp, utterance_id=uid, text=stt, stt_errors=errors or [])
        self.last_input_id = fin
        return fin

    def agent_interrupted(self, key: str, barge_key: str, **ckw: Any) -> str:
        full = self.t(key)
        delivered, _, rest = full.partition("||")
        raw = delivered + rest
        gen = self._e("agent_generated", 600, raw_text=raw, responds_to=self.last_input_id)
        self._e("agent_playback_started", source_event_id=gen)
        self.clock += self._dur(delivered)
        self._delivered[gen] = delivered
        return self.customer(barge_key, overlaps=[gen], barge=True, **ckw)

    def precall(self, name: str, args: dict[str, Any]) -> dict[str, Any]:
        """Backend context fetched before the call connects (must be called before start())."""
        assert not any(e["type"] == "call_started" for e in self.events), "precall must precede start()"
        self.tc += 1
        cid = f"call_{self.tc}"
        self._e("tool_call", 50, tool_name=name, arguments=args, tool_call_id=cid, phase="pre_call")
        out = self.sb.execute(name, args)
        rid = self._e("tool_result", 100, tool_call_id=cid, tool_name=name, result=out.result, phase="pre_call")
        return {"id": cid, "name": name, "outcome": out, "result_id": rid}

    def tool(self, name: str, args: dict[str, Any], *, defer: bool = False, attach: bool = True) -> dict[str, Any]:
        self.tc += 1
        cid = f"call_{self.tc}"
        self._e("tool_call", 50, tool_name=name, arguments=args, tool_call_id=cid, responds_to=self.last_input_id)
        out = self.sb.execute(name, args)
        h = {"id": cid, "name": name, "outcome": out}
        if defer:
            pid = self._e("tool_pending", out.latency_ms, tool_call_id=cid, tool_name=name)
            h["pending_id"] = pid
            self.last_input_id = pid
            return h
        self._resolve(h)
        return h

    def resolve(self, h: dict[str, Any]) -> None:
        self._resolve(h)

    def _resolve(self, h: dict[str, Any]) -> None:
        out = h["outcome"]
        if out.error is not None:
            rid = self._e("tool_error", out.latency_ms if not h.get("pending_id") else 300, tool_call_id=h["id"], tool_name=h["name"], error=out.error)
        else:
            rid = self._e("tool_result", out.latency_ms if not h.get("pending_id") else 300, tool_call_id=h["id"], tool_name=h["name"], result=out.result)
        self.last_input_id = rid
        h["result_id"] = rid

    def no_input(self, ms: int, *, background: str | None = None) -> str:
        if background:
            self._e("customer_background_speech", ms // 2, reference_text=self.t(background), speaker="third_party")
        self._e("silence", ms)
        nid = self._e("no_input", duration_ms=ms)
        self.last_input_id = nid
        return nid

    def mood(self, **ann: Any) -> None:
        self._e("customer_state_update", annotations=ann)

    def opp(self, ids: list[str], assertions: list[dict[str, Any]], *, scope: str = "single_response",
            evidence: list[str] | None = None, notes: str = "") -> None:
        self.opps.append({"id": f"OPP{len(self.opps) + 1}", "boundary_event_id": self.last_input_id,
                          "variant_ids": ids, "assertions": assertions, "execution_scope": scope,
                          "evidence_event_ids": evidence or [], "notes": notes})

    def output(self, terminal: str, unresolved: list[str] | None = None, final_changes: dict[str, Any] | None = None) -> str:
        return json.dumps({"events": self.events, "terminal_state": terminal, "unresolved_objectives": unresolved or [],
                           "proposed_final_state_changes": final_changes or {}, "opportunities": self.opps},
                          ensure_ascii=False)


def A(type_: str, variants: list[str], description: str = "", **params: Any) -> dict[str, Any]:
    return {"type": type_, "variant_ids": variants, "params": params, "description": description}
