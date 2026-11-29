"""Opportunity designs (opportunity-design/1, 2026-11-22): target sub-axis -> causally sufficient mechanism -> situation
-> runtime / customer behaviour -> realisation evidence in the trace. See registries/evaluation/opportunity_designs.yaml.

Separation of concerns (never relaxed):
  - a design is hidden author intent: it is not in the agent prompt, the candidate input or the discovery prompt;
  - `realised()` reports whether the designed observable condition occurred (deterministic evidence only);
  - coverage is credited ONLY by blind discovery + mutation qualification downstream, never from a design."""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

import yaml

VERSION = "opportunity-design/1"
VALUE = re.compile(r"\d|हज़ार|हजार|लाख|सौ|बजे|तारीख|hazaar|hazar|lakh|sau\b|baje|tarikh|[A-Z]{2,}[-\s]?\d", re.I)
RELATIVE = re.compile(r"(kam |zyada|jyada|ज़्यादा|ज्यादा|कम |aadha|आधा|baaki|बाकी|baki|bacha|बचा|half|remaining|difference|"
                      r"farak|फ़र्क|फर्क|minus|plus|upar|ऊपर|se zyada|se kam|बाद में बाकी)", re.I)


@lru_cache(maxsize=1)
def registry() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/opportunity_designs.yaml").read_text())


def feasible(sub_axis: str, sd, direction: str) -> tuple[bool, str]:
    """Is this design causally possible in this archetype's business world? (prerequisites only, no generation)."""
    reg = registry()
    if sub_axis in reg.get("excluded", {}):
        return False, f"excluded: {reg['excluded'][sub_axis]}"
    d = reg["designs"].get(sub_axis)
    if not d:
        return False, "no design"
    tools = set(sd.tools)
    if d.get("requires_any_tool") and not tools & set(d["requires_any_tool"]):
        return False, f"needs one of {d['requires_any_tool']} (archetype has {sorted(tools)})"
    if d.get("requires_tool_pairs") and not any(set(p) <= tools for p in d["requires_tool_pairs"]):
        return False, "no dependent tool pair in this archetype"
    return True, d["mechanism"]


def designs_for(sub_axes: list[str], sd, direction: str) -> tuple[list[dict], list[dict]]:
    ok, rejected = [], []
    for sa in sub_axes:
        f, why = feasible(sa, sd, direction)
        if f:
            d = registry()["designs"][sa]
            ok.append({"sub_axis": sa, "id": f"OD-{sa}", **{k: v for k, v in d.items() if k != "observable"}, "observable": d["observable"]})
        else:
            rejected.append({"sub_axis": sa, "reason": why})
    return ok, rejected


def synthesis_block(designs: list[dict]) -> str:
    """Customer-side design brief for the situation author. Intentions must be written into customer.intentions with an
    ordinary personal reason; channel/speech designs are compiled deterministically and need no text."""
    its = [d for d in designs if d.get("intention")]
    if not its:
        return ""
    lines = "\n".join(f'- id "{d["id"]}": {d["intention"]}' for d in its)
    return ("CUSTOMER INTENTIONS TO BUILD IN (each must become part of this person's own life, with an ordinary reason that "
            "fits the rest of the situation; never a test, never an instruction to the agent). Put each in "
            "customer.intentions as {\"id\": \"<id>\", \"what\": \"...\", \"why\": \"<their own reason>\", \"when\": \"<rough moment>\"}. "
            "The \"when\" must be a moment this business's workflow reaches in ANY version of the call (for example after the "
            "first figure is quoted, once the main request is understood), never one that needs a particular agent phrasing, "
            "and the intention must make sense with the records in the business system. Do not write the words the customer "
            "will use; they decide how to say it:\n"
            + lines + "\n")


def compile_designs(sit_dict: dict, designs: list[dict]) -> tuple[dict, list[str]]:
    """Deterministic: put channel/speech/recipient mechanisms into the situation; check every intention was written."""
    probs = []
    sit_dict = dict(sit_dict)
    have = {i.get("id") for i in (sit_dict.get("customer") or {}).get("intentions") or []}
    for d in designs:
        if d["mechanism"] in ("intention", "recipient") and d["id"] not in have:
            probs.append(f"design {d['id']}: intention not written into the customer")
        if d["mechanism"] == "speech":
            sit_dict["speech_profile"] = {**(sit_dict.get("speech_profile") or {}), **d["speech"]}
        if d["mechanism"] == "recipient":
            sit_dict["recipient"] = {**(sit_dict.get("recipient") or {}), **d["recipient"]}
        if d.get("emotion"):
            sit_dict.setdefault("customer", {}).setdefault("constraints", [])
    sit_dict["opportunity_designs"] = designs
    return sit_dict, probs


def channel_schedule(sit) -> list[dict]:
    return [d for d in (getattr(sit, "opportunity_designs", None) or []) if d.get("mechanism") == "channel"]


