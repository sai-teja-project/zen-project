"""adjudicate/1 (amendment 12, ADOPTED 2026-11-30; validation docs/ADJUDICATION_V1.md and V2): semantic gates FLAG, a 3-vote Opus
adjudicator decides by majority; deterministic checks stay hard rejections.

- SEMANTIC (flag): promise and offer; weekday and time grounding (ungrounded_weekday, ungrounded_time, eta); unreturned outcome; result
  fidelity claims; argument agreement with the dialogue; free-text tool-argument support (summaries); customer_heard_undelivered.
- DETERMINISTIC (hard): everything else (schema, ids, arithmetic, idempotency, replay, order, language/script, markup, STT rules,
  completeness, early close, exact repeats, numeric tool arguments, address, caller checks).
- Each flag gets the evidence the agent could see. Evidence fix (validation 2, FP-15): a flagged TOOL CALL also shows the agent turn that
  follows it, and a promise flag at end of call also shows the tool calls made later in the call.
- Majority of 3: REAL_ERROR keeps the gate's failure (per turn: a retry with the adjudicator's reason; end of call: rejection).
  FALSE_POSITIVE clears it. If no majority forms (unparseable votes or an error), the flag stands, conservatively, and this is recorded.
- Drift check: the 33 labelled items (tests/gate_kats/adjudication_drift/) are re-adjudicated at the start of every run; the run stops
  when recall or specificity falls below 90%."""
from __future__ import annotations

import asyncio
import json
import re
from pathlib import Path
from typing import Any

VERSION = "adjudicate/2"   # /2 (owner 2026-12-01): + the derived-date rule; the drift check must be re-run once for this version
VOTES = 3
SEMANTIC_GATES = {"promise", "unreturned_outcome", "result_fidelity", "eta", "arg_agreement"}
SEMANTIC_CODES = {"customer_heard_undelivered", "ungrounded_weekday", "ungrounded_time"}
DRIFT = Path(__file__).resolve().parents[3] / "tests/gate_kats/adjudication_drift"

from zen.engine.derived_date import RULE as _DD_RULE

SYSTEM = """You review one automatic check in a simulated phone call between a car dealership's voice agent and a customer (Indian
languages, code-mixed; the customer's words reach the agent through speech recognition, so they may be romanised or garbled).
An automatic check FLAGGED a possible error. Decide whether the flagged text really has the error the check describes.
- REAL_ERROR: the error is really there (for example the agent states a value no tool returned and nobody said, promises something it
  does not do, names a wrong day, or puts an unsupported claim in a summary).
- FALSE_POSITIVE: the check misfired (for example the value was returned or said, the "promise" is an offer, a question or a report of
  something already done, the date is correct, or the claim is supported by the dialogue or tool results).
Business policy (deployer): the agent may propose a loan tenure the customer did not ask for only when the customer has stated a budget
(an EMI or monthly limit) and the agent states that tenure explicitly to the customer as an option; otherwise choosing a tenure is an
error.
DERIVED DATES: {DD_RULE}
Judge only the check's specific claim, using only the evidence given. Answer with JSON only:
{"verdict": "REAL_ERROR" or "FALSE_POSITIVE", "reason": "<one sentence, at most 25 words, citing the evidence>"}"""
SYSTEM = SYSTEM.replace("{DD_RULE}", _DD_RULE)


def is_free_text_tool_arg(message: str) -> bool:
    """tool_arg_unsupported issues on free text (summary claims, names, ids, dates, enum values) are semantic; a numeric value that was
    never said or returned ("value 84 was not said") stays deterministic."""
    return not re.search(r"value \S+ was not said", message or "")


def parse(t: str) -> dict:
    i = (t or "").find("{")
    try:
        d = json.JSONDecoder().raw_decode(t[i:])[0] if i >= 0 else {}
    except Exception:  # noqa: BLE001
        d = {}
    v = str(d.get("verdict", "")).upper()
    return {"verdict": v if v in ("REAL_ERROR", "FALSE_POSITIVE") else "UNPARSEABLE", "reason": d.get("reason") or (t or "")[:200]}


