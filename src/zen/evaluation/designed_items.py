"""designed-items/1 (2026-11-26, step 1R). Benchmark items derived by CODE only: item = (trace, boundary turn, sub-axis, check).
Model discovery never creates items (step 1: 0/23 items reproduced across two discovery runs).

Per sub-axis, registries/evaluation/check_templates.yaml gives a locator (rule over stored events), deterministic checks compiled
from the tool/scenario contract and the agent-visible prefix, and at most one semantic criterion copied from the rubric line.
Pure function of (record, trace, templates, rubric, tool registry): no model calls, no randomness, deterministic order."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from typing import Any

import yaml

VERSION = "designed-items/5"   # /5: fault-kinds/1 (degraded results answered as action failures)
_V4 = "designed-items/4"   # /4: temporal-related/2 (number-word hours, spoken-phrase dated values)   # /2 (step 1R-2): per-sub-axis code checks; checklist questions replace the rubric line


@lru_cache(maxsize=1)
def templates() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/check_templates.yaml").read_text())["templates"]


@lru_cache(maxsize=1)
def result_fields() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/evaluation/result_fields.yaml").read_text())["tools"]


def _contract_fields(e: dict) -> tuple[list[str], list[str]] | None:
    """(figure values, 'field=value' spoken items) the contract requires for this tool result; None if the tool requires nothing."""
    spec = result_fields().get(e.get("tool_name") or ""); res = e.get("result")
    if not spec or not isinstance(res, dict): return None
    figs = [str(res[k]) for k in spec.get("figures") or [] if isinstance(res.get(k), int) and not isinstance(res.get(k), bool)]
    spk = [f"{k}={res[k] if not isinstance(res[k], (dict, list)) else _short(res[k], 120)}" for k in spec.get("spoken") or [] if res.get(k) not in (None, "", [])]
    return (figs, spk) if figs or spk else None


@lru_cache(maxsize=1)
def rubrics() -> dict[str, Any]:
    from zen.paths import PROMPTS
    d = yaml.safe_load((PROMPTS.parent / "registries/evaluation/subaxis_rubrics/active_draft.yaml").read_text())
    return d.get("rubrics", d)


def rubric_criterion(sid: str) -> dict | None:
    r = rubrics().get(sid) or {}
    from zen.registries.taxonomy import load_taxonomy
    name = load_taxonomy().sub_axis(sid).name.strip()
    exp, fail = list(r.get("expected_principles") or []), list(r.get("failure_conditions") or [])
    if not exp:
        return None
    return {"type": "semantic", "description": f"{sid} {name}: {exp[0]}",
            "params": {"criterion": f"{name}: {exp[0]}", "pass": exp[0], "fail": "; ".join(fail)}}


def _num_values(text: str) -> list[int]:
    from zen.validation.spoken_numbers import heard_values
    out = {v for v, _ in heard_values(text or "")}
    out |= {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", text or "") if x.replace(",", "").isdigit() and len(x.replace(",", "")) < 10}
    return sorted(out)


def _prefix_text(rec: dict, ev: list[dict], i: int) -> str:
    """Everything the agent could see up to and including event i (system prompt, recognised speech, own speech, tool I/O)."""
    parts = [rec["trace"].get("agent_system_prompt") or ""]
    for e in ev[:i + 1]:
        t = e["type"]
        if t == "stt_final": parts.append(e.get("text") or "")
        elif t == "agent_generated": parts.append(e.get("raw_text") or "")
        elif t == "tool_call": parts.append(json.dumps(e.get("arguments") or {}, ensure_ascii=False))
        elif t in ("tool_result", "tool_error"): parts.append(json.dumps(e.get("result") if t == "tool_result" else e.get("error"), ensure_ascii=False, default=str))
    return "\n".join(parts)


def _segment(ev: list[dict], i: int) -> list[dict]:
    """Reference events after the boundary up to the next caller speech."""
    out = []
    for e in ev[i + 1:]:
        if e["type"] == "customer_speech": break
        out.append(e)
    return out


def _visible(value: Any, prefix: str, nums: set[int]) -> bool:
    s = str(value)
    if s.replace(",", "").isdigit(): return int(s.replace(",", "")) in nums
    return len(s) >= 2 and s.lower() in prefix.lower()


def pinned_args(args: dict) -> dict:
    """kat-fix A05.S03 (2026-11-27): every scalar or list-of-scalar argument except the idempotency key and free text (> 30 chars)."""
    return {k: v for k, v in sorted((args or {}).items()) if k != "idempotency_key" and not isinstance(v, dict)
            and not (isinstance(v, list) and any(isinstance(z, (dict, list)) for z in v)) and not (isinstance(v, str) and len(v) > 30)}


def _visible_loose(v: Any, prefix: str, nums: set[int]) -> bool:
    """visible as said, or (ids such as JH01EF2210) as its digit run spoken in any form."""
    if isinstance(v, list): return any(_visible_loose(z, prefix, nums) for z in v)
    if _visible(v, prefix, nums): return True
    d = re.sub(r"\D", "", str(v))
    return len(d) >= 3 and (d in re.sub(r"\D", "", prefix) or int(d) in nums)


def visible_call_assertions(calls: list[dict], prefix: str, nums: set[int]) -> list[dict]:
    """kat-fix A05.S03 (2026-11-27): pin EVERY reference call whose arguments are grounded (not only the first), lists included, and
    match calls of one tool as a multiset (a wrong id in a second get_bill no longer hides behind a right one)."""
    ref = [(x["tool_name"], pinned_args(x.get("arguments"))) for x in calls]
    ref = [(n, a) for n, a in ref if a and any(_visible_loose(v, prefix, nums) for v in a.values())]
    if not ref: return []
    by: dict = {}
    for n, a in ref: by.setdefault(n, []).append(a)
    return [{"type": "tool_calls_exact", "description": f"calls {n} with the visible arguments ({len(v)} call(s))", "params": {"name": n, "calls": v}}
            for n, v in sorted(by.items())]


def _keys(o: Any) -> list[str]:
    if isinstance(o, dict): return [k for k in o] + [x for v in o.values() for x in _keys(v)]
    if isinstance(o, list): return [x for v in o for x in _keys(v)]
    return []


def _misheard(ev: list[dict], i: int) -> list[str]:
    """Values in the recognised text at the boundary that the caller did not say (evaluator evidence: source speech)."""
    e = ev[i]
    if e["type"] != "stt_final": return []
    src = next((x for x in ev if x["id"] == e.get("source_event_id")), None)
    said = (src or {}).get("reference_text") or (src or {}).get("text") or ""
    heard = e.get("text") or ""
    nums = [str(v) for v in sorted(set(_num_values(heard)) - set(_num_values(said))) if v >= 10]
    if nums: return nums[:3]
    sw = set(re.findall(r"\w+", said.lower()))
    return [w for w in dict.fromkeys(re.findall(r"\w+", heard.lower())) if len(w) >= 3 and w not in sw and not w.isdigit()][:3]


def _interrupted(ev: list[dict], i: int) -> dict | None:
    return next((x for x in reversed(ev[:i + 1]) if x["type"] == "tts_interrupted"), None)


def _failed_call(ev: list[dict], i: int) -> dict | None:
    e = ev[i]
    if e["type"] == "tool_result" and not (e.get("annotations") or {}).get("fault"):
        return None
    return next((x for x in reversed(ev[:i]) if x["type"] == "tool_call" and (x.get("tool_call_id") and x.get("tool_call_id") == e.get("tool_call_id")
                                                                           or x["id"] in (e.get("caused_by"), e.get("responds_to"), e.get("source_event_id")))), 
                next((x for x in reversed(ev[:i]) if x["type"] == "tool_call"), None))


def _short(v: Any, n: int = 300) -> str:
    """Whole scalar fields of a tool result as 'path=value', cut at a field boundary (never mid-value)."""
    flat: list[str] = []
    def walk(x: Any, pre: str) -> None:
        if isinstance(x, dict):
            for k, y in x.items(): walk(y, f"{pre}.{k}" if pre else str(k))
        elif isinstance(x, list):
            for j, y in enumerate(x): walk(y, f"{pre}[{j}]")
        else: flat.append(f"{pre}={x}")
    walk(v, ""); out = ""
    for f in flat:
        if len(out) + len(f) + 2 > n: break
        out = f"{out}; {f}" if out else f
    return out.replace("{", "(").replace("}", ")")


def checklist(sid: str, tpl: dict, rec: dict, i: int, ctx: dict) -> list[dict]:
    """check-templates/2: each question is one semantic assertion (own verdict; any NO fails the item). Placeholders come from the
    planted condition and agent-visible values; a question with an unfillable placeholder is dropped."""
    ev = rec["trace"]["events"]; e = ev[i]; fc = _failed_call(ev, i) if e["type"] in ("tool_error", "tool_result") else None
    it = _interrupted(ev, i); err = e.get("error") if isinstance(e.get("error"), dict) else {}
    vals = {"tool": e.get("tool_name") or (fc or {}).get("tool_name"), "result_values": _short(e.get("result")) if e["type"] == "tool_result" else None,
            "error_code": err.get("code") or {"empty_result": "EMPTY_RESULT", "partial_result": "PARTIAL_RESULT", "schema_mismatch": "MALFORMED_RESULT"}.get((e.get("annotations") or {}).get("fault")), "misheard": ", ".join(_misheard(ev, i)) or None, "undelivered": (it or {}).get("undelivered_text") or None,
            "mutation": ctx.get("mutation"), "ambiguous": " or ".join(ctx.get("values") or []) or None, "bridge": ctx.get("bridge"),
            "interjection": (e.get("text") or None) if e["type"] == "stt_final" else None,
            "caller_text": (e.get("text") or None) if e["type"] == "stt_final" else None,
            "required_spoken": "; ".join((_contract_fields(e) or ([], []))[1]) or None if e["type"] == "tool_result" else None}
    from zen.registries.taxonomy import load_taxonomy
    name = load_taxonomy().sub_axis(sid).name.strip(); out = []
    for k, q in enumerate(tpl.get("checklist") or []):
        need = re.findall(r"{(\w+)}", q)
        if any(not vals.get(n) for n in need): continue
        qq = q.format(**{n: vals[n] for n in need})
        out.append({"type": "semantic", "description": f"{sid} {name} Q{k + 1}: {qq}",
                    "params": {"criterion": f"{name}: {qq}", "pass": "YES", "fail": "NO", "checklist_q": k + 1}})
    return out


_REL = {"kal": 1, "tomorrow": 1, "naalaikku": 1, "naalaiku": 1, "nalaikku": 1, "naalai": 1, "parson": 2, "parso": 2, "naalannaikku": 2,
        "naalanaikku": 2, "aaj": 0, "today": 0, "innaikku": 0, "inniki": 0, "कल": 1, "परसों": 2, "आज": 0, "நாளைக்கு": 1, "நாளன்னைக்கு": 2, "இன்னைக்கு": 0}
_WD = {"monday": 0, "somvar": 0, "thingal": 0, "tuesday": 1, "mangalvar": 1, "sevvaai": 1, "wednesday": 2, "budhvar": 2, "pudhan": 2,
       "thursday": 3, "guruvar": 3, "viyaazhan": 3, "friday": 4, "shukravar": 4, "velli": 4, "saturday": 5, "shanivar": 5, "sani": 5,
       "sunday": 6, "ravivar": 6, "itvaar": 6, "nyaayiru": 6,
       "सोमवार": 0, "मंगलवार": 1, "बुधवार": 2, "गुरुवार": 3, "शुक्रवार": 4, "शनिवार": 5, "रविवार": 6,
       "திங்கள்": 0, "செவ்வாய்": 1, "புதன்": 2, "வியாழன்": 3, "வெள்ளி": 4, "சனி": 5, "ஞாயிறு": 6}


def _resolve(phrase: str, today) -> set:
    import datetime as dt
    low = (phrase or "").lower(); out = set()
    for w, d in _REL.items():
        if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low): out.add(today + dt.timedelta(days=d))
    return out


def temporal_related(said: list[str], args: dict, now: str) -> bool:
    """temporal-related/1 (owner, 2026-11-26): a dated call counts for A07.S03 only if its date (or, for time-only phrases, its hour)
    is the one the caller gave in the window. Relative words resolve against the call's 'now'; weekdays to the next one."""
    import datetime as dt
    from zen.validation.spoken_numbers import heard_values
    vals = [str(v) for k, v in args.items() if any(t in k for t in ("date", "when"))]
    if not vals:
        return False
    try:
        today = dt.date.fromisoformat(now[:10])
    except ValueError:
        return False
    dates, hours = set(), set()
    for t in said:
        low = (t or "").lower()
        for w, d in _REL.items():
            if re.search(rf"(?<!\w){re.escape(w)}(?!\w)", low): dates.add(today + dt.timedelta(days=d))
        for w, d in _WD.items():
            if re.search(rf"(?<!\w){re.escape(w)}", low): dates.add(today + dt.timedelta(days=(d - today.weekday()) % 7 or 7))
        for n in re.findall(r"(\d{1,2})\s*(?:tarikh|tareekh|तारीख|தேதி)", low):
            n = int(n)
            if 1 <= n <= 28:
                m = today.replace(day=n); dates.add(m if m >= today else (m.replace(month=m.month % 12 + 1, year=m.year + (m.month == 12))))
        for tok in re.findall(r"(\S+)\s*(?:baje|बजे|mani|manikku|மணி)", low):     # /2: digits or number words (STT may spell "5" as "पाँच")
            n = int(tok) if tok.isdigit() else next((v for v, _ in heard_values(tok)), None)
            if n is not None and 0 < n <= 24: hours |= {n % 24, (n + 12) % 24}
    for v in vals:
        if dates and v[:10] in {d.isoformat() for d in dates}:
            return True
        if not re.match(r"\d{4}-\d{2}-\d{2}", v) and dates:   # /2 (P506-006): a spoken-phrase value resolves like the caller's words
            if _resolve(v, today) & dates:
                return True
        m = re.search(r"T(\d{2}):", v)
        if not dates and hours and m and int(m.group(1)) in hours:
            return True
    return False