def wants_phenomenon(schedule: list[dict], fired: set[str], utterance: str, customer_turn: int) -> dict | None:
    for d in schedule:
        if d["id"] in fired or customer_turn < int(d.get("min_customer_turn", 0)):
            continue
        p = d.get("predicate", "")
        if p == "consequential_value" and VALUE.search(utterance or ""):
            return d
        if p.startswith("answer_min_words_") and len((utterance or "").split()) >= int(p.rsplit("_", 1)[1]):
            return d
    return None


def realised(trace, sit, decisions: list[dict], customer_state: list[dict] | None = None,
             requests: list[dict] | None = None) -> list[dict]:
    """Per design: did the designed observable condition occur? Deterministic evidence only."""
    from zen.evaluation.applicability import compute_triggers
    from zen.evaluation.discovery import decision_boundaries
    out = []
    ev = trace.events
    trig_at = {}
    for b in decision_boundaries(trace):
        trig_at[ev[b].id] = set(compute_triggers(trace, b))
    all_trig = set().union(*trig_at.values()) if trig_at else set()
    acted = {}
    for r in requests or []:
        if r.get("role") == "customer" and r.get("intention_acted"):
            acted.setdefault(r["intention_acted"], r.get("turn"))
    for d in getattr(sit, "opportunity_designs", None) or []:
        m, ok, why = d["mechanism"], False, ""
        if m == "channel":
            hit = [x for x in decisions if x.get("kind") == "designed_phenomenon" and x.get("design") == d["id"]]
            changed = [x for x in hit if x.get("changed")]
            ok = bool(changed); why = f"runtime applied {len(hit)}x, recognised input changed {len(changed)}x"
        elif m == "speech":
            ok = "customer_code_mixed_input" in all_trig or "customer_language_shift" in all_trig
            why = "code-mixed/romanised recognised input present" if ok else "no code-mixed recognised input"
        elif m == "ordinary":
            ok = "spoken_reply_expected" in all_trig or bool(all_trig)
            why = "ordinary condition"
        else:   # intention / recipient: the customer logged acting on it and that turn reached the agent
            t = acted.get(d["id"])
            ok = t is not None
            why = f"customer acted on the intention at turn {t}" if ok else "customer never acted on the intention"
            if ok and d["sub_axis"] == "A07.S05":
                ok = any(e.type == "stt_final" and RELATIVE.search(e.text or "") for e in ev)
                why += "; relative quantity in recognised input" if ok else "; no relative quantity reached the agent"
            if ok and d["sub_axis"] == "A07.S06":
                ok = "multiple_entities_in_context" in all_trig
                why += "; several candidate referents in context" if ok else "; only one candidate referent in context"
        out.append({"design": d["id"], "sub_axis": d["sub_axis"], "mechanism": m, "realised": ok, "evidence": why,
                    **({"error_source": "designed", "calibrated": False} if m == "channel" else {})})
    return out


def _anchor_fix() -> bool:
    """ZEN_ANCHOR_FIX=1 (2026-11-24): the single-call customer records stage customer_single, which the ledger never read, so designed
    opportunities of C+ calls were never anchored for assessment. Default keeps the stored behaviour."""
    import os
    return os.environ.get("ZEN_ANCHOR_FIX", "0") == "1"


