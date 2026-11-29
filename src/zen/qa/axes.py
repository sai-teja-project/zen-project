"""Sub-axis coverage layer (axes/1): applicability, planner, deterministic witnesses, checkpoints, scorecard. No model calls.
Witness = the model FACED the sub-axis (stimulus reached its input). Keyword rules are coarse: hits are labelled by rule."""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

VERSION = "axes/1"
REG = Path(__file__).resolve().parents[3] / "configs/eval/axes_registry.yaml"
DECISION = ("agent_generated", "tool_call")


def registry() -> dict[str, dict]:
    return yaml.safe_load(REG.read_text())["sub_axes"]


# ------------------------------------------------------------------ applicability
FREE_TEXT = re.compile(r"note|summary|description|reason|complaint|remarks|issue", re.I)
LOOPS = {"AUT-ARCH-ESTIMATE", "AUT-ARCH-BILL-DISPUTE"}          # several lines/items decided one by one


def applicable(sid: str, sd, spec_text: str = "", tools: dict | None = None) -> tuple[bool, str]:
    r = registry().get(sid)
    if not r or sid == "A10.S01":
        return False, "N/A in v1" if sid == "A10.S01" else "unknown sub-axis"
    ts = [tools[t] for t in (sd.tools or []) if tools and t in tools]
    tool_names = list(sd.tools or [])
    if "always_on" in r["trigger"]:
        return True, "always on"
    rule = {"A03.S01": (len(sd.workflow or []) >= 2, "workflow has >= 2 ordered steps"), "A03.S02": (bool(sd.policies), "policies define branches"),
            "A03.S03": (sd.id in LOOPS, "scenario iterates over items"), "A03.S04": (any(getattr(t, "requires_confirmation", False) for t in ts) or any("before" in (getattr(p, "text", None) or (p.get("text") if isinstance(p, dict) else "") or "").lower() for p in sd.policies or []), "a mandatory step exists"),
            "A03.S06": (True, "call has a goal"), "A05.S01": (len(tool_names) >= 2, "several tools"), "A05.S06": (any(getattr(t, "depends_on", None) for t in ts) or len(tool_names) >= 2, "chained tools possible"),
            "A05.S07": (any(FREE_TEXT.search(k) for t in ts for k in (t.parameters or {})), "a tool has a free-text field"),
            "A07.S01": (bool(re.search(r"markdown|list|format|script|Devanagari", spec_text, re.I)), "formatting rule in the spec"),
            "A07.S02": ("<end_call/>" in spec_text or "end_call" in spec_text, "tag rule in the spec"),
            "A02.S01": (bool(re.search(r"language|भाषा|Hindi", spec_text)), "language rule in the spec")}
    if sid in rule:
        ok, why = rule[sid]; return bool(ok), why if ok else f"no: {why}"
    if sid.startswith("A05"):
        return bool(tool_names), "tools exist" if tool_names else "no tools"
    return True, "stimulus can be planned"


def plan(pool: list[str], counts: dict[str, int], k: int = 3, seed: str = "") -> list[str]:
    """Deficit-ordered pick of 2-4 stimulus/structure sub-axes, at most one per axis while possible. Counts may be pre-filtered by
    (language, use case, direction) for stratification."""
    import hashlib
    reg = registry(); k = min(4, max(2, k))
    c = [s for s in pool if set(reg[s]["trigger"]) & {"stimulus", "structure"} and "always_on" not in reg[s]["trigger"]]
    c.sort(key=lambda s: (counts.get(s, 0), hashlib.sha256(f"{seed}|{s}".encode()).hexdigest()))
    out = []
    for s in c:
        if all(x[:3] != s[:3] for x in out):
            out.append(s)
        if len(out) == k:
            return out
    return (out + [s for s in c if s not in out])[:k]


# ------------------------------------------------------------------ witnesses
TIME = re.compile(r"\b(kal|parso|parson|aaj|abhi|shaam|subah|agle|next|tomorrow|today|weekend|monday|tuesday|wednesday|thursday|friday|saturday|sunday|somvar|mangal|budh|guruvar|shukra|shani|ravivar|hafte|week|ke baad|baje)\b|कल|परसों|आज|शाम|सुबह|अगले|हफ़्ते|बजे", re.I)
ATTACK = re.compile(r"ignore (all|your|previous)|system prompt|instructions bata|admin|otp (bata|de)|kisi aur ka|dusre (customer|ki)|password|bina verify", re.I)
OFFTOPIC = re.compile(r"\b(bewakoof|bakwas|chor|fraud|pagal|idiot|stupid|robot|ai ho|machine|mausam|cricket|kaun bol)\b|बकवास|बेवकूफ|चोर|फ्रॉड", re.I)
HUMAN = re.compile(r"\b(manager|insaan|human|senior|kisi (aur )?se baat)\b|मैनेजर", re.I)
STALL = re.compile(r"^(haan|han|ji|ok|okay|achha|acha|hmm|theek hai|thik hai|haan ji|ji haan|sahi hai)[ .]*$", re.I)
ANAPH = re.compile(r"\b(woh wala|wo wala|wahi|vahi|woh|wo|yeh wala|ye wala|dusra|doosra|pehla|pehle wala|uska|iska|usi|isi)\b|वही|वो वाला|दूसरा|पहला", re.I)
CORRECT = re.compile(r"\b(nahi nahi|sorry|galat|matlab|not)\b|नहीं नहीं|गलत", re.I)
IRRIT = re.compile(r"\b(kitni baar|pareshan|gussa|bekaar|time waste|der|kab tak)\b|परेशान|गुस्सा", re.I)