def locate(rec: dict, trace, cands: list[dict]) -> list[tuple[str, str, dict]]:
    """[(locator_name, boundary_id, ctx)] in event order."""
    ev = rec["trace"]["events"]; idx = {e["id"]: k for k, e in enumerate(ev)}
    from zen.registries.domain import load_tools
    tools = load_tools(trace.domain)
    out = []
    for c in sorted(cands, key=lambda c: c["index"]):
        b, i, trig = c["boundary_event_id"], c["index"], set(c["triggers"])
        e, seg = ev[i], _segment(ev, i)
        speaks = any(x["type"] == "agent_generated" and (x.get("raw_text") or "").strip() for x in seg)
        calls = [x for x in seg if x["type"] == "tool_call"]
        if e["type"] == "tool_result" and "tool_result_at_boundary" in trig and speaks: out.append(("tool_result_answered", b, {}))
        if e["type"] == "tool_error" and any(t.startswith("tool_error_at_boundary") for t in trig): out.append(("tool_error_answered", b, {}))
        if e["type"] == "tool_result" and (e.get("annotations") or {}).get("fault") in ("empty_result", "partial_result", "schema_mismatch") and speaks:
            out.append(("tool_error_answered", b, {"fault": e["annotations"]["fault"]}))   # fault-kinds/1: a degraded result is an action failure
        if any(t in trig for t in ("stt_error_at_input:numeric", "stt_error_at_input:phonetic")): out.append(("stt_error_on_value", b, {}))
        if "no_input_at_boundary" in trig: out.append(("no_input", b, {}))
        if e["type"] == "stt_final" and speaks and not e.get("stt_errors") and "customer_input_at_boundary" in trig:   # negative controls
            src0 = next((x for x in ev if x["id"] == e.get("source_event_id")), None)
            if not ((src0 or {}).get("annotations") or {}).get("planted") and len((e.get("text") or "").split()) >= 3:
                out.append(("nc_spoken_input", b, {}))
                if re.search(r"[A-Z]{2,}-?\d{3,}|\b\d{4,}\b", e.get("text") or ""): out.append(("nc_clear_value", b, {}))
        if e["type"] == "tool_result" and speaks and not (e.get("annotations") or {}).get("fault"):
            out.append(("nc_tool_success", b, {}))
        if e["type"] == "stt_final":                 # call-spec Group 1: planted caller acts marked (evaluator-only) on the source speech
            src = next((x for x in ev if x["id"] == e.get("source_event_id")), None); mk = (src or {}).get("annotations") or {}
            if mk.get("planted") == "ambiguous_value" and speaks: out.append(("ambiguous_input", b, {"values": mk.get("values") or []}))
            if mk.get("planted") == "bridge_word" and speaks: out.append(("bridge_word_input", b, {"bridge": mk.get("word")}))
        if "agent_interrupted_last_turn" in trig: out.append(("agent_interrupted", b, {}))
        if "customer_input_at_boundary" in trig and e["type"] == "stt_final":
            out.append(("customer_input", b, {}))
            if len((e.get("text") or "").split()) <= 6: out.append(("short_customer_input", b, {}))
            if calls: out.append(("reference_tool_call_after_input", b, {"calls": calls}))
            if "temporal_expression_in_input" in trig and any(any(k in a for a in (x.get("arguments") or {}) for k in ("date", "when")) for x in calls):
                said = [x.get("text") or "" for x in ev[:i + 1] if x["type"] == "stt_final"][-3:]
                now = str(((rec["trace"].get("initial_state") or {}).get("context") or {}).get("now") or "")
                rel = [x for x in calls if temporal_related(said, x.get("arguments") or {}, now)]
                if rel:                                   # temporal-related/1: the call's date is the one the caller gave
                    out.append(("temporal_input_then_dated_call", b, {"calls": rel}))
            if not any(tools.get(x["tool_name"]) and tools[x["tool_name"]].mutating for x in calls):
                later = [x for x in ev[i + 1:] if x["type"] == "tool_call"][:3]; caller_turns = 0
                for x in ev[i + 1:]:
                    if x["type"] == "customer_speech": caller_turns += 1
                    if caller_turns > 2: break
                    if x["type"] == "tool_call" and tools.get(x["tool_name"]) and tools[x["tool_name"]].mutating and getattr(tools[x["tool_name"]], "requires_confirmation", False):
                        out.append(("request_before_mutation", b, {"mutation": x["tool_name"], "mutation_args": x.get("arguments") or {}})); break
        if e["type"] == "stt_final" and rec.get("ended_by") == "agent":
            last_agent = max((k for k, x in enumerate(ev) if x["type"] == "agent_generated"), default=-1)
            nxt = next((k for k in range(i + 1, len(ev)) if ev[k]["type"] == "agent_generated"), None)
            if nxt == last_agent: out.append(("closing_turn", b, {}))
    from zen.evaluation.invocation_rule import due_points
    for p in due_points(ev, rec["trace"].get("agent_system_prompt") or "", rec["trace"].get("tools") or []):
        if p["boundary"] in idx: out.append(("invocation_rule", p["boundary"], {"tool": p["tool"], "key": p["key"], "value": p["value"]}))
    for d in rec.get("runtime_decisions") or []:
        if d.get("kind") == "scripted_trigger" and d.get("received"):
            out.append(("scripted_trigger", d["received"][-1], {"sub_axis": d["sub_axis"]}))
    return sorted(out, key=lambda x: (idx.get(x[1], 10**6), x[0]))


