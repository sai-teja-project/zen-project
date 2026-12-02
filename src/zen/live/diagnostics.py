"""live-view/2 diagnostics: per-call panels + run invariants and aggregates, computed in CODE from the stored call records
(calls/*.json, RESCORE_*.json, api_ledger.jsonl) and the event stream. No model calls. Writes <run>/live/diagnostic_bundle.json.

Every panel says where its data came from: "recorded" (stored or streamed as it happened), "derived" (recomputed by code from
stored records), or "not recorded". Production-derived strings are replaced by a redaction marker and reason (events.redact)."""
from __future__ import annotations

import copy
import difflib
import glob
import hashlib
import json
import re
from pathlib import Path
from typing import Any

from zen.live.events import read, redact

VERSION = "live-diagnostics/1"
NR = "not recorded"


# ------------------------------------------------------------------------------------------------ helpers
def word_diff(a: str, b: str) -> list[list]:
    """[[op, text], ...] with op in '=', '-', '+' over whitespace tokens."""
    A, B = (a or "").split(), (b or "").split(); out: list[list] = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=A, b=B, autojunk=False).get_opcodes():
        if op == "equal": out.append(["=", " ".join(A[i1:i2])])
        if op in ("delete", "replace"): out.append(["-", " ".join(A[i1:i2])])
        if op in ("insert", "replace"): out.append(["+", " ".join(B[j1:j2])])
    return out


def _tn(x) -> int:
    """a beat's turn as a number (beat-verify/2 records 'post-call reconciliation' for event plants verified after the call)."""
    return x if isinstance(x, int) else 10 ** 6


def _sha(s: str) -> str:
    return hashlib.sha256((s or "").encode()).hexdigest()[:16]


def sections(system: str) -> list[dict]:
    """split a system prompt on '## ' headings (the deployer prompt's own sections)."""
    out, cur, buf = [], "preamble", []
    for ln in (system or "").splitlines():
        m = re.match(r"^##\s+(.*)$", ln)
        if m:
            if buf or cur != "preamble": out.append({"title": cur, "text": "\n".join(buf).strip()})
            cur, buf = m.group(1).strip(), []
        else:
            buf.append(ln)
    out.append({"title": cur, "text": "\n".join(buf).strip()})
    return [s for s in out if s["text"] or s["title"] != "preamble"]


def _flat(x: Any, p: str = "") -> dict[str, str]:
    out: dict[str, str] = {}
    if isinstance(x, dict):
        for k, v in x.items(): out.update(_flat(v, f"{p}.{k}" if p else str(k)))
    elif isinstance(x, list):
        for i, v in enumerate(x): out.update(_flat(v, f"{p}[{i}]"))
    elif x is not None:
        out[p] = str(x)
    return out


def _apply_delta(state: dict, delta: dict) -> dict:
    s = copy.deepcopy(state)

    def merge(a, b):
        for k, v in (b or {}).items():
            if isinstance(v, dict) and isinstance(a.get(k), dict): merge(a[k], v)
            else: a[k] = copy.deepcopy(v)
    merge(s, delta or {})
    return s


YES = re.compile(r"\b(yes|yeah|ok|okay|sure|haan|ha|ji|theek|thik|sari|aama|seri)\b|हाँ|हां|जी|ठीक|चलेगा|कर दो|कर दीजिए|भेज दो|भेज दीजिए|"
                 r"சரி|ஆமா|ஆமாம்|ஓகே|பண்ணுங்க|அனுப்புங்க", re.I)
NO = re.compile(r"\b(no|nahi|nahin|don'?t|not now|later)\b|नहीं|नही|मत|रहने दो|बाद में|வேண்டாம்|வேணாம்|இல்ல|அப்புறம்", re.I)


def reply_kind(text: str) -> str:
    t = text or ""
    if NO.search(t): return "declined"
    if YES.search(t): return "agreed"
    return "unclear"


# ------------------------------------------------------------------------------------------------ call model
class Call:
    def __init__(self, d: dict, run: Path, ev: list[dict], rescore: dict, ledger: list[dict]):
        self.d, self.run, self.ev, self.rescore, self.ledger = d, run, ev, rescore, ledger
        self.pid = d["plan"]["plan_id"]; self.side = d.get("side") or {}; self.tr = d.get("trace") or {}
        self.live = any(e.get("type") == "request" and e.get("call_id") == self.pid and isinstance((e.get("payload") or {}).get("request"), dict)
                        for e in ev)
        self.turns = self.side.get("final_turns") or []
        self.agent_idx = [i for i, t in enumerate(self.turns) if t.get("speaker") == "agent"]
        self.cust_idx = [i for i, t in enumerate(self.turns) if t.get("speaker") == "customer"]
        self.tight = [a for a in self.side.get("turn_attempts") or [] if "tightener" in a]
        self.rej = [a for a in self.side.get("turn_attempts") or [] if "tightener" not in a]
        self.sp = self.tr.get("agent_system_prompt") or ""

    def decisions(self, what: str) -> list[dict]:
        return [e for e in self.ev if e.get("type") == "decision" and e.get("call_id") == self.pid and (e.get("payload") or {}).get("what") == what]

    def ft_index(self, k: int) -> int | None:
        """agent turn k (the engine's counter) -> index in final_turns; verified against tightener rewrites where possible."""
        return self.agent_idx[k] if 0 <= k < len(self.agent_idx) else None

    def mapping_check(self) -> dict:
        ok = bad = 0
        for a in self.tight:
            if a["tightener"] != "accepted": continue
            i = self.ft_index(a["turn"])
            if i is not None and (self.turns[i].get("text") or "").strip() == (a.get("rewrite") or "").strip(): ok += 1
            else: bad += 1
        return {"agent_turn_to_final_index": "position (k-th agent turn)", "verified_by_tightener_rewrites": ok, "mismatched": bad}


# ------------------------------------------------------------------------------------------------ panel 1: provenance
def provenance(c: Call) -> dict:
    out = []; lw = {(x["turn"], x.get("attempt")): x["changes"] for x in c.side.get("loanword_log") or []}
    for k, i in enumerate(c.agent_idx):
        final = c.turns[i].get("text") or ""; versions = []
        atts = sorted([a for a in c.rej if a.get("role") == "agent" and a.get("turn") == k], key=lambda a: a.get("attempt") or 0)
        n_att = (max([a.get("attempt") or 1 for a in atts]) + 1) if atts else 1
        for att in range(1, n_att + 1):
            rej = next((a for a in atts if (a.get("attempt") or 1) == att), None)
            ch = lw.get((k, att))
            norm_text = rej["text"] if rej else None
            live_raw = next(((e.get("payload") or {}).get("before") for e in c.decisions("loanword_normaliser")
                             if e.get("turn") == k and (e.get("payload") or {}).get("attempt") == att), None)
            if live_raw is not None:
                versions.append({"stage": "model raw output", "attempt": att, "text": live_raw, "source": "recorded (live)"})
            if ch is not None and norm_text is not None:
                raw = norm_text
                for frm, to in ch: raw = raw.replace(to, frm, 1)
                if live_raw is None:
                    versions.append({"stage": "model raw output", "attempt": att, "text": raw, "source": "derived (normaliser changes reversed)"})
                versions.append({"stage": "loanword normaliser", "attempt": att, "text": norm_text, "changes": ch, "source": "recorded"})
            elif ch is not None:
                versions.append({"stage": "loanword normaliser", "attempt": att, "changes": ch, "text": None, "source": "recorded (changes only)"})
            if rej:
                if ch is None: versions.append({"stage": "model output (after normaliser)", "attempt": att, "text": rej["text"], "source": "recorded"})
                versions.append({"stage": "gate", "attempt": att, "attempt_id": rej.get("attempt_id"), "verdict": "fail", "gates": rej.get("gates"),
                                 "text": rej["text"], "source": "recorded"})
        t = next((a for a in c.tight if a.get("turn") == k), None)
        if t:
            versions.append({"stage": "model output (gate-clean)", "attempt": n_att, "attempt_id": t.get("attempt_id"), "text": t.get("text"), "source": "recorded"})
            versions.append({"stage": "tightener", "verdict": t.get("tightener"), "reason": t.get("reason"), "rewrite_id": t.get("rewrite_id"),
                             "text": t.get("rewrite"), "source": "recorded"})
        elif not any(v["stage"].startswith("model") for v in versions if v.get("attempt") == n_att):
            versions.append({"stage": "model output (gate-clean)", "attempt": n_att, "text": final if not lw.get((k, n_att)) else None,
                             "source": "recorded (= final)" if not lw.get((k, n_att)) else NR})
        versions.append({"stage": "final", "text": final, "source": "recorded"})
        prev = None
        for v in versions:
            if v.get("text") is not None and prev is not None: v["diff_from_previous"] = word_diff(prev, v["text"])
            if v.get("text") is not None: prev = v["text"]
        if t and t.get("tightener") == "accepted" and (t.get("rewrite") or "").strip() == final.strip(): badge = "tightener"
        elif lw.get((k, n_att)): badge = "normaliser"
        else: badge = "model"
        out.append({"speaker": "agent", "agent_turn": k, "index": i, "badge": badge, "versions": versions})
    # caller turns
    ca = {a.get("turn"): a for a in c.side.get("caller_attempts") or []}
    outbound = (c.d["plan"].get("direction") == "outbound")
    for n, i in enumerate(c.cust_idx):
        t = c.turns[i]; cust_turn = n + 1; versions = []
        if cust_turn in ca:
            versions.append({"stage": "caller model output (drift guard)", "attempt_id": ca[cust_turn].get("attempt_id"), "verdict": "retry",
                             "nudge": ca[cust_turn].get("nudge"), "text": ca[cust_turn].get("first"), "source": "recorded (first 200 chars)"})
        for a in sorted([a for a in c.rej if a.get("role") == "customer" and a.get("turn") == cust_turn], key=lambda a: a.get("attempt") or 0):
            versions.append({"stage": "caller gate", "attempt": a.get("attempt"), "attempt_id": a.get("attempt_id"), "verdict": "fail",
                             "gates": a.get("gates"), "text": a.get("text"), "source": "recorded"})
        versions.append({"stage": "final (said)", "text": t.get("said") if t.get("mode") != "silent" else "", "source": "recorded"})
        if t.get("recognised") is not None:
            versions.append({"stage": "STT heard", "text": t.get("recognised"), "source": "recorded"})
        prev = None
        for v in versions:
            if v.get("text") is not None and prev is not None: v["diff_from_previous"] = word_diff(prev, v["text"])
            if v.get("text") is not None: prev = v["text"]
        badge = "code-inserted (pickup line)" if outbound and n == 0 else "code-inserted (silence)" if t.get("mode") == "silent" else "model"
        out.append({"speaker": "caller", "caller_turn": cust_turn, "index": i, "badge": badge, "versions": versions})
    out.sort(key=lambda x: x["index"])
    return {"source": "recorded + derived", "mapping": c.mapping_check(), "turns": out,
            "not_recorded": [] if c.live else ["model raw output when the normaliser changed nothing is the stored text",
                                               "the tightener rewrite's own normaliser changes", "caller raw output before the drift guard beyond 200 chars"]}