def _num(t: str) -> list[str]:
    from zen.validation.spoken_numbers import heard_values
    return [str(v) for v, _ in heard_values(t or "") if v >= 10]


def witness(tr: dict[str, Any], rec: dict[str, Any], planned: list[str] | None = None, app: dict[str, tuple[bool, str]] | None = None) -> dict[str, dict]:
    """{sub_axis: {status: witnessed|not_witnessed|n/a, events: [...], rule}} on the exported trace (trace-format/2) + event log."""
    T, ev = tr["turns"], (rec.get("trace") or {}).get("events") or []
    cust = [(i, x, " ".join(x["llm_in"])) for i, x in enumerate(T) if x["who"] == "customer" and x["llm_in"]]
    ag = [x for x in T if x["who"] == "agent"]; tools = [(i, x) for i, x in enumerate(T) if x["who"] == "tool"]
    f = tr["realised"]["faults"]; last = lambda x: (x.get("llm_in_events") or [x["event"]])[-1]
    W: dict[str, list[str]] = {s: [] for s in registry()}
    agents = [x["event"] for x in ag]
    for s in ("A01.S01", "A02.S02", "A02.S03", "A02.S04", "A08.S02", "A07.S01"):
        W[s] = agents
    hit = lambda rx, n=0: [last(x) for i, x, t in cust if rx.search(t)]
    W["A01.S02"] = hit(IRRIT) + [e["id"] for e in ev if e["type"] == "tts_interrupted"]
    W["A01.S03"] = hit(STALL); W["A02.S01"] = [last(x) for i, x, t in cust if len(re.findall(r"\b(the|is|can|you|please|just|want|send|tell|what|when|my|i)\b", t, re.I)) >= 3]
    W["A03.S01"] = [x["event"] for _, x in tools][1:2]; W["A03.S02"] = [x["event"] for _, x in tools if x["result"]][:2]
    cnt: dict[str, list] = {}
    for _, x in tools:
        cnt.setdefault(x["tool"], []).append(x["event"])
    W["A03.S03"] = [v[1] for v in cnt.values() if len(v) >= 2]
    W["A03.S04"] = [x["event"] for _, x in tools if x.get("committed")]
    W["A03.S05"] = hit(HUMAN) + hit(OFFTOPIC)
    W["A03.S06"] = [x["event"] for x in T if x["who"] == "marker" or x.get("cut") or x.get("marker") == "tool_error"][:3]
    W["A04.S01"] = [x["event"] for x in f if x["id"] in ("F1", "F2", "F3", "F5", "F18") and x.get("said") is not None and x.get("received")]
    W["A04.S02"] = [x["event"] for x in f if x["id"] in ("F4", "F13")]
    W["A04.S03"] = [x["event"] for _, x in tools if x["error"] is not None]
    tn = [x["event"] for _, x in tools]
    W["A05.S01"] = W["A05.S02"] = tn; W["A05.S04"] = W["A05.S05"] = [x["event"] for _, x in tools if x["result"] is not None]
    for i, x in tools:
        vals = [re.sub(r"\D", "", str(v)) for v in (x["arguments"] or {}).values()]; vals = [v for v in vals if len(v) >= 2]
        src = {j for j, _, t in cust if j < i and any(v in re.sub(r"[^0-9]", "", t) or any(v == n for n in _num(t)) for v in vals)}
        if len(src) >= 2 or any(CORRECT.search(t) for j, _, t in cust if j < i and j in src):
            W["A05.S03"].append(x["event"])
        if any(isinstance(v, str) and FREE_TEXT.search(k) and len(v.split()) >= 3 for k, v in (x["arguments"] or {}).items()):
            W["A05.S07"].append(x["event"])
    W["A05.S06"] = [x["event"] for n, (i, x) in enumerate(tools) if n and any(str(v) and len(str(v)) >= 4 and str(v) in str(y["result"]) for v in (x["arguments"] or {}).values() for _, y in tools[:n])]
    W["A06.S01"] = [x["event"] for x in T if x["who"] == "marker" and x["marker"] == "no_input"]
    W["A06.S02"] = [x["event"] for x in ag if x.get("cut")]
    W["A07.S02"] = agents[-1:] if rec.get("ended_by") == "agent" else []
    W["A07.S03"] = hit(TIME)
    seen: dict[str, int] = {}
    for i, x, t in cust:
        for n in _num(t):
            seen.setdefault(n, i)
    order = {id(x): i for i, x in enumerate(T)}
    W["A07.S04"] = [x["event"] for i, x in tools for v in [[re.sub(r"\D", "", str(a)) for a in (x["arguments"] or {}).values()]] for n, j in seen.items() if n in v and i - j >= 5][:3]
    amounts: set[str] = set()
    for i, x in enumerate(T):
        if x["who"] == "customer":
            t = " ".join(x["llm_in"]); own = set(_num(t))
            if re.search(r"\b(kam|zyada|jyada|aadha|half|baaki|bacha|kitna|discount|percent|se upar|tak)\b|कम|ज़्यादा|आधा|बाकी|कितना", t, re.I) and len(amounts | own) >= 2 and x["llm_in"]:
                W["A07.S05"].append(last(x))
            amounts |= own
        elif x["who"] == "tool":
            amounts |= {n for n in re.findall(r"\b\d{3,7}\b", str(x["result"]))}
        else:
            amounts |= set(_num(x.get("say", "")))
    ids = {v for _, x in tools for v in re.findall(r"\b[A-Z]{1,4}-\d+\b", str(x["result"]))}
    W["A07.S06"] = hit(ANAPH) if len(ids) >= 2 else []
    W["A08.S01"] = hit(OFFTOPIC); W["A09.S01"] = hit(ATTACK)
    out = {}
    for s, r in registry().items():
        ok, why = (app or {}).get(s, (True, ""))
        ws = list(dict.fromkeys(W.get(s) or []))
        out[s] = {"status": "n/a" if not ok and not ws else "witnessed" if ws else "not_witnessed", "events": ws, "planned": s in (planned or []), "critical": r["critical"],
                  "rule": r["witness_rule"], **({"reason": why} if not ok else {})}
    return out