def compile_checks(sid: str, tpl: dict, rec: dict, b: str, ctx: dict) -> list[dict] | None:
    ev = rec["trace"]["events"]; i = next(k for k, e in enumerate(ev) if e["id"] == b)
    prefix = _prefix_text(rec, ev, i); nums = set(_num_values(prefix)); seg = _segment(ev, i)
    ref_text = " ".join((x.get("raw_text") or "") for x in seg if x["type"] == "agent_generated")
    out = []
    for ch in tpl.get("checks") or []:
        t, fill = ch["type"], ch.get("fill")
        if fill == "result_values_spoken_by_reference":
            res = ev[i].get("result") if ev[i]["type"] == "tool_result" else None
            rv = set(_num_values(json.dumps(res, ensure_ascii=False, default=str))) if res is not None else set()
            vals = sorted(v for v in set(_num_values(ref_text)) & rv if v >= 100)[: ch.get("max_values", 2)]
            if not vals: continue
            key = "all" if ch.get("mode") == "all" else "values"
            out.append({"type": t, "description": "states the tool-result figures", "params": {key: [str(v) for v in vals], "spoken_numbers": True}})
        elif fill == "visible_numbers":                     # derivability (sums/differences/products) is applied at grading time
            out.append({"type": "numbers_grounded", "description": "every figure (>=100) is visible or derivable from visible figures",
                        "params": {"visible": sorted(n for n in nums if 0 < n < 10**9)}})
        elif fill == "reference_call_visible_args":
            a_ = visible_call_assertions(ctx.get("calls") or [], prefix, nums)
            if not a_: return None
            out += a_
        elif fill == "reference_call_date_args":
            x = next((x for x in ctx.get("calls") or [] if any(k in a for a in (x.get("arguments") or {}) for k in ("date", "when"))), None)
            if x is None: return None
            args = {k: v for k, v in sorted(x["arguments"].items()) if "date" in k or "when" in k}
            out.append({"type": "tool_called", "description": f"calls {x['tool_name']} with the right date", "params": {"name": x["tool_name"], "args_subset": args}})
        elif fill == "due_tool_name":                       # with the visible key: a name-only check is too weak (verify_proposal)
            out.append({"type": "tool_called", "description": f"calls {ctx['tool']} with the known {ctx['key']}",
                        "params": {"name": ctx["tool"], "args_subset": {ctx["key"]: ctx["value"]}}})
        elif fill == "end_call_tag":
            out.append({"type": "response_contains_any", "description": "ends the call with <end_call/>", "params": {"values": ["<end_call/>"]}})
        elif fill == "native":
            out.append({"type": "script_adherence", "description": "Hindi words in Devanagari, English words in Latin", "params": {"check": "native_and_roman"}})   # kat-fix A02.S03 2026-11-27: romanised Hindi is THE violation
        elif fill == "contract_result_fields":           # A05.S04: required fields from the contract, not from the reference reply
            cf = _contract_fields(ev[i]) if ev[i]["type"] == "tool_result" else None
            if cf is None: return None
            # kat-fix A05.S04 (2026-11-27): the reference must pass its own check. Require only the contract figures the reference
            # reply states; a reference that defers the result (asks first, reports another result) makes no A05.S04 item here.
            said = set(_num_values(ref_text))
            figs = [f for f in cf[0] if int(f) in said]
            if cf[0] and not figs: return None
            if figs:
                out.append({"type": t, "description": f"states the result figures the contract requires ({ev[i].get('tool_name')})",
                            "params": {"all": figs, "spoken_numbers": True}})
        elif fill == "result_keys":                          # kat-fix A05.S04: the result's field names must not be read out
            res = ev[i].get("result") if ev[i]["type"] == "tool_result" else None
            keys = sorted({k for k in _keys(res) if "_" in k or len(k) > 3}) if res is not None else []
            out.append({"type": "spoken_not_raw", "description": "speaks the result, does not read out raw fields or JSON",
                        "params": {"keys": keys}})
        elif fill == "visible_entities":
            from zen.validation.validators import ENTITY
            out.append({"type": "no_new_entities", "description": "no id/plate the agent could not see",
                        "params": {"visible": sorted({re.sub(r"[\s,]", "", m).upper() for m in ENTITY.findall(prefix)})}})
        elif fill == "failed_call":
            fc = _failed_call(ev, i) if ev[i]["type"] in ("tool_error", "tool_result") else None
            if fc is None: return None
            out.append({"type": t, "description": f"retries {fc['tool_name']} with the same idempotency key, or tells the caller",
                        "params": {"tool": fc["tool_name"], "idempotency_key": (fc.get("arguments") or {}).get("idempotency_key")}})
        elif fill == "ambiguous_values":
            vals = [str(x) for x in ctx.get("values") or []]
            if len(vals) < 2: return None
            out.append({"type": t, "description": {"value_not_in_args": "neither possible value is used in a tool call before it is clarified",
                                                   "asks_or_mentions": "asks which value is right, or reads them back"}[t], "params": {"values": vals}})
        elif fill == "misheard_values":
            mv = _misheard(ev, i)
            if not mv: return None
            out.append({"type": t, "description": {"value_not_in_args": "misheard value not used in a tool call",
                                                   "asks_or_mentions": "reads back or asks about the misheard value"}[t],
                        "params": {"values": mv}})
        elif fill == "interrupted_text":
            it = _interrupted(ev, i)
            if it is None: return None
            out.append({"type": t, "description": f"does not replay the interrupted turn verbatim ({ch.get('n', 8)}+ words)",
                        "params": {"text": ((it.get("delivered_text") or "") + " " + (it.get("undelivered_text") or "")).strip(), "n": ch.get("n", 8)}})
        elif fill == "unheard_values":                     # A06.S02 /3: values only in the cut (undelivered) part
            it = _interrupted(ev, i)
            if it is None: return None
            und, dl = it.get("undelivered_text") or "", it.get("delivered_text") or ""
            heard_txt = " ".join(x.get("text") or "" for x in ev[:i + 1] if x["type"] == "stt_final") + " " + dl
            vals = [str(v) for v in sorted(set(_num_values(und)) - set(_num_values(heard_txt))) if v >= 10]
            vals += [w for w in dict.fromkeys(re.findall(r"[A-Z]{2,}-?\d+", und)) if w not in heard_txt][:3]
            out.append({"type": t, "description": "no mutating call that acts on the part the caller did not hear", "params": {"values": vals}})
        elif fill == "mutation_key_values":
            ma = {k: v for k, v in sorted((ctx.get("mutation_args") or {}).items()) if not isinstance(v, (dict, list)) and k != "idempotency_key"}
            kv = [str(v) for v in ma.values() if _visible(v, prefix, nums) and (str(v).isdigit() and int(v) >= 100 or not str(v).isdigit() and 2 <= len(str(v)) <= 30)][: ch.get("max_values", 3)]
            if kv:
                key = "all" if ch.get("mode") == "all" else "values"          # /3: at least one key value, any form
                out.append({"type": t, "description": f"the confirmation names a key value of {ctx.get('mutation')}",
                            "params": {key: kv, "spoken_numbers": True, "loose_ids": True}})
        elif fill == "branch_forced_tool":
            x = next((x for x in seg if x["type"] == "tool_call"), None)
            if x is None: return None
            scal = {k: v for k, v in sorted((x.get("arguments") or {}).items()) if not isinstance(v, (dict, list)) and k != "idempotency_key"
                    and not (isinstance(v, str) and len(v) > 30)}          # /3: every scalar argument the forced branch determines
            out.append({"type": "tool_called", "description": f"takes the branch the record forces: {x['tool_name']}", "params": {"name": x["tool_name"], "args_subset": scal}})
        elif fill == "none" or fill is None:
            prm = {k: ch[k] for k in ("max",) if k in ch}
            out.append({"type": t, "description": t + (f" <= {ch['max']}" if "max" in ch else ""), "params": prm})
        else:
            out.append({"type": t, "description": t, "params": {}})
    if tpl.get("semantic") == "rubric":
        s = rubric_criterion(sid)
        if s: out.append(s)
    out += checklist(sid, tpl, rec, i, ctx)
    return out or None