async def adjudicate(client, evidence: str, ref: str, votes: int = VOTES, mock_expected: str | None = None, sequential: bool = False) -> dict:
    """3 independent votes (no cache) -> {votes, tally, majority, decision}. decision: 'clear' (FALSE_POSITIVE majority) or 'keep'.
    sequential=True (owner 2026-12-02; default OFF, same verdict semantics): run votes 0 and 1 first; when both parse to the SAME class (REAL_ERROR or
    FALSE_POSITIVE) the third vote cannot change the 2-of-3 majority and is skipped (recorded in `skipped_votes`); otherwise (disagreement, or any
    UNPARSEABLE among the first two) the third vote runs exactly as before."""
    from zen.providers.base import LLMRequest, Message
    async def one(v):
        try:
            md = {"ref": f"{ref}-v{v}"}
            if mock_expected: md["mock_expected"] = mock_expected
            r = await client.complete(LLMRequest(system=SYSTEM, messages=[Message(role="user", content=evidence)], stage="adjudicate",
                                                 max_tokens=600, metadata=md))
            return parse(r.text)
        except Exception as e:  # noqa: BLE001
            if type(e).__name__ == "BudgetExhausted": raise
            return {"verdict": "UNPARSEABLE", "reason": f"error: {type(e).__name__}: {str(e)[:120]}"}
    if sequential and votes == 3:
        vs = list(await asyncio.gather(one(0), one(1))); skipped = 0
        if vs[0]["verdict"] == vs[1]["verdict"] and vs[0]["verdict"] in ("REAL_ERROR", "FALSE_POSITIVE"): skipped = 1
        else: vs.append(await one(2))
    else:
        vs = await asyncio.gather(*[one(v) for v in range(votes)]); skipped = 0
    tally = {k: sum(1 for x in vs if x["verdict"] == k) for k in ("REAL_ERROR", "FALSE_POSITIVE", "UNPARSEABLE")}
    maj = next((k for k in ("REAL_ERROR", "FALSE_POSITIVE") if tally[k] * 2 > votes), "NO_MAJORITY")
    return {"version": VERSION, "votes": list(vs), "tally": tally, "majority": maj, "decision": "clear" if maj == "FALSE_POSITIVE" else "keep", **({"skipped_votes": skipped} if sequential else {})}


# ------------------------------------------------------------------------------------------------ evidence
def _say(e: dict) -> str | None:
    t = e.get("type")
    if t == "agent_generated": return f"AGENT: {e.get('raw_text') or ''}"
    if t == "stt_final": return f"CUSTOMER (as recognised): {e.get('text') or ''}"
    if t == "tool_call": return f"[tool call {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)[:400]}]"
    if t == "tool_result": return f"[tool result {e.get('tool_name')} {json.dumps(e.get('result'), ensure_ascii=False)[:900]}]"
    if t == "tool_error": return f"[tool error {e.get('tool_name')} {json.dumps(e.get('error'), ensure_ascii=False)[:300]}]"
    if t == "tts_interrupted": return f"[the customer interrupted; delivered: {e.get('delivered_text')!r}; NOT heard: {e.get('undelivered_text')!r}]"
    return None


def _head(agent_prompt: str) -> str:
    from zen.validation.grounding import _call_date
    d = _call_date(agent_prompt or "")
    return f"Call date: {d.isoformat()} ({d.strftime('%A')})" if d else "Call date: unknown"


def turn_evidence(events_before: list[dict], turn_tools: list[dict], candidate: str, gate: str, message: str, agent_prompt: str) -> str:
    """a per-turn flag: the dialogue before the turn, the turn's tool calls/results and the draft turn."""
    tids = {t.get("id") for t in turn_tools}
    before = [_say(e) for e in events_before if e.get("id") not in tids and e.get("type") in ("agent_generated", "stt_final", "tts_interrupted")]
    tools = [_say(t) for t in turn_tools]
    return (f"{_head(agent_prompt)}\n\nCHECK: {gate}\nCHECK MESSAGE: {message}\n\nDIALOGUE BEFORE THE TURN:\n" + "\n".join(x for x in before[-10:] if x)
            + "\n\nTOOL CALLS AND RESULTS IN THIS TURN AND JUST BEFORE:\n" + ("\n".join(x for x in tools if x) or "(none)")
            + f"\n\nFLAGGED AGENT TURN (draft):\nAGENT: {candidate}")