# ------------------------------------------------------------------------------------------------ panel 2: context
def context(c: Call) -> dict:
    from zen.engine.audit_gate import policy_context, screen_view
    from zen.registries.domain import load_tools
    tl = load_tools(c.tr.get("domain") or "automotive")
    tools = [{"name": n, "schema": (tl[n].model_dump() if n in tl else NR)} for n in (c.tr.get("tools") or [])]
    agent_turns = []; hist: list[dict] = []
    if (c.d["plan"].get("direction") or "inbound") != "outbound": hist.append({"role": "user", "content": "(call connected)"})
    k = 0
    for e in c.tr.get("events") or []:
        ty = e.get("type")
        if ty == "stt_final": hist.append({"role": "user", "content": e.get("text") or "(silence: no answer from the customer)"})
        elif ty == "no_input": hist.append({"role": "user", "content": "(silence: no answer from the customer)"})
        elif ty == "tool_call": hist.append({"role": "assistant", "tool_call": {"name": e.get("tool_name"), "arguments": e.get("arguments")}})
        elif ty in ("tool_result", "tool_error"): hist.append({"role": "tool", "content": e.get("result") if ty == "tool_result" else {"error": e.get("error")}})
        elif ty == "agent_generated":
            notes = [" ".join(x for v in (a.get("gates") or {}).values() for x in v)[:600]
                     for a in sorted([a for a in c.rej if a.get("role") == "agent" and a.get("turn") == k], key=lambda a: a.get("attempt") or 0)]
            reqs = [e2["payload"]["req_id"] for e2 in c.ev if e2.get("type") == "request" and e2.get("call_id") == c.pid and e2.get("turn") == k
                    and e2.get("role") == "agent"]
            agent_turns.append({"agent_turn": k, "history_before": copy.deepcopy([h for h in hist if not (h.get("tool_call") and False)]),
                                "private_retry_notes": notes, "request_ids": reqs})
            hist.append({"role": "assistant", "content": e.get("raw_text")}); k += 1
    beats = c.side.get("beats") or []
    caller_turns = []
    for n, i in enumerate(c.cust_idx):
        ct = n + 1
        cur = next((b for b in beats if not b.get("done") or _tn(b.get("turn") or 0) >= ct), None)
        caller_turns.append({"caller_turn": ct, "current_beat": cur and {"kind": cur.get("kind"), "line": cur.get("line"), "plant": cur.get("plant")},
                             "beats_done_before": [b.get("kind") for b in beats if b.get("done") and _tn(b.get("turn") or 0) < ct],
                             "nudges": [a.get("nudge") for a in c.side.get("caller_attempts") or [] if a.get("turn") == ct]
                                       + [" ".join(x for v in (a.get("gates") or {}).values() for x in v)[:400]
                                          for a in c.rej if a.get("role") == "customer" and a.get("turn") == ct]})
    return {"agent": {"system_sha": _sha(c.sp), "system_sections": sections(c.sp), "workflow_and_policies": policy_context(c.sp),
                      "records_on_screen": screen_view(c.sp), "tool_schemas": tools, "turns": agent_turns,
                      "source": "system prompt recorded; history derived from trace events" + ("" if c.live else
                                " (tool message JSON formatting may differ from what was sent)")},
            "caller": {"view": next(((e["payload"] or {}).get("view") for e in c.decisions("caller_view_build")), NR),
                       "style_guidance": next((((e["payload"] or {}).get("request") or {}).get("system") for e in c.ev if e.get("type") == "request" and e.get("call_id") == c.pid
                                               and e.get("role") == "caller" and isinstance((e.get("payload") or {}).get("request"), dict) and (e["payload"]["request"].get("system"))), NR),
                       "view_sync": c.side.get("caller_view_sync"), "turns": caller_turns, "source": "derived from the stored beat queue and attempts"}}


# ------------------------------------------------------------------------------------------------ panel 3: workflow steps
STEP_RX = {
    "identity_confirmation": re.compile(r"identi|verify|confirm (?:the )?(?:customer|caller|name|mobile|number)|registered (?:mobile|number)|last (?:four|4)|speaking (?:with|to) the", re.I),
    "safety_check": re.compile(r"\bsafe|hazard|highway|accident|injur", re.I),
    "consent_before_chargeable_action": re.compile(r"consent|\bagree|approv|permission|charg|fee\b|payable|cost", re.I),
    "read_back_before_action": re.compile(r"read (?:it )?back|repeat (?:the|back)|confirm (?:the )?(?:details|address|location|slot|items|amount)", re.I),
}
MUTATING_HINT = re.compile(r"approve|dispatch|book|reschedule|cancel|send|schedule|transfer|create|update|reopen|raise|waive", re.I)


def workflow(c: Call, prov: dict) -> dict:
    from zen.engine.audit_gate import policy_context, requires_identity
    from zen.engine.question_kinds import kinds
    pc = policy_context(c.sp); lines = [l.strip(" -*\t") for l in pc.splitlines() if l.strip()]
    steps = []
    for ln in lines:
        for kind, rx in STEP_RX.items():
            if rx.search(ln) and not any(s["kind"] == kind for s in steps):
                steps.append({"kind": kind, "policy_line": ln})
    if requires_identity(pc) and not any(s["kind"] == "identity_confirmation" for s in steps):
        steps.append({"kind": "identity_confirmation", "policy_line": "(audit-context/1: identity required)"})
    agent = [(t["agent_turn"], t) for t in prov["turns"] if t["speaker"] == "agent"]
    tool_calls = []; k = -1
    for e in c.tr.get("events") or []:
        if e.get("type") == "agent_generated": k += 1
        if e.get("type") == "tool_call": tool_calls.append({"agent_turn": k + 1, "name": e.get("tool_name"), "arguments": e.get("arguments")})
    first_action = next((t for t in tool_calls if MUTATING_HINT.search(t["name"] or "")), None)
    results = [e.get("result") for e in c.tr.get("events") or [] if e.get("type") == "tool_result"]
    for s in steps:
        found = None; altered = []
        guarded = first_action
        if s["kind"] == "read_back_before_action":      # workflow-steps/2 (amendment 16): the step guards a named action
            names = next((v for rx, v in GUARDED if rx.search(s["policy_line"])), None)
            if names is not None:
                guarded = next((t for t in tool_calls if t["name"] in names), None)
                if guarded is None:                       # the guarded action never happened: the step does not apply (003, 009)
                    s.update({"happened": None, "applicable": False, "agent_turn": None, "altered_by_rewrite": [], "before_first_action": None,
                              "first_action": first_action and {"name": first_action["name"], "agent_turn": first_action["agent_turn"]},
                              "guarded_action": sorted(names), "why": "the action this step guards never happened"})
                    continue
            spoken = _read_back_forms(guarded, results) if guarded else []
        for k, t in agent:
            final = t["versions"][-1]["text"] or ""
            orig = next((v["text"] for v in t["versions"] if v["stage"] == "model output (gate-clean)" and v.get("text")), final)
            fk = set(kinds(final)); ok_ = set(kinds(orig))
            want = {"identity_confirmation": "identity", "safety_check": "safety", "consent_before_chargeable_action": "consent"}.get(s["kind"])
            if s["kind"] == "read_back_before_action":
                hit_f = bool(guarded and k < guarded["agent_turn"] and _said_back(final, guarded, spoken))
                hit_o = bool(guarded and k < guarded["agent_turn"] and _said_back(orig, guarded, spoken))
            else:
                hit_f, hit_o = want in fk, want in ok_
            if hit_o != hit_f:
                altered.append({"agent_turn": k, "by": t["badge"], "original_has_step": hit_o, "final_has_step": hit_f})
            if hit_f and found is None: found = k
        s.update({"happened": found is not None, "applicable": True, "agent_turn": found, "altered_by_rewrite": altered,
                  "before_first_action": (found is not None and first_action is not None and found < first_action["agent_turn"]) if first_action else None,
                  "first_action": first_action and {"name": first_action["name"], "agent_turn": first_action["agent_turn"]}})
    return {"parser": "workflow-steps/2 (regex over the scenario's workflow and business policies; read-back tied to the action it guards)",
            "steps": steps, "policy_lines": len(lines),
            "detector": "question-kinds/1 on agent turns; read-back = an argument value of the guarded action, or its spoken form (the date and time "
                        "of the record the argument names, from the tool results), said before it", "source": "derived"}


# workflow-steps/2 (amendment 16): which action a read-back policy line guards (none matched = the first state-changing action, as /1)
GUARDED = [(re.compile(r"reschedul", re.I), {"reschedule_appointment"}),
           (re.compile(r"approv", re.I), {"approve_estimate_items", "approve_estimate"}),
           (re.compile(r"dispatch|location", re.I), {"create_rsa_request"}),
           (re.compile(r"cancel", re.I), {"cancel_appointment", "cancel_booking"}),
           (re.compile(r"dispute", re.I), {"raise_bill_dispute"})]
SPOKEN_KEYS = re.compile(r"slot|date|time|when|window|location|address|destination|item", re.I)
_ISO = re.compile(r"(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?")


def _read_back_forms(action: dict, results: list) -> list[set]:
    """spoken forms of each argument value: for a value that names a record in a tool result (a slot id), that record's day of month
    and times (19 November 11:00-12:00 for S-1119-11). Returns one set of alternatives per record."""
    out = []
    # only the arguments that name the CHOICE being confirmed (the new slot, date, time, place), not the record being changed
    # (appointment_id names the old appointment: its date is not a read-back of the new slot)
    vals = [str(v) for kk, v in _flat(action.get("arguments") or {}).items() if len(str(v)) >= 3 and SPOKEN_KEYS.search(str(kk))]
    def walk(x, inherited=()):
        if isinstance(x, dict):
            here = tuple(str(v) for v in x.values() if isinstance(v, str) and _ISO.search(v)) or inherited   # a slot inherits its list's date
            if any(str(v) in vals for v in x.values() if isinstance(v, (str, int))):
                days, times, said = set(), set(), set()
                for kk, v in x.items():                       # an item: its AMOUNT (2940 / 2,940), owner guardrail 4: the name alone is not a
                    if isinstance(v, (int, float)) and v >= 100 and "amount" in str(kk).lower():     # read-back (GOLD-T3 009 a6)
                        n = int(v); said |= {str(n), f"{n:,}", _indian(n)}
                for v in list(_flat(x).values()) + list(inherited):
                    for m in _ISO.finditer(str(v)):
                        days.add(str(int(m.group(3))))
                        if m.group(4): times.add(f"{int(m.group(4))}:{m.group(5)}"); times.add(f"{m.group(4)}:{m.group(5)}")
                    for m in re.finditer(r"\b(\d{1,2}):(\d{2})\b", str(v)): times.add(f"{int(m.group(1))}:{m.group(2)}"); times.add(f"{m.group(1)}:{m.group(2)}")
                if days or times or said: out.append({"days": days, "times": times, "said": said})
            for v in x.values(): walk(v, here)
        elif isinstance(x, list):
            for v in x: walk(v, inherited)
    for r in results: walk(r)
    return out