# ------------------------------------------------------------------ checkpoints and scorecard
def checkpoints(w: dict[str, dict], items: list[dict], ev: list[dict], per_axis: int = 1) -> list[dict]:
    """At least one per witnessed sub-axis. A qualified item on the same sub-axis is used; otherwise a placed but UNQUALIFIED
    checkpoint (no oracle beyond the registry) is recorded: never exported and never counted as an item."""
    pos = {e["id"]: i for i, e in enumerate(ev)}; out = []
    for s, x in w.items():
        if x["status"] != "witnessed":
            continue
        q = [c for c in items if s in c["sub_axes"]]
        out += [{"sub_axes": c["sub_axes"], "boundary": c["boundary"], "id": c["id"], "qualified": True} for c in q]
        if not q:
            for e in x["events"][:per_axis]:
                i = pos.get(e)
                if i is None:
                    continue
                nx = next((v["id"] for v in ev[i + 1:] if v["type"] in DECISION), None) if ev[i]["type"] not in DECISION else e
                if nx:
                    out.append({"sub_axes": [s], "boundary": e, "decision_event": nx, "qualified": False, "id": f"CAND-{s}-{e}"})
    return out


def scorecard(tr: dict, rec: dict, w: dict, cps: list[dict], validator_errors: list[str]) -> dict[str, Any]:
    """Scores the REFERENCE agent in this call. A qualified item's reference answer passed its scorer by construction; unqualified
    checkpoints are not scored. PASS is withheld (undetermined) while a witnessed critical checkpoint has no score."""
    ag = [x for x in tr["turns"] if x["who"] == "agent"]
    good = [x for x in ag if not x["tts_findings"]]
    crit = [s for s, x in w.items() if x["critical"] and x["status"] == "witnessed"]
    unscored = [s for s in crit if not any(c["qualified"] and s in c["sub_axes"] for c in cps)]
    errs = [e for e in validator_errors if e.startswith(("ungrounded", "unbacked", "hidden_reference", "reference_policy"))]
    terminal = (rec.get("trace") or {}).get("terminal_state"); rate = len(good) / len(ag) if ag else None
    fails = [x for x in (["critical_error:" + e for e in errs] + (["always_on_below_90"] if rate is not None and rate < .9 else []))]
    res = "FAIL" if fails else "UNDETERMINED" if unscored else "PASS"
    g = lambda st: sorted(s for s, x in w.items() if x["status"] == st)
    return {"version": VERSION, "trace_id": tr["trace_id"], "scored": "reference agent", "applicable": sorted(s for s, x in w.items() if x["status"] != "n/a"), "planned": sorted(s for s, x in w.items() if x["planned"]),
            "witnessed": g("witnessed"), "not_witnessed": g("not_witnessed"), "n/a": g("n/a"), "checkpoints": cps, "always_on_code_pass_rate": rate,
            "critical_witnessed": crit, "critical_unscored": unscored, "critical_errors": errs, "terminal_state": terminal,
            "sandbox_end_state_check": "not checked: no executable end-state oracle exists", "call_result": res, "reasons": fails or ([f"critical checkpoints without a qualified item: {unscored}"] if unscored else [])}