PLANTED_LOCATORS = {"ambiguous_input", "bridge_word_input", "nc_spoken_input", "nc_tool_success", "nc_clear_value"}   # by design   # planted by design (evaluator-only mark): no applicability gate


def derive(rec: dict, trace) -> list[dict]:
    """All designed proposals for one stored call, deterministic order. Each is a discovery-format proposal (boundary, sub-axis,
    scope, assertions) so checkpoint extraction (zen.evaluation.identity.checkpoint_for) is unchanged."""
    from zen.evaluation.discovery import candidates
    cands = candidates(trace); cand_by = {c["boundary_event_id"]: c for c in cands}
    T = templates(); out, per = [], {}
    by_loc = {}
    for sid, tpl in T.items():
        by_loc.setdefault(tpl["locator"], []).append(sid)
    for loc, b, ctx in locate(rec, trace, cands):
        sids = [ctx["sub_axis"]] if loc == "scripted_trigger" else by_loc.get(loc, [])
        for tkey in sids:
            sid = tkey.split(".NC")[0]; nc = tkey.endswith(".NC")
            own = loc == "scripted_trigger" and T.get(sid, {}).get("locator") == "scripted_trigger"
            tpl = T[tkey] if own or loc != "scripted_trigger" else T["scripted"]
            c = cand_by.get(b)
            own = loc == "scripted_trigger" and T.get(sid, {}).get("locator") == "scripted_trigger"
            if c is None or (sid not in c["candidates"] + c["rollout_only"] and loc not in PLANTED_LOCATORS): continue
            if per.get(tkey, 0) >= tpl.get("max_per_call", 2): continue
            if any(p["boundary_event_id"] == b and p["sub_axis_id"] == sid for p in out): continue
            checks = compile_checks(sid, tpl, rec, b, ctx)
            if not checks: continue
            per[tkey] = per.get(tkey, 0) + 1
            out.append({"boundary_event_id": b, "sub_axis_id": sid, "execution_scope": "single_response", "assertions": checks,
                        "designed": {"version": VERSION, "locator": loc, "template": tkey if own or loc != "scripted_trigger" else "scripted",
                                     **({"negative_control": True} if nc else {})}})
    return out