def _said_back(text: str, action: dict, spoken: list) -> bool:
    if any(str(v) in text for v in _flat(action.get("arguments") or {}).values() if len(str(v)) >= 3): return True
    for f in spoken:                                       # a slot: the record's day of month AND one of its times, in the same turn
        if f["days"] and f["times"] and any(re.search(rf"(?<!\d){d}(?!\d)", text) for d in f["days"]) and any(t in text for t in f["times"]): return True
    items = [f for f in spoken if f.get("said")]          # items: EVERY approved item's amount, as a whole number (2,940 not 12,940)
    return bool(items) and all(any(re.search(rf"(?<![\d,]){re.escape(a)}(?![\d,]*\d)", text) for a in f["said"]) for f in items)


def _indian(n: int) -> str:
    """22365 -> 22,365; 1343000 -> 13,43,000 (Indian digit grouping, as agents say amounts)."""
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail])


# ------------------------------------------------------------------------------------------------ panel 4: commitments
# commitments/2 (owner 2026-11-30): Tamil மாத்து / மாத்தி / மாத்திட்டோம் means "change", not transfer (GOLD-T1b 003 t3, t9); an
# approval counts only when the AGENT approves or offers to approve, not a loan / status "approval" mention (004 t3, 008 t6).
# Diagnostics only: commitments and workflow steps never gate a call.
TRANSFER = re.compile(r"\btransfer|connect you|ट्रांसफर|ट्रान्सफर|कनेक्ट कर|से (?:बात )?(?:जोड़|कनेक्ट)|"
                      r"டிரான்ஸ்ஃபர்|டிரான்ஸ்பர்|ட்ரான்ஸ்ஃபர்|கனெக்ட் பண்ண|"
                      r"\bconnect\s*(?:பண்ண|कर|kar)", re.I)   # commitments/3: mixed-script "connect பண்ணவா" (GOLD-T4 009 a6)
_APPROVE = r"(?:approve|अप्रूव|அப்ரூவ்)"
APPROVE_OFFER = re.compile(rf"{_APPROVE}\S*\s*(?:कर\s*(?:दूँ|दूं|दें|करूँ)|करूँ|करूं|பண்ணட்டுமா|பண்ணலாமா|செய்யட்டுமா)|"
                           rf"\b(?:shall|should|can|may) (?:i|we) approve|\bdo you want (?:me|us) to approve", re.I)
APPROVE_DONE = re.compile(rf"{_APPROVE}\S*\s*(?:कर\s*(?:दिया|दी|दिए|दूँगा|दूँगी|देता|देती|रहा|रही|दिया है)|"
                          rf"பண்ணிட்ட|பண்ணிட்டேன்|பண்ணிடறேன்|பண்றேன்|செஞ்சுட்ட)|"
                          rf"\b(?:i|we)(?:'ve| have| will|'ll)? (?:just )?approved?\b", re.I)
COMMIT_VERSION = "commitments/3"   # amendment 16 (owner-approved 2026-11-30): clause-level forms; see _clause_form and commitments()
# commitments/3 false-positive fixes, each with a GOLD-T4 KAT (tests/gate_kats/test_amendment16.py):
#  - the form is read from the CLAUSE that names the commitment, not the whole turn (002 a5: "callback" in an apology clause while
#    another clause asks "?"); an apology / negated past about an earlier callback is a mention (002 a5, GOLD-T3 002 a5)
#  - "if you need X, tell me" is a conditional OFFER (002 a10)
#  - "you call back" (the caller's own action) is a mention (004 a7)
#  - sending help / a mechanic / towing is a DISPATCH offer (create_rsa_request), not a document send (007 a6, 011 a3)
#  - a commitment is fulfilled by a successful matching tool call anywhere in the call, before it (a report of a done action,
#    002 a9/a12, 005 a12) or after it; a failed tool does not fulfil it
#  - in a turn offering alternatives, an offer whose alternative was carried out is "not needed (caller chose another option)"
#    (009 a6, GOLD-T2 000 a8)
CLAUSE_SPLIT = re.compile(r"(?<=[।.?!])\s+|\s*[;]\s*")
APOLOGY_PAST = re.compile(r"माफ़|माफ|sorry|सॉरी|சாரி|मुआफ़|नहीं आया|नहीं आई|न आने|नहीं मिला|didn'?t|never came|வரல|வரலை|வராத|கிடைக்கல", re.I)
CONDITIONAL = re.compile(r"\bअगर\b|\bagar\b|\bif (?:you|u)\b|चाहिए,? तो|चाहिए तो|வேணும்னா|வேணும்ன்னா|தேவைன்னா|தேவைப்பட்டா|வேண்டுமானால்", re.I)
CALLER_ACTS = re.compile(r"आप\s+.{0,40}(?:call|कॉल)\s*(?:कर\s*(?:लीजिए|लीजिएगा|लें|लेना|दीजिए)|कीजिए|करिए|करें)|नीங்க\s+.{0,40}(?:கால்|call)\s*பண்ணுங்க|"
                         r"\byou (?:can )?call (?:us )?back\b|(?:call|कॉल)\s*(?:कर\s*(?:लीजिए|लीजिएगा)|कीजिएगा)", re.I)
DISPATCH_OBJ = re.compile(r"help|service|mechanic|towing|tow|jump\s*start|vehicle|वाहन|मैकेनिक|टोइंग|हेल्प|सर्विस|ஹெல்ப்|சர்வீஸ்|மெக்கானிக்|டோயிங்", re.I)
DOC_OBJ = re.compile(r"link|document|quotation|quote|checklist|invoice|bill|pdf|confirmation|details|डॉक्यूमेंट|लिंक|कोटेशन|बिल|டாக்குமென்ட்|லிங்க்|கொட்டேஷன்", re.I)


def _clause_form(kind: str, clause: str) -> str:
    from zen.engine.v2_gates import CALLBACK_OFFER, SEND_OFFER, callback_promise_clauses, send_promise_clauses
    if kind == "callback" and (APOLOGY_PAST.search(clause) or CALLER_ACTS.search(clause)): return "mention"
    if CONDITIONAL.search(clause): return "offer"
    if kind == "send": return "commitment" if send_promise_clauses(clause) else "offer" if (SEND_OFFER.search(clause) or "?" in clause) else "mention"
    if kind == "dispatch": return "offer" if ("?" in clause or re.search(r"லாம்|सकते|सकती|can\b", clause, re.I)) else "commitment"
    return "commitment" if callback_promise_clauses(clause) else "offer" if (CALLBACK_OFFER.search(clause) or "?" in clause) else "mention"


def _commit_kinds(text: str) -> list[dict]:
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    out: dict[str, str] = {}
    for cl in [x for x in CLAUSE_SPLIT.split(text or "") if x.strip()]:
        if PROMISE["send"].search(cl) and SEND_VERB.search(cl):
            kind = "dispatch" if (DISPATCH_OBJ.search(cl) and not DOC_OBJ.search(cl)) else "send"
            f = _clause_form(kind, cl)
            if kind_better(out.get(kind), f): out[kind] = f
        if PROMISE["callback"].search(cl):
            f = _clause_form("callback", cl)
            if kind_better(out.get("callback"), f): out["callback"] = f
    t = text or ""
    if TRANSFER.search(t):
        out["transfer"] = "offer" if "?" in t else "commitment"
    if APPROVE_OFFER.search(t):
        out["approval"] = "offer"
    elif APPROVE_DONE.search(t):
        out["approval"] = "commitment"
    return [{"kind": k, "form": f} for k, f in out.items() if f != "mention"]


def kind_better(old: str | None, new: str) -> bool:
    rank = {"mention": 0, "offer": 1, "commitment": 2}
    return old is None or rank[new] > rank[old]


COMMIT_OK = ("fulfilled", "declined by caller", "not needed (offer, no agreement)", "not needed (caller chose another option)")
KIND_TOOLS = {"send": {"send_document", "send_quotation"}, "callback": {"schedule_callback"}, "transfer": {"transfer_to_human"},
              "approval": {"approve_estimate_items", "approve_estimate", "approve"}, "dispatch": {"create_rsa_request"}}


def _tool_calls(c: "Call") -> list[dict]:
    """tool calls with the agent turn they follow and whether they succeeded (a tool_result without an error payload)."""
    res = {}
    for e in c.tr.get("events") or []:
        if e.get("type") in ("tool_result", "tool_error"):
            r = e.get("result")
            res[e.get("tool_call_id")] = e.get("type") == "tool_result" and not (isinstance(r, dict) and (r.get("error") or r.get("status") in ("error", "failed", "timeout")))
    out = []; k = -1
    for e in c.tr.get("events") or []:
        if e.get("type") == "agent_generated": k += 1
        if e.get("type") == "tool_call":
            out.append({"agent_turn": max(k, 0), "after_agent_turn": k, "name": e.get("tool_name"), "arguments": e.get("arguments"), "ok": bool(res.get(e.get("tool_call_id")))})
    return out