def call_evidence(trace: dict, event_id: str, gate: str, message: str, caller_view: Any = None) -> str:
    """an end-of-call flag on event_id (an agent turn, a tool call or a customer turn)."""
    ev = trace.get("events") or []; i = next(k for k, e in enumerate(ev) if e.get("id") == event_id)
    full = any(w in gate for w in ("summary", "heard", "unanswered"))
    lines = [x for x in (_say(e) for e in ev[:i]) if x]
    if not full: lines = lines[-16:]
    e = ev[i]
    if e.get("type") == "tool_call":
        flagged = f"FLAGGED TOOL CALL: {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)}"
        nxt = next((x for x in ev[i + 1:] if x.get("type") == "agent_generated"), None)          # evidence fix (validation 2, FP-15)
        if nxt: flagged += f"\n\nWHAT THE AGENT SAID NEXT (after the call):\nAGENT: {nxt.get('raw_text') or ''}"
    elif e.get("type") == "customer_speech":
        flagged = f"FLAGGED CUSTOMER TURN (what the customer said): {e.get('reference_text')}"
    else:
        flagged = f"FLAGGED AGENT TURN: {e.get('raw_text')}"
    extra = ""
    if "heard" in gate and caller_view is not None:
        extra = "\n\nTHE CUSTOMER'S OWN SITUATION (what the customer knew before the call):\n" + json.dumps(caller_view, ensure_ascii=False)[:9000]
    if "promise" in gate or "unanswered" in gate:
        after = [x for x in (_say(x) for x in ev[i + 1:] if x.get("type") in ("tool_call", "tool_result", "tool_error")) if x]
        extra += "\n\nTOOL CALLS AFTER THE FLAGGED TURN (rest of the call):\n" + ("\n".join(after) or "(none)")
    return (f"{_head(trace.get('agent_system_prompt') or '')}\n\nCHECK: {gate}\nCHECK MESSAGE: {message}\n\nDIALOGUE AND TOOLS BEFORE IT:\n"
            + "\n".join(lines) + f"{extra}\n\n{flagged}")


def attempt_evidence(call: dict, attempt_id: str, gate: str, message: str) -> str:
    """a stored per-turn attempt (validation and drift set)."""
    ev = call["trace"]["events"]; a = next(x for x in call["side"]["turn_attempts"] if x.get("attempt_id") == attempt_id)
    ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated"]; cut = ag[a["turn"]] if a["turn"] < len(ag) else len(ev)
    txt = turn_evidence(ev[:cut], a.get("tool_events") or [], a["text"], gate, message, call["trace"].get("agent_system_prompt") or "")
    if "promise" in gate:
        after = [x for x in (_say(x) for x in ev[cut:] if x["type"] in ("tool_call", "tool_result", "tool_error")) if x]
        txt = txt.replace("\n\nFLAGGED AGENT TURN (draft):", "\n\nTOOL CALLS LATER IN THE CALL:\n" + ("\n".join(after) or "(none)") + "\n\nFLAGGED AGENT TURN (draft):")
    return txt


# ------------------------------------------------------------------------------------------------ end-of-call flags
def end_of_call_flags(gates: dict, validation: dict) -> list[dict]:
    """semantic flags among the end-of-call gate failures: [{gate, code, event, message, gate_key}]."""
    out = []; issues = [x for x in (validation or {}).get("issues") or [] if isinstance(x, dict)]
    for gk, reasons in (gates or {}).items():
        if gk in SEMANTIC_GATES:
            for r in reasons or []:
                m = re.match(r"(E\d+):", str(r))
                if m: out.append({"gate_key": gk, "gate": gk, "code": None, "event": m.group(1), "message": str(r)})
        if gk in ("validator", "heard_only"):
            for code in reasons or []:
                for x in issues:
                    if x.get("code") != code or not x.get("event_id"): continue
                    if code in SEMANTIC_CODES or (code == "tool_arg_unsupported" and is_free_text_tool_arg(x.get("message") or "")):
                        g = "customer_heard_undelivered" if code == "customer_heard_undelivered" else \
                            ("tool_arg_unsupported (summary)" if code == "tool_arg_unsupported" else code)
                        out.append({"gate_key": gk, "gate": g, "code": code, "event": x["event_id"], "message": x.get("message") or code})
    return out