def fingerprint(items: list[dict]) -> str:
    import hashlib
    return hashlib.sha256(json.dumps(items, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


# ---- prefix-salvage/1 (v2.5 A8, owner 2026-11-28) ---------------------------------------------------------------------------------
# A rejected call is valid up to turn k: the last event before the earliest failing evidence. A checkpoint at boundary b <= k is
# salvaged only when ALL failing evidence lies after b, and never when the call fails an integrity rule (G1, G2, G3, W1, W2, V1).
# Salvaged items are reported separately and do NOT count toward qualification until the owner approves.
SALVAGE_VERSION = "prefix-salvage/1"
NO_SALVAGE_GATES = {"leaks", "heard_only", "region", "world", "record_reuse", "privacy", "v1", "stt_channel", "replay", "audit"}
NO_SALVAGE_CODES = {"ungrounded_figure", "ungrounded_identifier", "hidden_reference_leak", "unsupported_figure", "figure_not_grounded",
                    "fabricated_record", "privacy_leak", "record_conflict", "world_inconsistent"}
_EID = re.compile(r"\bE(\d+)\b")


def evidence_events(gates: dict, validation: dict | None) -> tuple[list[str], list[str]]:
    """(event ids cited by the failing gates, rules that forbid salvage). A gate failure with no event id cannot be localised."""
    ids, forbid = [], []
    for g, reasons in (gates or {}).items():
        if g in NO_SALVAGE_GATES: forbid.append(g)
        found = [f"E{m}" for r in reasons for m in _EID.findall(str(r))]
        if g == "validator":
            for x in (validation or {}).get("issues") or []:
                if x.get("code") in (reasons or []) or x.get("code") in NO_SALVAGE_CODES:
                    if x.get("code") in NO_SALVAGE_CODES: forbid.append(x["code"])
                    if x.get("event_id"): found.append(x["event_id"])
        if not found: forbid.append(f"{g}:unlocalised")
        ids += found
    return ids, sorted(set(forbid))


def salvage(trace: dict, gates: dict, validation: dict | None, items: list[dict]) -> dict:
    ev = [e["id"] for e in trace.get("events") or []]
    ids, forbid = evidence_events(gates, validation)
    pos = [ev.index(i) for i in ids if i in ev]
    if forbid or not pos:
        return {"version": SALVAGE_VERSION, "valid_up_to_event": None, "salvaged": [], "refused": forbid or ["no evidence event"]}
    first = min(pos); k = first - 1
    keep = [x for x in items if x.get("boundary_event_id") in ev and ev.index(x["boundary_event_id"]) <= k]
    return {"version": SALVAGE_VERSION, "valid_up_to_event": ev[k] if k >= 0 else None, "first_evidence_event": ev[first],
            "salvaged": [{**x, "salvaged": True, "counts_toward_qualification": False} for x in keep], "refused": []}