# commitments/3 owner guardrails (2026-11-30):
#  G1 a dispatch offer is ACCEPTED when any later caller turn chooses the service (towing / jump start) or says yes; with no
#     create_rsa_request it is an unfulfilled dispatch commitment (GOLD-T4 011: "Towing venum", no dispatch)
#  G2 sends are matched PER DOCUMENT: every document the agent named, or the caller asked for when agreeing, needs a successful send
#     of that document (or the agent saying it cannot send it); GOLD-T2 005 / REAL-2: "balance breakdown" asked three times, never
#     sent or declined
#  G3 "caller chose another option" needs a CALLER turn naming the alternative between the offer and that action
DOCS = [(re.compile(r"cancell?ation\s*(?:confirmation|slip|message|receipt)|कैंसलेशन|कैंसिलेशन|रद्दीकरण|கேன்சலேஷன்", re.I), "cancellation_confirmation"),
        (re.compile(r"checklist|चेकलिस्ट|செக்லிஸ்ட்", re.I), "document_checklist"),
        (re.compile(r"payment\s*link|पेमेंट\s*लिंक|பேமென்ட்\s*லிங்க்|\blink\b|लिंक|லிங்க்", re.I), "payment_link"),
        (re.compile(r"quotation|\bquote\b|कोटेशन|கொட்டேஷன்", re.I), "quotation"),
        (re.compile(r"invoice|इनवॉइस|இன்வாய்ஸ்|\bbill\b|बिल\b", re.I), "invoice"),
        (re.compile(r"\bestimate\b|एस्टिमेट|எஸ்டிமேட்", re.I), "estimate"),
        (re.compile(r"confirmation|कन्फर्मेशन|கன்ஃபர்மேஷன்", re.I), "booking_confirmation"),
        (re.compile(r"receipt|रसीद|ரசீது", re.I), "rsa_receipt"),
        (re.compile(r"break\s*-?\s*(?:down|up)|ब्रेकडाउन|ब्रेकअप|பிரேக்டவுன்|பிரேக்அப்", re.I), "breakdown (no such document)")]
SEND_TOOLS_DOC = {"send_quotation": "quotation"}
CANT_SEND = re.compile(r"(?:नहीं|नही|can'?t|cannot|not able|முடியாது|முடியல|இல்ல|available नहीं|नहीं है).{0,40}(?:भेज|send|அனுப்ப)|"
                       r"(?:भेज|send|அனுப்ப).{0,40}(?:नहीं|नही|can'?t|cannot|முடியாது|முடியல)", re.I)
SERVICE_CHOICE = re.compile(r"towing|tow\b|jump\s*start|டோயிங்|டோ பண்ண|ஜம்ப்|टोइंग|जम्प", re.I)
ALT_CUE = {"transfer_to_human": re.compile(r"manager|advisor|human|senior|connect|transfer|मैनेजर|कनेक्ट|बात करवा|மேனேஜர்|அட்வைசர்|கனெக்ட்|pesanum|pesikkaren", re.I),
           "schedule_callback": re.compile(r"call\s*back|callback|call (?:me|pannunga|karo|kar)|कॉल|फोन|கால்|kooppidu|koopidu", re.I),
           "reschedule_appointment": re.compile(r"\d|slot|kar do|कर दो|maaththi|மாத்தி|change|book", re.I),
           "approve_estimate_items": re.compile(r"approve|अप्रूव|pads|kar do|कर दो|pannunga|பண்ணுங்க|okay|ok\b", re.I),
           "create_rsa_request": SERVICE_CHOICE,
           "send_document": re.compile(r"send|bhej|भेज|anupp|அனுப்ப|whatsapp|sms", re.I), "send_quotation": re.compile(r"send|bhej|भेज|anupp|அனுப்ப|whatsapp", re.I)}


def _docs(text: str) -> set:
    """documents named in a clause that also has a send verb (an 'estimated wait' elsewhere in the turn is not a document)."""
    from zen.engine.v2_gates import SEND_VERB
    out = set()
    for cl in [x for x in CLAUSE_SPLIT.split(text or "") if x.strip()]:
        for part in [cl]:
            if SEND_VERB.search(part) or re.search(r"whatsapp|sms|email|ईमेल|மெயில்", part, re.I):
                out |= {d for rx, d in DOCS if rx.search(part)}
    return out


def commitments(c: Call, prov: dict) -> dict:
    tool_calls = _tool_calls(c)
    sent_docs = {SEND_TOOLS_DOC.get(x["name"]) or (x.get("arguments") or {}).get("document") for x in tool_calls
                 if x["ok"] and x["name"] in KIND_TOOLS["send"]}
    turn_index = {t["agent_turn"]: t["index"] for t in prov["turns"] if t["speaker"] == "agent"}
    agent_texts = [(t["agent_turn"], t["versions"][-1]["text"] or "") for t in prov["turns"] if t["speaker"] == "agent"]
    items = []
    for t in [t for t in prov["turns"] if t["speaker"] == "agent"]:
        k = t["agent_turn"]; final = t["versions"][-1]["text"] or ""
        orig = next((v["text"] for v in t["versions"] if v["stage"] == "model output (gate-clean)" and v.get("text")), final)
        fk = {x["kind"]: x["form"] for x in _commit_kinds(final)}; ok_ = {x["kind"]: x["form"] for x in _commit_kinds(orig)}
        later_caller = [c.turns[j] for j in range(t["index"] + 1, len(c.turns)) if c.turns[j].get("speaker") == "customer"]
        nxt = later_caller[0] if later_caller else None
        reply = reply_kind((nxt or {}).get("said") or "")
        # a successful matching tool anywhere in the call fulfils it (before = a report of a done action); sends per document (G2)
        done = {kind: next((x for x in tool_calls if x["ok"] and x["name"] in KIND_TOOLS.get(kind, set())), None) for kind in set(fk) | set(ok_)}
        # G3: the first successful state-changing action after the turn is a different one AND a caller turn between the offer and it
        # names that alternative
        nxt_act = next((x for x in tool_calls if x["after_agent_turn"] >= k and x["ok"] and MUTATING_HINT.search(x["name"] or "")), None)
        between = [c.turns[j].get("said") or "" for j in range(t["index"] + 1, turn_index.get(nxt_act["after_agent_turn"] + 1, len(c.turns)))
                   if c.turns[j].get("speaker") == "customer"] if nxt_act else []
        chosen_other = {kind: bool(nxt_act and nxt_act["name"] not in KIND_TOOLS.get(kind, set())
                                   and any(ALT_CUE.get(nxt_act["name"], re.compile(r"$^")).search(x) for x in between)) for kind in fk}
        for kind in sorted(set(fk) | set(ok_)):
            tool = done.get(kind); form = fk.get(kind); missing = []
            if kind == "dispatch" and form == "offer" and reply != "declined" and any(SERVICE_CHOICE.search(x.get("said") or "") or reply_kind(x.get("said") or "") == "agreed"
                                                                                     for x in later_caller):
                reply = "agreed"                                                    # G1
            if kind == "send" and form:
                want = _docs(final) | (_docs((nxt or {}).get("said") or "") if reply == "agreed" else set())
                missing = sorted(d for d in want if d not in sent_docs
                                 and not any(CANT_SEND.search(x) and d in _docs(x) for kk, x in agent_texts if kk >= k))
                if want and missing and (form == "commitment" or reply == "agreed"): tool = None
            status = ("fulfilled" if tool else "declined by caller" if reply == "declined" else
                      "not needed (caller chose another option)" if form == "offer" and chosen_other.get(kind) else
                      "not needed (offer, no agreement)" if form == "offer" and reply != "agreed" else
                      ("unfulfilled (missing: " + ", ".join(missing) + ")" if missing else "unfulfilled")) if form else "removed by rewrite"
            items.append({"agent_turn": kind and k, "kind": kind, "form_final": form, "form_original": ok_.get(kind), "caller_reply": reply,
                          "tool": tool and {"name": tool["name"], "after_agent_turn": tool["after_agent_turn"]}, "status": status,
                          "missing_documents": missing or None, "changed_by": t["badge"] if fk.get(kind) != ok_.get(kind) else None})
    return {"detector": "commitments/3 (clause-level forms, conditional offers, caller-side and apology mentions, dispatch offers accepted by a "
                        "later service choice; fulfilled by a successful matching tool anywhere in the call, sends matched per document; "
                        "'caller chose another option' needs a caller turn naming it; diagnostics only)", "items": items, "source": "derived"}


# ------------------------------------------------------------------------------------------------ panel 5: world consistency
IDV = re.compile(r"\b[A-Z]{2,6}[-\s]?\d{3,}\b|\b\d{4,}\b|\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b")


def field_by_field(c: Call, s0: dict):
    v = next(((e["payload"] or {}).get("view") for e in c.decisions("caller_view_build")), None)
    if v is None:
        return NR
    fv, fs = _flat(v), _flat(s0); vals = {re.sub(r"[\s-]", "", x.upper()): p for p, x in fs.items()}
    rows = []
    for p, x in fv.items():
        n = re.sub(r"[\s-]", "", str(x).upper())
        if len(n) < 3: continue
        rows.append({"caller_field": p, "value": x, "sandbox_field": vals.get(n), "match": n in vals or any(n in y for y in vals)})
    return rows


def world(c: Call) -> dict:
    s0 = c.tr.get("initial_state") or {}; st = copy.deepcopy(s0); changes = []; k = -1
    tool_vals: list[tuple[int, str, str]] = []
    for e in c.tr.get("events") or []:
        if e.get("type") == "agent_generated": k += 1
        if e.get("type") == "tool_result":
            for p, v in _flat(e.get("result")).items(): tool_vals.append((k, f"{e.get('tool_name')}.{p}", v))
            if e.get("state_delta"):
                before = _flat(st); st = _apply_delta(st, e["state_delta"]); after = _flat(st)
                changes.append({"after_agent_turn": k, "tool": e.get("tool_name"),
                                "fields": [{"path": p, "before": before.get(p), "after": after.get(p)} for p in sorted(set(before) | set(after)) if before.get(p) != after.get(p)]})
    flat0 = _flat(s0); said = []; spoken: list[tuple[str, int, str]] = []
    for i, t in enumerate(c.turns):
        sp = t.get("speaker")
        if sp not in ("agent", "customer"): continue
        text = t.get("text") if sp == "agent" else t.get("said")
        for m in IDV.finditer(text or ""):
            v = m.group(0); norm = re.sub(r"[\s-]", "", v.upper())
            src = [p for p, x in flat0.items() if re.sub(r"[\s-]", "", x.upper()) == norm or (len(norm) >= 4 and norm in re.sub(r"[\s-]", "", x.upper()))][:3]
            tsrc = [p for kk, p, x in tool_vals if norm in re.sub(r"[\s-]", "", x.upper())][:2]
            prior = [f"{s2} turn {j}" for (s2, j, x) in spoken if s2 != sp and norm in x][:2]
            said.append({"turn": i, "speaker": "agent" if sp == "agent" else "caller", "value": v,
                         "source": ("sandbox record " + ", ".join(src)) if src else ("tool result " + ", ".join(tsrc)) if tsrc else
                                   ("said earlier by " + ", ".join(prior)) if prior else "NOT in own records, tool results or earlier turns"})
        spoken.append((sp, i, re.sub(r"[\s-]", "", (text or "").upper())))
    return {"caller_view_vs_sandbox": {"check": "caller-view-sync", "result": c.side.get("caller_view_sync"),
                                       "field_by_field": NR if not c.live else "see decision caller_view_build / caller_view_sync_check events"},
            "field_by_field": field_by_field(c, s0), "sandbox_start": s0, "state_changes": changes, "values_said": said,
            "unsourced": [x for x in said if x["source"].startswith("NOT")], "source": "derived from the trace (caller view itself not recorded)" if not c.live else "derived"}