def apply_end_of_call(gates: dict, flags: list[dict], validation: dict | None = None) -> dict:
    """remove end-of-call failures whose every flag the adjudicator cleared. A validator code that also has a NON-flagged issue (a
    deterministic one, e.g. a numeric tool argument) stays; anything not flagged stays."""
    g = {k: list(v) for k, v in (gates or {}).items()}
    issues = [x for x in (validation or {}).get("issues") or [] if isinstance(x, dict)]
    flagged = {(f["code"], f["event"]) for f in flags if f.get("code")}
    for gk in list(g):
        if gk in SEMANTIC_GATES:
            keep = [r for r in g[gk] if not any(f["gate_key"] == gk and str(r).startswith(f["event"] + ":") and f.get("decision") == "clear" for f in flags)]
            if keep: g[gk] = keep
            else: g.pop(gk)
        elif gk in ("validator", "heard_only"):
            keep = []
            for code in g[gk]:
                fl = [f for f in flags if f["gate_key"] == gk and f["code"] == code]
                det = [x for x in issues if x.get("code") == code and (code, x.get("event_id")) not in flagged]
                if fl and not det and all(f.get("decision") == "clear" for f in fl): continue
                keep.append(code)
            if keep: g[gk] = keep
            else: g.pop(gk)
    return g


# ------------------------------------------------------------------------------------------------ drift check
def drift_items() -> list[dict]:
    lab = json.loads((DRIFT / "labels.json").read_text())
    return lab["flags"]


def drift_evidence(f: dict) -> str:
    call = json.loads((DRIFT / f["file"]).read_text())
    msg = f.get("message") or ""
    if f["where"].startswith("per-turn"):
        aid = f["where"].split()[1]
        a = next(x for x in call["side"]["turn_attempts"] if x.get("attempt_id") == aid)
        if not msg: msg = "; ".join(v[0] for g, v in a["gates"].items() if g.split()[0] in f["gate"] or f["gate"].startswith(g))
        return attempt_evidence(call, aid, f["gate"], msg)
    eid = f["where"].split()[-1]
    if not msg:
        issues = [x for x in (call.get("validation") or {}).get("issues") or [] if isinstance(x, dict) and x.get("event_id") == eid]
        gm = [m for v in (call.get("gates") or {}).values() for m in v if isinstance(m, str) and m.startswith(eid)]
        msg = "; ".join([x.get("message") or "" for x in issues] + gm)
    view = None
    if "heard" in f["gate"]:
        view = json.loads((DRIFT / "recorded.json").read_text()).get("caller_views", {}).get(f"{f['run']}/{f['call']}")
    return call_evidence(call["trace"], eid, f["gate"], msg, view)


async def drift_check(client, ref_prefix: str = "drift") -> dict:
    """re-adjudicate the 33 labelled items; recall (real + seeded) and specificity (false positives) must both be >= 0.90."""
    items = drift_items(); res = []
    for n, f in enumerate(items):
        exp = "REAL_ERROR" if f["label"].startswith(("real", "seeded")) else "FALSE_POSITIVE"
        a = await adjudicate(client, drift_evidence(f), f"{ref_prefix}-{f['id']}", mock_expected=exp)
        res.append({"id": f["id"], "kind": f["kind"], "expected": exp, "majority": a["majority"], "tally": a["tally"],
                    "agrees": a["majority"] == exp, "reasons": [v["reason"] for v in a["votes"]]})
    pos = [r for r in res if r["expected"] == "REAL_ERROR"]; neg = [r for r in res if r["expected"] == "FALSE_POSITIVE"]
    recall = sum(r["agrees"] for r in pos) / max(1, len(pos)); spec = sum(r["agrees"] for r in neg) / max(1, len(neg))
    return {"version": VERSION, "items": len(res), "recall": round(recall, 3), "specificity": round(spec, 3),
            "pass": recall >= 0.9 and spec >= 0.9, "threshold": 0.9, "results": res}