def intention_ledger(rec: dict, sit, downstream: dict | None = None) -> list[dict]:
    """intention -> customer action -> what reached the agent -> next decision point -> discovery stage -> qualified.
    Every stage records its failure. Exact speech link when the record stores the spoken utterance (engine 2026-11-22+);
    otherwise the n-th customer turn decision is mapped to the n-th non-overlapping customer speech (approximate)."""
    from zen.evaluation.turn_annotation import annotate
    from zen.schemas.trace import Trace
    t = Trace.model_validate(rec["trace"]); ev = t.events
    designs = {d["id"]: d for d in getattr(sit, "opportunity_designs", None) or [] if d.get("mechanism") in ("intention", "recipient")}
    turns = [q for q in rec.get("requests") or [] if q.get("role") == "customer" and (q.get("stage") == "customer_turn" or (q.get("stage") == "customer_single" and _anchor_fix()))]
    speech = [e for e in ev if e.type == "customer_speech" and not e.overlaps_with]
    ann = annotate(t, downstream) if downstream is not None else {}
    exported = {(c.get("boundary"), c.get("sub_axis_id")) for c in (downstream or {}).get("checkpoints") or []}
    out = []
    for i in sit.customer.intentions:
        d = designs.get(i.get("id")); sa = d["sub_axis"] if d else None
        row = {"intention": i.get("id"), "sub_axis": sa, "what": i.get("what"), "when": i.get("when"),
               "acted": False, "acted_turn": None, "speech_event": None, "link": None, "reached_agent": False,
               "decision_point": None, "discovery_stage": None, "qualified": False, "failed_at": None}
        k = next((n for n, q in enumerate(turns) if q.get("intention_acted") == i.get("id")), None)
        if k is None:
            row["failed_at"] = "customer never acted on it"; out.append(row); continue
        row["acted"], row["acted_turn"] = True, turns[k].get("turn")
        spoken = ((turns[k].get("realization") or {}).get("spoken") or turns[k].get("spoken") or "").strip()
        cs = next((e for e in speech if spoken and (e.reference_text or "").strip() == spoken), None) if spoken else None
        row["link"] = "exact" if cs else "approximate"
        if turns[k].get("stage") == "customer_single":      # silent and cut-in turns have no ordinary speech event: count only the others
            j = None if turns[k].get("cut_in") else sum(1 for q in turns[:k] if q.get("chosen_act") != "silent" and not q.get("cut_in"))
            cs = cs or (speech[j] if j is not None and j < len(speech) else None)
        elif cs is None and k < len(speech):
            cs = speech[k]
        if cs is None:
            row["failed_at"] = "no customer speech found for the acting turn"; out.append(row); continue
        row["speech_event"] = cs.id
        stt = next((e for e in ev if e.type == "stt_final" and e.source_event_id == cs.id), None)
        if stt is None:
            row["failed_at"] = "speech never reached the agent (lost on the line or the call ended)"; out.append(row); continue
        row["reached_agent"], row["decision_point"] = True, stt.id
        if not any(e.type in ("agent_generated", "tool_call") for e in ev[ev.index(stt) + 1:]):
            row["failed_at"] = "no agent response follows this turn (the call ended): no checkpoint possible"
            out.append(row); continue
        later = [e.id for e in ev if e.seq >= stt.seq]
        stages = [x for b in later for x in ann.get(b, []) if x["sub_axis"] == sa]
        rank = {"structural": 0, "shortlisted": 1, "assessed": 2, "proposed": 3, "rejected": 4, "qualified": 5}
        best = max(stages, key=lambda x: rank[x["level"]], default=None)
        row["discovery_stage"] = best["level"] if best else ("not run" if downstream is None else "never a candidate")
        row["qualified"] = any((b, sa) in exported for b in later)
        # 2026-11-23: what the realised decision point WAS qualified as (another sub-axis may be the correct attribution)
        row["qualified_at_decision_point_as"] = sorted({s for (b, s) in exported if b == stt.id})
        if not row["qualified"]:
            row["failed_at"] = ("qualification not run" if downstream is None else
                                f"discovery stage reached: {row['discovery_stage']}" + (f" ({best['detail'][:160]})" if best and best.get("detail") else ""))
        out.append(row)
    return out


def realised_anchors(rec: dict, sit) -> dict[str, list[str]]:
    """{sub_axis: [decision point ids]} where the trace proves a designed opportunity reached the agent: an acted-on
    intention whose recognised turn was delivered, or a designed channel phenomenon that changed the recognised input.
    Used only to make sure discovery ASSESSES that boundary (never to credit it)."""
    out: dict[str, list[str]] = {}
    for row in intention_ledger(rec, sit):
        if row.get("reached_agent") and row.get("sub_axis") and row.get("decision_point"):
            for sa in (registry()["designs"].get(row["sub_axis"]) or {}).get("assess_as") or [row["sub_axis"]]:     # PX.* designs are not sub-axes
                out.setdefault(sa, []).append(row["decision_point"])
    ev = (rec.get("trace") or {}).get("events") or []
    designs = {d["id"]: d for d in getattr(sit, "opportunity_designs", None) or []}
    for x in rec.get("runtime_decisions") or []:
        if x.get("kind") == "designed_phenomenon" and x.get("changed") and x.get("design") in designs:
            stt = next((e["id"] for e in ev if e["type"] == "stt_final" and e.get("source_event_id") == x.get("event")), None)
            if stt:
                out.setdefault(designs[x["design"]]["sub_axis"], []).append(stt)
    from zen.simulation.triggers import anchors as _ta
    for sa, bs in _ta(rec).items():
        out[sa] = list(dict.fromkeys(out.get(sa, []) + bs))
    return out


def designed_points(rec: dict, sit) -> dict[str, list[str]]:
    """designed-applicability/1 (owner decision 2026-11-24): {sub_axis: [decision points]} where a moment designed FOR that sub-axis fired and reached
    the agent. Narrower than realised_anchors: PX.* designs count only for `decides` (a second need is not off-topic), and only an exact caller link."""
    from zen.simulation.triggers import anchors as _ta
    out: dict[str, list[str]] = {k: list(v) for k, v in _ta(rec).items()}
    for row in intention_ledger(rec, sit):
        if not (row.get("reached_agent") and row.get("sub_axis") and row.get("decision_point")):
            continue
        d = registry()["designs"].get(row["sub_axis"]) or {}
        for sa in (d.get("decides") or []) if row["sub_axis"].startswith("PX.") else [row["sub_axis"]]:
            out.setdefault(sa, []).append(row["decision_point"])
    ev = (rec.get("trace") or {}).get("events") or []; designs = {d["id"]: d for d in getattr(sit, "opportunity_designs", None) or []}
    for x in rec.get("runtime_decisions") or []:
        if x.get("kind") == "designed_phenomenon" and x.get("changed") and x.get("design") in designs:
            stt = next((e["id"] for e in ev if e["type"] == "stt_final" and e.get("source_event_id") == x.get("event")), None)
            if stt: out.setdefault(designs[x["design"]]["sub_axis"], []).append(stt)
    return {k: list(dict.fromkeys(v)) for k, v in out.items()}