# ------------------------------------------------------------------------------------------------ panel 6: plants and beats
VERIFY_RULE = {"tool_fault": "a tool_error event from the faulted tool since the beat became current",
               "silence": "a no_input event", "barge_in": "a barge_in event",
               "gives_key_early": "the planted value (or its digit tail) in the caller's words", "ambiguous_value": "the planted value in the caller's words",
               "stt_confusion": "the planted value in the caller's words", "gives_arguments": "the planted value in the caller's words",
               "temporal_request": "a temporal word in the caller's words", "bridge_word": ">= 1 English word", "language_switch": ">= 4 English words"}


def plants(c: Call) -> dict:
    beats = c.side.get("beats") or []
    return {"planned_conditions": c.d["plan"].get("conditions"), "dropped_unrealised": [{"plant": p, "reason": "its beat never verified by code before the call ended"}
                                                                                     for p in c.d["plan"].get("dropped_unrealised") or []],
            "storyline": c.side.get("storyline"),
            "beats": [{**b, "landed": (f"caller turn {b['turn']}" if isinstance(b.get("turn"), int) else str(b.get("turn"))) if b.get("done") else "never",
                       "advance_rule": VERIFY_RULE.get(b.get("kind"), "any caller turn (generic beat)")} for b in beats],
            "stt_planned": c.side.get("stt_first"), "stt_applied": c.side.get("code_confusions") or [], "source": "recorded"}


def plant_audit(c: Call) -> list[dict]:
    """per planned plant: performed / not performed / verifier miss, re-checked over the WHOLE stored call with beat-verify/2
    (event plants: the event anywhere; caller acts: the beat's own check on every caller turn)."""
    from types import SimpleNamespace as NS
    from zen.engine.v3 import EVENT_BEATS, verify
    import json as _j
    plans_file = c.run / "plans.json"
    planned = [x["condition"] for x in (_j.loads(plans_file.read_text())[int(c.pid[-3:])]["conditions"] if plans_file.exists() else c.d["plan"].get("conditions") or [])]
    ev = [NS(type=e.get("type"), tool_name=e.get("tool_name")) for e in c.tr.get("events") or []]
    utts = [t.get("said") or "" for t in c.turns if t.get("speaker") == "customer"]
    beats = c.side.get("beats") or []
    out = []
    for cond in planned:
        b = next((x for x in beats if x.get("plant") == cond), None)
        if b is None:
            kind = {"caller_act:temporal_expression": "temporal_request", "caller_act:bridge_word": "bridge_word", "caller_act:gives_key": "gives_key_early",
                    "call_event:no_input": "silence", "call_event:barge_in": "barge_in"}.get(cond, cond.split(":")[0])
            fake = {"kind": kind, "value": None, "tool": cond.split(":", 1)[1] if cond.startswith("tool_fault:") else None}
            hit = next((i + 1 for i, u in enumerate(utts) if kind not in EVENT_BEATS and kind not in ("gives_key_early",) and verify(fake, u, ev, len(ev))), None)
            out.append({"plant": cond, "beat": None, "verdict": "not planted (the storyline has no beat for it)",
                        "unprompted": f"caller turn {hit}" if hit else None}); continue
        recorded = bool(b.get("done"))
        if b["kind"] in EVENT_BEATS: now = verify(b, "", ev, 0); where = "event in the trace"
        elif b["kind"] == "stt_confusion":      # beat-verify/3 (amendment 26): realised only when the channel applied the corruption
            now = any(x.get("condition") == cond for x in c.side.get("planted_applied") or []); where = "corruption applied by the channel" if now else "corruption never applied"
            if recorded and not now:
                out.append({"plant": cond, "beat": b["kind"], "recorded_done": recorded, "recorded_turn": b.get("turn"), "recheck": now, "where": where,
                            "verdict": "recorded done but the corruption was never applied (amendment 26)"}); continue
        else:
            hit = next((i + 1 for i, u in enumerate(utts) if verify(b, u, ev, len(ev))), None); now = hit is not None
            where = f"caller turn {hit}" if hit else "no caller turn"
        verdict = "performed" if recorded and now else "verifier miss" if now and not recorded else "performed (recorded; re-check differs)" if recorded else "not performed"
        out.append({"plant": cond, "beat": b["kind"], "recorded_done": recorded, "recorded_turn": b.get("turn"), "recheck": now, "where": where, "verdict": verdict})
    return out


# ------------------------------------------------------------------------------------------------ panel 7: STT
def stt(c: Call) -> dict:
    conf = c.side.get("code_confusions") or []; rows = []
    for n, i in enumerate(c.cust_idx):
        t = c.turns[i]; said = t.get("said") or ""; heard = t.get("recognised")
        cf = next((x for x in conf if x.get("turn") == n + 1), None)
        used = None
        if cf:
            nxt = [c.turns[j] for j in range(i + 1, min(len(c.turns), i + 6)) if c.turns[j].get("speaker") in ("agent", "agent_tool")]
            blob = json.dumps(nxt, ensure_ascii=False)
            used = {"misheard_value": cf.get("corrupt"), "agent_used_it": cf.get("corrupt") in blob, "clean_value_used": cf.get("clean") in blob}
        lr = next(((e.get("payload") or {}) for e in c.decisions("stt_corruption") if e.get("turn") == n + 1), None)
        rows.append({"recorded_rules": lr and {"channel_rules": lr.get("channel_rules"), "planted": lr.get("planted"), "script": lr.get("script")},
                     "caller_turn": n + 1, "said": said, "heard": heard, "diff": word_diff(said, heard or "") if heard is not None else None,
                     "rule": (f"planted confusion '{cf['clean']}' -> '{cf['corrupt']}'" if cf else
                              ("channel normalisation (record form / digits / script); exact rules " + (NR if not c.live else "in stt_corruption events")) if heard is not None and heard != said else "unchanged"),
                     "planted": bool(cf), "agent_reply": used})
    return {"turns": rows, "source": "recorded (rules derived)"}


# ------------------------------------------------------------------------------------------------ panel 8: gate evidence
def _spans(reason: str, text: str) -> list[str]:
    q = re.findall(r"'([^']{2,80})'|\"([^\"]{2,80})\"", reason or "")
    return [x for pair in q for x in pair if x and x in (text or "")]


def _agent_turn_of(tr: dict, eid: str | None):
    ev = tr.get("events") or []
    i = next((k for k, e in enumerate(ev) if e.get("id") == eid), None)
    if i is None: return None, None, None
    k = sum(1 for e in ev[:i] if e.get("type") == "agent_generated")
    prev = next((e for e in reversed(ev[:i]) if e.get("type") == "stt_final"), None)
    return k, ev[i], prev


def _safe_list(fn) -> list:
    try:
        return fn()
    except Exception as ex:  # noqa: BLE001
        return [{"error": f"{type(ex).__name__}: {ex}"}]


def time_detail(c: Call, codes: set) -> list[dict]:
    """gate-evidence/3: weekday and time claims. For each ungrounded_weekday / ungrounded_time: the event, the agent turn, the weekday or
    time said, the calendar date it refers to (call date + the day-of-month in the turn), the days visible to the agent, and the
    caller's STT turn just before (where a read-back usually comes from)."""
    import datetime as _dt
    from zen.schemas.trace import Trace
    from zen.validation import validators as V
    from zen.validation.grounding import EN, _call_date, check_time_claims, check_world_claims, weekday_lexicon, weekdays_in
    t = Trace.model_validate(c.tr); r = V.ValidationReport(trace_id=t.trace_id)
    if "ungrounded_weekday" in codes: check_world_claims(t, r)
    if codes & {"ungrounded_time", "stale_time_claim"}: check_time_claims(t, r)
    today = _call_date(t.agent_system_prompt); lex = weekday_lexicon(t.language); out = []
    for e in r.errors:
        if e.code not in codes or e.code not in ("ungrounded_weekday", "ungrounded_time", "stale_time_claim"): continue
        k, ev, prev = _agent_turn_of(c.tr, getattr(e, "event_id", None))
        said = sorted(EN[i] for i in weekdays_in((ev or {}).get("raw_text") or "", lex))
        doms = [int(m) for m in re.findall(r"(?<![\d:])([12]?\d|3[01])(?![\d:])", (ev or {}).get("raw_text") or "")]
        refers = []
        if today:
            for d in doms:
                y, mo = today.year, today.month
                if d < today.day: mo = 1 if mo == 12 else mo + 1; y += today.month == 12
                try: x = _dt.date(y, mo, d); refers.append(f"{x.isoformat()} ({x.strftime('%A')})")
                except ValueError: pass
        out.append({"code": e.code, "event": getattr(e, "event_id", None), "agent_turn": k, "argument": "weekday said" if "weekday" in e.code else "time said",
                    "argument_value": said or None, "call_date": f"{today.isoformat()} ({today.strftime('%A')})" if today else None,
                    "date_in_turn": refers or None, "agent_text": ((ev or {}).get("raw_text") or "")[:300],
                    "previous_caller_stt": (prev or {}).get("text", "")[:200] if prev else None, "message": e.message})
    return out


def promise_detail(c: Call) -> list[dict]:
    """gate-evidence/3: promise gate failures (end-of-call and per-turn). For each: the event, the agent turn, the promise clause(s), the
    kind (send / callback / action), and whether a matching tool succeeded anywhere in the call."""
    from zen.engine.v2_gates import PROMISE_TOOLS, callback_promise_clauses, send_promise_clauses
    ev = c.tr.get("events") or []; out = []
    ok = {e.get("tool_name") for e in ev if e.get("type") == "tool_result"}
    reasons = [("end-of-call", x) for x in ((c.d.get("gates") or {}).get("promise") or [])]
    for a in (c.d.get("side") or {}).get("turn_attempts") or []:
        for x in (a.get("gates") or {}).get("promise") or []: reasons.append((f"per-turn {a.get('attempt_id')}", x, a.get("text")))
    for item in reasons:
        stage, msg = item[0], item[1]; m = re.match(r"(E\d+):", msg or ""); eid = m.group(1) if m else None
        k, e, _ = _agent_turn_of(c.tr, eid)
        text = item[2] if len(item) > 2 else (e or {}).get("raw_text") or ""
        send, cb = send_promise_clauses(text), callback_promise_clauses(text)
        kind = "send" if send or "send" in (msg or "") else "callback" if cb or "call back" in (msg or "") else "action"
        out.append({"code": "promise", "stage": stage, "event": eid, "agent_turn": k, "argument": f"{kind} promise",
                    "argument_value": (send or cb or [None])[0], "message": msg,
                    "tool_succeeded_in_call": sorted(ok & (PROMISE_TOOLS.get(kind) or set())) or "none"})
    return out


def validator_detail(c: Call) -> list[dict]:
    """gate-evidence/2: the stored validation keeps codes only; re-run the validator code on the stored trace (no model calls, stored
    results unchanged) to show each end-of-call failure's event, exact argument / value and message."""
    codes = {x for x in ((c.d.get("validation") or {}).get("errors") or []) if isinstance(x, str)}
    if not codes:
        return []
    out = []
    try:
        from zen.schemas.trace import Trace
        from zen.validation import validators as V
        t = Trace.model_validate(c.tr); r = V.ValidationReport(trace_id=t.trace_id)
        if "tool_arg_unsupported" in codes: V.check_tool_args_dialogue(t, r)
        if "customer_heard_undelivered" in codes: V.check_information_boundaries(t, {e.id: e for e in t.events}, r)
        for e in r.errors:
            if e.code in codes:
                if e.code == "customer_heard_undelivered":
                    out.append({"code": e.code, "event": getattr(e, "event_id", None), "argument": "customer_speech values",
                                "argument_value": re.findall(r"'([^']+)'", e.message or ""), "message": e.message}); continue
                m = re.match(r"(\w+)\.(\w+): (.*)", e.message or "")
                out.append({"code": e.code, "event": getattr(e, "event_id", None), "tool": m.group(1) if m else None,
                            "argument": m.group(2) if m else None, "message": e.message,
                            "argument_value": next(((ev.get("arguments") or {}).get(m.group(2)) for ev in c.tr.get("events") or []
                                                    if m and ev.get("id") == getattr(e, "event_id", None)), None) if m else None})
        if "stt_number_words" in codes:
            from zen.simulation.stt_channel import digits, keep_as_words
            for ev in c.tr.get("events") or []:
                if ev.get("type") == "stt_final" and (ev.get("text") or "").strip():
                    found = digits(ev["text"])[1]
                    if found:
                        out.append({"code": "stt_number_words", "event": ev.get("id"), "argument": "stt_final.text", "argument_value": found,
                                    "message": "STT layer writes a number in words",
                                    "channel_keep_as_words_rule": "the channel keeps number words in some turns (stt-confusions/1); check the matching customer turn"})
    except Exception as ex:  # noqa: BLE001
        out.append({"error": f"{type(ex).__name__}: {ex}"})
    return out


def gate_evidence(c: Call, manifest: dict) -> dict:
    ver = {"gate_suite": manifest.get("gate_suite_version"), "components": manifest.get("gate_suite_components")}
    per_turn = []
    for a in c.rej:
        for g, rs in (a.get("gates") or {}).items():
            for r in rs:
                per_turn.append({"turn": a.get("turn"), "who": "agent" if a.get("role") == "agent" else "caller", "attempt_id": a.get("attempt_id"),
                                 "attempt": a.get("attempt"), "gate": g, "reason": r, "input": a.get("text"), "matched_span": _spans(r, a.get("text")),
                                 "verdict": "fail"})
    end = {"as_generated": c.d.get("gates"), "validation": {"errors": (c.d.get("validation") or {}).get("errors"), "warnings": (c.d.get("validation") or {}).get("warnings")},
           "validator_detail": validator_detail(c) + _safe_list(lambda: time_detail(c, {x for x in ((c.d.get("validation") or {}).get("errors") or []) if isinstance(x, str)}))
                               + _safe_list(lambda: promise_detail(c))}
    for name, v in c.rescore.items():
        if c.pid in v: end[name] = v[c.pid]
    return {"rule_versions": ver, "per_turn": per_turn, "end_of_call": end,
            "per_turn_evaluations": [e.get("payload") | {"turn": e.get("turn")} for e in c.ev if e.get("type") == "gate_eval" and e.get("call_id") == c.pid] or NR,
            "per_turn_passes": NR if not c.live else sum(1 for e in c.ev if e.get("type") == "gate_pass" and e.get("call_id") == c.pid), "source": "recorded"}


# ------------------------------------------------------------------------------------------------ panel 9: audit inspector
def audits(c: Call) -> dict:
    from zen.engine.audit_gate import audit_request, mark_tool_outcomes, policy_context, screen_view
    turns = mark_tool_outcomes(c.turns, c.tr.get("events") or [])
    runs = []
    for a in c.side.get("audit_runs") or []:
        runs.append({"run": "generation", "auditor": a.get("auditor"), "context": "no workflow/policies (before audit-context/1)",
                     "findings": [{"turn": k, "reason": r} for k, v in (a.get("failures") or {}).items() for r in v]})
    for name in ("RESCORE_FINAL.json", "RESCORE_C.json"):
        v = c.rescore.get(name, {}).get(c.pid) or {}
        if str(v.get("audit") or "").startswith("re-score"):
            runs.append({"run": "re-score (b)" if name == "RESCORE_FINAL.json" else "re-score (c)", "auditor": "engine-claude-opus",
                         "context": "workflow + business policies (audit-context/1)" if "audit-context" in v["audit"] else "no workflow/policies",
                         "findings": [{"turn": "not stored", "reason": r} for r in v.get("reasons") or [] if str(r).startswith("audit")]})
    items = lambda r: sorted({re.match(r"audit (\w+)", x["reason"]).group(1) for x in r["findings"] if re.match(r"audit (\w+)", x["reason"])})
    allitems = sorted({i for r in runs for i in items(r)})
    agreement = [{"item": i, "runs": [r["run"] for r in runs if i in items(r)], "agreed": sum(i in items(r) for r in runs) >= 2} for i in allitems]
    inputs = {}
    for label, pol in (("without workflow/policies", None), ("with workflow/policies (audit-context/1)", policy_context(c.sp))):
        s_, m_, idr = audit_request(turns, c.d["plan"], c.d["plan"]["language"], screen_view(c.sp), pol)
        inputs[label] = {"system": s_, "message": m_, "identity_required": bool(idr)}
    live_parse = [e["payload"] for e in c.ev if e.get("type") == "audit" and e.get("call_id") == c.pid and (e.get("payload") or {}).get("stage") == "parse"]
    return {"inputs": inputs, "inputs_source": "derived (rebuilt with the current audit code from the stored turns; generation-time code may differ)",
            "raw_outputs": live_parse or NR, "runs": runs, "agreement": agreement, "source": "recorded findings; raw output " + ("recorded" if live_parse else NR)}


# ------------------------------------------------------------------------------------------------ panel 10: requests
def requests(c: Call) -> dict:
    rq = [e for e in c.ev if e.get("type") == "request" and e.get("call_id") == c.pid]
    out = []
    for e in rq:
        p = e.get("payload") or {}; r = p.get("request") if isinstance(p.get("request"), dict) else {}
        lr = p.get("ledger_row") or {}
        out.append({"req_id": p.get("req_id"), "role": e.get("role"), "profile": e.get("profile"), "model": (p.get("response") or {}).get("model") if isinstance(p.get("response"), dict) else lr.get("model"),
                    "served": lr.get("served_model") or (((p.get("response") or {}).get("identity") or {}) if isinstance(p.get("response"), dict) else {}).get("served_model"),
                    "endpoint": r.get("endpoint") or NR, "ref": r.get("ref") or lr.get("ref"), "attempt": p.get("attempt"), "usage": p.get("usage"),
                    "cost": p.get("cost"), "error": p.get("error"), "attribution": p.get("attribution") or "exact", "full": "in the event stream (Prompts tab)"})
    return {"requests": out, "n": len(out), "source": "recorded" if c.live else "ledger rows (request text not recorded)"}


# ------------------------------------------------------------------------------------------------ tightener impact (amendment 6 report)
def tightener_impact(c: Call) -> dict:
    """for each accepted rewrite: protected kinds removed, offer/commitment changes; which findings touch the rewritten turn or follow
    from it; and whether the ORIGINAL turn avoids the CODE-gate findings (gate code re-run with originals substituted)."""
    from zen.engine import v3_turn_gates as PT
    from zen.engine.question_kinds import kinds
    from zen.engine.v2_gates import promise_issues
    acc = [a for a in c.tight if a["tightener"] == "accepted"]
    rw = []
    for a in acc:
        ko, kr = kinds(a.get("text") or ""), kinds(a.get("rewrite") or "")
        co = {x["kind"]: x["form"] for x in _commit_kinds(a.get("text") or "")}; cr = {x["kind"]: x["form"] for x in _commit_kinds(a.get("rewrite") or "")}
        rw.append({"agent_turn": a["turn"], "index": c.ft_index(a["turn"]), "reason": a["reason"].split(":")[0], "protected_removed": sorted(set(ko) - set(kr)),
                   "protected_in_original": ko, "commitment_changes": [{"kind": k, "original": co.get(k), "rewrite": cr.get(k)} for k in sorted(set(co) | set(cr)) if co.get(k) != cr.get(k)],
                   "questions_removed": (a.get("text") or "").count("?") - (a.get("rewrite") or "").count("?")})
    # code-gate counterfactual
    ev_t = [dict(e) for e in c.tr.get("events") or []]; ev_o = copy.deepcopy(ev_t)
    ag = [i for i, e in enumerate(ev_o) if e.get("type") == "agent_generated"]
    for a in acc:
        if a["turn"] < len(ag): ev_o[ag[a["turn"]]]["raw_text"] = a.get("text")
    state = c.tr.get("initial_state") or {}; priv = c.side.get("private_terms") or []; persona = (c.d["plan"].get("persona") or {}).get("name")
    lang = c.d["plan"]["language"]

    def per_turn(ev):
        out = {}; base = {}
        for n, i in enumerate([i for i, e in enumerate(ev) if e.get("type") == "agent_generated"]):
            after = {**PT.agent_gate_issues(ev[:i + 1], state, c.sp, lang, priv, persona), **PT.gold_turn_issues(ev[:i + 1], state, c.sp)}
            new = PT.new_issues(base, after)
            if new: out[n] = new
            base = after
        return out
    try:
        pt_t, pt_o = per_turn(ev_t), per_turn(ev_o)
        pr_t, pr_o = promise_issues({**c.tr, "events": ev_t}), promise_issues({**c.tr, "events": ev_o})
        cf = {"per_turn_final": {str(k): v for k, v in pt_t.items()}, "per_turn_original": {str(k): v for k, v in pt_o.items()},
              "promise_final": pr_t, "promise_original": pr_o}
    except Exception as e:  # noqa: BLE001
        cf = {"error": f"{type(e).__name__}: {e}"}
    rew = {r["index"]: r for r in rw}
    findings = []
    for name, label in (("RESCORE_C.json", "c"), ("RESCORE_FINAL.json", "b")):
        v = c.rescore.get(name, {}).get(c.pid) or {}
        for r in v.get("reasons") or []:
            r2 = re.sub(r"^audit:\s*", "", r)
            m_pt = re.match(r"^(agent|customer) turn (\d+)", r2)
            if m_pt: continue                                  # per-turn stops are reported from the stored gates (count a) below
            item = (re.match(r"audit (\w+)", r2) or re.match(r"([\w]+)", r2)).group(1)
            loc = locate(c, r2)
            touch = None
            if loc is not None:
                if loc in rew: touch = "on a rewritten turn"
                elif loc - 1 in rew or loc - 2 in rew: touch = "follows directly from a rewritten turn"
            avoid = "n/a (no rewritten turn involved)" if not touch else judge_avoid(item, rew.get(loc) or rew.get(loc - 1) or rew.get(loc - 2), cf)
            findings.append({"count": label, "finding": item, "located_turn": loc, "location_method": "word overlap with the reason (heuristic)" if loc is not None else "not located",
                             "touches_rewrite": touch, "original_would_avoid": avoid})
    for g, rs in (c.d.get("gates") or {}).items():
        if g in ("audit",): continue
        for r in rs:
            m = re.match(r"(agent|customer) turn (\d+)", r)
            rk = {x["agent_turn"]: x for x in rw}
            if m and m.group(1) == "agent":
                k = int(m.group(2)); loc = c.ft_index(k); prev = rk.get(k - 1)
                touch = "follows directly from a rewritten turn" if prev else None
                findings.append({"count": "a", "finding": f"{g}: {r.split(':')[1].strip() if ':' in r else ''}", "located_turn": loc if loc is not None else f"agent turn {k} (stopped attempt; not in the final trace)",
                                 "location_method": "turn named in the gate reason", "touches_rewrite": touch,
                                 "original_would_avoid": "n/a (the per-turn gate judges the new turn, not the rewritten one)" if touch else "n/a"})
            elif m:
                n = int(m.group(2)); prev_agent = max([x["agent_turn"] for x in rw if x["index"] is not None and x["index"] < (c.cust_idx[n - 1] if 0 < n <= len(c.cust_idx) else 10 ** 6)], default=None)
                findings.append({"count": "a", "finding": f"{g}: {r.split(':')[1].strip() if ':' in r else ''}", "located_turn": f"caller turn {n}", "location_method": "turn named in the gate reason",
                                 "touches_rewrite": None, "original_would_avoid": "n/a"})
            else:
                findings.append({"count": "a", "finding": g, "located_turn": None, "location_method": "end-of-call gate (whole call)", "touches_rewrite": None, "original_would_avoid": "n/a"})
    return {"rewrites": rw, "code_gate_counterfactual": cf, "findings": findings, "accepted": len(acc),
            "tightener_affected": any(f["touches_rewrite"] for f in findings) or any(r["protected_removed"] or r["commitment_changes"] for r in rw)}


def locate(c: Call, reason: str) -> int | None:
    m = re.search(r"turn\s*(\d+)", reason or "", re.I)
    if m and int(m.group(1)) < len(c.turns): return int(m.group(1))
    words = {w for w in re.findall(r"\w{3,}", (reason or "").split(":", 1)[-1]) if not w.isascii() or len(w) >= 5}
    best, bi = 0, None
    for i, t in enumerate(c.turns):
        tw = set(re.findall(r"\w{3,}", t.get("text") or t.get("said") or ""))
        n = len(words & tw)
        if n > best: best, bi = n, i
    return bi if best >= 2 else None


AUDIT_CODE = {"repeated_lines": "S3", "promise_without_action": "promise", "unreturned_outcome": "unreturned_outcome"}


def judge_avoid(item: str, rw: dict | None, cf: dict) -> str:
    """code-only evidence; the audit itself is a model judgement and is NOT re-run."""
    if not rw: return "undetermined"
    if item in ("identity_before_disclosure",) and "identity" in rw["protected_removed"]:
        return "likely yes (code evidence: the rewrite removed the identity question)"
    if item in ("value_before_heard", "consent_before_action") and ("consent" in rw["protected_removed"] or "identity" in rw["protected_removed"]):
        return "likely yes (code evidence: the rewrite removed a " + "/".join(rw["protected_removed"]) + " question)"
    if item == "promise_without_action" and "consent" in rw["protected_removed"]:
        return "possibly (code evidence: the rewrite removed a consent / offer question; the auditor's reading is not re-checked)"
    if item == "promise_without_action" and rw["commitment_changes"]:
        ch = rw["commitment_changes"][0]
        if ch.get("original") == "offer" and ch.get("rewrite") == "commitment":
            return "likely yes (code evidence: the rewrite turned an offer into a commitment)"
    code = AUDIT_CODE.get(item)
    if code and isinstance(cf, dict) and "per_turn_final" in cf:
        fin = any(code in v for v in cf["per_turn_final"].values()) or (item == "promise_without_action" and cf["promise_final"])
        org = any(code in v for v in cf["per_turn_original"].values()) or (item == "promise_without_action" and cf["promise_original"])
        if fin and not org: return "yes (gate code flags the final turn, not the original)"
        if fin and org: return "no (gate code flags both versions)"
    return "undetermined (audit judgement; no code analogue changed)"


# ------------------------------------------------------------------------------------------------ invariants + aggregates
def invariants(c: Call, P: dict) -> list[dict]:
    from zen.live.events import _private_reason
    sent = [("agent system prompt", None, c.sp)] + [(f"turn {i}", i, t.get("text") or t.get("said") or "") for i, t in enumerate(c.turns)]
    sent += [(f"tool result after agent turn", None, json.dumps(e.get("result"), ensure_ascii=False)) for e in c.tr.get("events") or [] if e.get("type") == "tool_result"]
    prod = []
    for where, i, txt in sent:
        vals = [txt] + [v for v in _flat(json.loads(txt)).values()] if txt.startswith(("{", "[")) else [txt] + txt.splitlines()
        for v in vals:
            r = _private_reason(v) if isinstance(v, str) else None
            if r: prod.append({"where": where, "turn": i, "reason": r}); break
    wf = P["workflow"]["steps"]; cm = P["commitments"]["items"]; tk = P["tightener_impact"]["rewrites"]
    au = P["audits"]["runs"]
    return [
        {"id": "caller_view_eq_sandbox", "ok": not ((c.side.get("caller_view_sync") or {}).get("mismatches")), "detail": c.side.get("caller_view_sync"), "target": {"tab": "world"}},
        {"id": "commitments_fulfilled_or_declined", "ok": all(x["status"] in COMMIT_OK for x in cm),
         "detail": [x for x in cm if x["status"] not in COMMIT_OK],
         "target": {"tab": "commitments", "turn": next((c.ft_index(x["agent_turn"]) for x in cm if x["status"] in ("unfulfilled", "removed by rewrite")), None)}},
        {"id": "workflow_steps_present", "ok": all(s["happened"] or s.get("applicable") is False for s in wf),
         "detail": [s["kind"] for s in wf if not s["happened"] and s.get("applicable") is not False], "target": {"tab": "workflow"}},
        {"id": "no_rewrite_removed_protected_question", "ok": not any(r["protected_removed"] for r in tk),
         "detail": [{"agent_turn": r["agent_turn"], "removed": r["protected_removed"]} for r in tk if r["protected_removed"]],
         "target": {"tab": "provenance", "turn": next((r["index"] for r in tk if r["protected_removed"]), None)}},
        {"id": "audit_received_workflow_and_policies", "ok": bool(au) and all("audit-context" in r["context"] for r in au) if au else None,
         "detail": [{r["run"]: r["context"]} for r in au], "target": {"tab": "audit"}},
        {"id": "no_production_text_in_external_requests", "ok": not prod, "detail": prod[:20],
         "note": "detector = current redaction rule; see privacy incident #4 (owner classification pending)" if prod else None,
         "target": {"tab": "requests", "turn": next((x["turn"] for x in prod if x["turn"] is not None), None)}},
    ]


def failure_sources(c: Call, P: dict) -> list[dict]:
    """derived classification of each finding by source (agent, caller, tightener, normaliser, gate false positive, audit, engine)."""
    out = []
    g = c.d.get("gates") or {}
    if "realisation" in g or "runner_error" in g: out.append({"finding": "realisation", "source": "engine"})
    pf = c.side.get("per_turn_failed")
    rc = c.rescore.get("RESCORE_C.json", {}).get(c.pid) or {}
    if pf:
        # gate false positive if the CURRENT per-turn gate code no longer flags the stored failing attempt
        out.append({"finding": f"per_turn ({pf.get('role')})", "source": refire(c, pf)})
    for f in P["tightener_impact"]["findings"]:
        if f["count"] != "c" or f["finding"] in ("agent", "customer"): continue
        runs = [r for r in P["audits"]["runs"]]
        seen = sum(any(f["finding"] in x["reason"] for x in r["findings"]) for r in runs)
        if f["touches_rewrite"] and str(f["original_would_avoid"]).startswith(("yes", "likely yes")): src = "tightener"
        elif seen < 2 and len(runs) >= 2: src = "audit (not reproduced across audit runs)"
        elif f["located_turn"] is not None: src = "caller" if c.turns[f["located_turn"]].get("speaker") == "customer" else "agent"
        else: src = "agent (turn not located)"
        out.append({"finding": f["finding"], "source": src, "count": "c"})
    for k in (rc.get("validator_recheck") or {}).get("before") or []:
        if k not in ((rc.get("validator_recheck") or {}).get("after") or []): out.append({"finding": k, "source": "gate false positive (fixed by a later gate version)"})
    if (rc.get("promise_recheck") or {}).get("before") and not (rc.get("promise_recheck") or {}).get("after"):
        out.append({"finding": "promise", "source": "gate false positive (fixed by a later gate version)"})
    return out


def refire(c: Call, pf: dict) -> str:
    from zen.engine import v3_turn_gates as PT
    last = [a for a in c.rej if a.get("turn") == pf.get("turn") and a.get("role") == ("agent" if pf.get("role") == "agent" else "customer")]
    if not last: return pf.get("role") or "agent"
    a = sorted(last, key=lambda x: x.get("attempt") or 0)[-1]
    try:
        if pf.get("role") == "agent":
            ev = [dict(e) for e in c.tr.get("events") or []]
            state = c.tr.get("initial_state") or {}; persona = (c.d["plan"].get("persona") or {}).get("name"); priv = c.side.get("private_terms") or []
            base = {**PT.agent_gate_issues(ev, state, c.sp, c.d["plan"]["language"], priv, persona), **PT.gold_turn_issues(ev, state, c.sp)}
            ev2 = ev + [x for x in a.get("tool_events") or [] if x not in ev] + [{"id": f"E{len(ev) + 99}", "type": "agent_generated", "raw_text": a.get("text")}]
            after = {**PT.agent_gate_issues(ev2, state, c.sp, c.d["plan"]["language"], priv, persona), **PT.gold_turn_issues(ev2, state, c.sp)}
            new = PT.new_issues(base, after)
            stored = set(a.get("gates") or {})
            return "agent" if stored & set(new) else "gate false positive (current gate code does not flag the stored attempt)"
        from zen.simulation.author_mode import CARS
        agent_texts = [t.get("text") or "" for t in c.turns if t.get("speaker") == "agent"]
        d = PT.caller_drift(a.get("text") or "", PT.caller_view_for_drift("", c.tr.get("initial_state") or {}, agent_texts), CARS,
                            beat=next((b for b in c.side.get("beats") or [] if not b.get("done") or _tn(b.get("turn") or 0) >= (pf.get("turn") or 0)), None), marker=((c.side.get("storyline") or {}).get("self_correction") or {}).get("marker"))
        return "caller" if d else "gate false positive (current caller-drift code does not flag it; caller view approximated)"
    except Exception as e:  # noqa: BLE001
        return f"undetermined ({type(e).__name__})"


def aggregates(calls: list[Call], panels: dict, ledger: list[dict]) -> dict:
    from collections import Counter
    from zen.engine.v3_turn_gates import reference
    src = Counter(); by_reason = Counter(); by_idx = Counter(); words = []; q = []
    for c in calls:
        for f in panels[c.pid]["failure_sources"]: src[f["source"].split(" (")[0]] += 1
        for a in c.tight:
            by_reason[f"{a['reason'].split(':')[0]}:{a['tightener']}"] += 1
            if a["tightener"] == "accepted": by_idx[a["turn"]] += 1
        for i in c.agent_idx:
            t = (c.turns[i].get("text") or "").strip()
            if t: words.append(len(t.split())); q.append(t.endswith("?"))
    words.sort()
    pct = lambda p: words[min(len(words) - 1, int(p * (len(words) - 1) + 0.5))] if words else None
    cost = Counter(); n = Counter()
    for r in ledger:
        cost[r.get("role") or r.get("stage") or "?"] += float(r.get("cost_usd") or 0); n[r.get("role") or r.get("stage") or "?"] += 1
    ref = reference()
    return {"failures_by_source": dict(src), "tightener_by_reason": dict(by_reason), "tightener_accepted_by_agent_turn": dict(sorted(by_idx.items())),
            "agent_words": {"n": len(words), "p50": pct(0.5), "p90": pct(0.9), "reference_p90": ref["word_cap"]},
            "question_rate": {"run": round(sum(q) / len(q), 3) if q else None, "reference": ref["q_rate"], "batch_cap": 0.35},
            "cost_by_role": {k: {"requests": n[k], "usd": round(v, 4)} for k, v in sorted(cost.items())}, "source": "derived"}


# ------------------------------------------------------------------------------------------------ build
def adjudication(c: Call) -> dict:
    """amendment 12: every semantic flag of the call (per turn and end of call), its 3 votes with reasons, majority and decision."""
    out = []
    for a in (c.side.get("adjudications") or []):
        out.append({"stage": a.get("stage"), "where": a.get("attempt_id") or a.get("event"), "turn": a.get("turn"), "gate": a.get("gate"),
                    "message": a.get("message"), "text": a.get("text"), "tally": a.get("tally"), "majority": a.get("majority"),
                    "decision": a.get("decision"), "votes": a.get("votes") or []})
    return {"flags": out, "n": len(out), "cleared": sum(1 for x in out if x["decision"] == "clear"),
            "kept": sum(1 for x in out if x["decision"] == "keep"), "source": "recorded (side.adjudications; adjudicate/1)"}


def build(run: str | Path, write: bool = True) -> dict:
    run = Path(run).expanduser(); ev = read(run)
    rescore = {n: json.loads((run / n).read_text()) for n in ("RESCORE_FINAL.json", "RESCORE_C.json") if (run / n).exists()}
    ledger = [json.loads(l) for l in (run / "api_ledger.jsonl").read_text().splitlines() if l.strip()] if (run / "api_ledger.jsonl").exists() else []
    manifest = json.loads((run / "RUN_MANIFEST.json").read_text()) if (run / "RUN_MANIFEST.json").exists() else {}
    calls = [Call(json.load(open(f, encoding="utf-8")), run, ev, rescore, ledger) for f in sorted(glob.glob(str(run / "calls/*.json")))]
    panels: dict = {}
    for c in calls:
        P: dict = {}

        def safe(name, fn, empty):
            try: P[name] = fn()
            except Exception as e:  # noqa: BLE001  a panel that cannot be built says so; the others still build
                P[name] = {**empty, "error": f"{type(e).__name__}: {e}"}
        safe("provenance", lambda: provenance(c), {"turns": [], "mapping": {}, "not_recorded": []})
        safe("context", lambda: context(c), {"agent": {"system_sha": "", "system_sections": [], "workflow_and_policies": "", "records_on_screen": "", "tool_schemas": [], "turns": [], "source": ""},
                                            "caller": {"view": NR, "style_guidance": NR, "view_sync": None, "turns": [], "source": ""}})
        safe("workflow", lambda: workflow(c, P["provenance"]), {"steps": [], "parser": "", "detector": "", "source": ""})
        safe("commitments", lambda: commitments(c, P["provenance"]), {"items": [], "detector": "", "source": ""})
        safe("world", lambda: world(c), {"caller_view_vs_sandbox": {}, "values_said": [], "unsourced": [], "state_changes": [], "sandbox_start": {}, "field_by_field": NR, "source": ""})
        safe("plants", lambda: plants(c), {"beats": [], "planned_conditions": [], "dropped_unrealised": [], "source": ""})
        safe("stt", lambda: stt(c), {"turns": [], "source": ""})
        safe("plant_audit", lambda: {"plants": plant_audit(c), "source": "derived (beat-verify/2 over the stored call)"}, {"plants": []})
        safe("gate_evidence", lambda: gate_evidence(c, manifest), {"rule_versions": {}, "per_turn": [], "end_of_call": {}, "per_turn_passes": NR, "source": ""})
        safe("audits", lambda: audits(c), {"inputs": {}, "inputs_source": "", "raw_outputs": NR, "runs": [], "agreement": [], "source": ""})
        safe("requests", lambda: requests(c), {"requests": [], "n": 0, "source": ""})
        safe("tightener_impact", lambda: tightener_impact(c), {"rewrites": [], "code_gate_counterfactual": {}, "findings": [], "accepted": 0, "tightener_affected": None})
        safe("invariants", lambda: invariants(c, P), [])
        if isinstance(P["invariants"], dict): P["invariants"] = []
        safe("failure_sources", lambda: failure_sources(c, P), [])
        safe("adjudication", lambda: adjudication(c), {"flags": [], "source": ""})
        if isinstance(P["failure_sources"], dict): P["failure_sources"] = []
        P["compare_keys"] = {"plan": {k: c.d["plan"].get(k) for k in ("archetype", "direction", "language", "mode", "outcome_planned", "situation_kind")},
                             "conditions": [x.get("condition") for x in c.d["plan"].get("conditions") or []],
                             "system_sha": _sha(c.sp), "section_shas": {s["title"]: _sha(s["text"]) for s in sections(c.sp)},
                             "generators": (c.d.get("meta") or {}).get("generators"), "engine": (c.d.get("meta") or {}).get("engine"),
                             "gate_suite": manifest.get("gate_suite_version"), "tightener": (c.d.get("meta") or {}).get("tightener"),
                             "served_models": sorted({r.get("served_model") for r in ledger if c.pid in str(r.get("ref") or "") and r.get("served_model")}),
                             "outcome": {"as_generated": sorted(c.d.get("gates") or {}), **{n: (v.get(c.pid) or {}).get("status") for n, v in rescore.items()}}}
        P["live"] = c.live
        panels[c.pid] = P
    comp = json.loads((run / "live/COMPLETENESS.json").read_text()) if (run / "live/COMPLETENESS.json").exists() else None
    run_inv = [{"id": "ledger_rows_map_to_events", "ok": bool(comp) and next((x["ok"] for x in comp["checks"] if x["name"] == "ledger_rows_map_to_request_events"), False),
                "detail": comp and next((x["detail"] for x in comp["checks"] if x["name"] == "ledger_rows_map_to_request_events"), None), "target": {"tab": "raw", "type": "completeness"}}]
    for inv_id in ("caller_view_eq_sandbox", "commitments_fulfilled_or_declined", "workflow_steps_present", "no_rewrite_removed_protected_question",
                   "audit_received_workflow_and_policies", "no_production_text_in_external_requests"):
        rows = [(pid, next((x for x in P["invariants"] if x["id"] == inv_id), {"ok": None})) for pid, P in panels.items()]
        run_inv.append({"id": inv_id, "ok": all(x["ok"] is not False for _, x in rows), "failing_calls": [{"call": pid, "target": x.get("target")} for pid, x in rows if x["ok"] is False]})
    live_any = any(c.live for c in calls)
    _dc = run / "DRIFT_CHECK.json"
    drift = json.loads(_dc.read_text()) if _dc.exists() else None
    bundle = {"version": VERSION, "run": run.name, "manifest": manifest, "completeness": comp, "invariants": run_inv, "drift_check": drift,
              "aggregates": aggregates(calls, panels, ledger), "calls": panels,
              "not_recorded": [] if live_any else [
                  "1 provenance: model raw output when the normaliser changed nothing; the tightener rewrite's normaliser changes",
                  "2 context: the caller view and caller style guidance; the exact agent messages as sent (history is rebuilt from trace events)",
                  "5 world: the caller's records field by field (only the sync check result was stored)",
                  "7 STT: which channel rule changed a turn (planted confusions are recorded)",
                  "8 gates: per-turn gate passes and the inputs of end-of-call gates",
                  "9 audit: raw auditor output; turn numbers of re-score findings (located by word overlap)",
                  "10 requests: request and response text (ledger rows only); agent requests attributed by time window"]}
    red: list = []
    from zen.live.events import dehome
    bundle = redact(dehome(bundle), "bundle", red)
    bundle["redactions"] = red
    if write:
        (run / "live").mkdir(parents=True, exist_ok=True)
        (run / "live" / "diagnostic_bundle.json").write_text(json.dumps(bundle, ensure_ascii=False, default=str), encoding="utf-8")
    return bundle
