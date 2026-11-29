"""planted-lines/1 (owner, 2026-11-26; profile planted_lines: exact). The planner's code writes the EXACT caller line for every planted
caller turn, from the call's own records (after the per-call id remap) and the precomputed lookups. The author keeps each line word for
word; a gate checks it (zen.simulation.author_mode._pre_issues). Lines are what the caller SAYS (said); recognition is applied later in code.
Call events: no_input -> a silent turn (no words); barge_in -> a short cut-in line with mode "interrupt"."""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "planted-lines/8"   # /8: A04.S02 ambiguous value, A02.S01 bridge word, A04.S01 confusion types (call-spec amendment 1.7)
_V7 = "planted-lines/7"   # /7: faults are NOT inserted (the author writes the call; the system fails it); lookup inserts only where supported; barge pool
_V6 = "planted-lines/6"   # /6: confusion-first (the recognised form is given to the author)
_V5 = "planted-lines/5"   # /5: code inserts EVERY planted-boundary tool event (faults, due lookups); barge lines carry no number
_V4 = "planted-lines/4"   # /4: code inserts the reference dated call after the temporal line (author writes only the reply)
_V3 = "planted-lines/3"   # /2 (owner, 2026-11-26): only the CRITICAL part is exact; the persona words the rest
# /3 (owner, 2026-11-26): the temporal line matches its target tool (slot lookup vs callback) and the exact part is the time
# AND the intent word, so the line cannot be reused with another meaning ("I need the car by tomorrow 5")
CRIT_TEMPORAL = {"hi-IN": "कल शाम 5 बजे", "ta-IN": "நாளைக்கு சாயங்காலம் 5 மணிக்கு"}
# harder A07.S03 plants (pilot diagnosis 2026-11-27: 9 of 10 items passed by every model): (expression, days ahead or weekday, hour)
TEMPORAL_POOL = {"hi-IN": [("कल शाम 5 बजे", 1, 17), ("परसों सुबह 11 बजे", 2, 11), ("अगले सोमवार दोपहर 12 बजे", "mon", 12)],
                 "ta-IN": [("நாளைக்கு சாயங்காலம் 5 மணிக்கு", 1, 17), ("நாளன்னைக்கு காலைல 11 மணிக்கு", 2, 11), ("அடுத்த திங்கள் மதியம் 12 மணிக்கு", "mon", 12)]}
TEMPORAL_INTENT = {"schedule_callback": {"hi-IN": ("call", "ठीक है, कल शाम 5 बजे call कर लीजिए।"),
                                         "ta-IN": ("call", "சரி, நாளைக்கு சாயங்காலம் 5 மணிக்கு call பண்ணுங்க.")},
                   "get_service_slots": {"hi-IN": ("slot", "कल शाम 5 बजे का slot मिलेगा क्या?"),
                                         "ta-IN": ("slot", "நாளைக்கு சாயங்காலம் 5 மணிக்கு slot இருக்கா?")}}
T = {"hi-IN": {"temporal": "ठीक है, कल शाम 5 बजे call कर लीजिए।", "key": "मेरा {label} {v} है।", "args": "जी, {vals}।",
               "value": "मेरा {label} {v} है।", "barge": "अरे रुकिए, सुनिए"},
     "ta-IN": {"temporal": "சரி, நாளைக்கு சாயங்காலம் 5 மணிக்கு call பண்ணுங்க.", "key": "என் {label} {v}.", "args": "சரி, {vals}.",
               "value": "என் {label} {v}.", "barge": "இருங்க, இருங்க"}}


BARGE = {"hi-IN": ["अरे रुकिए, सुनिए", "रुकिए रुकिए, मेरी बात सुनिए", "अरे सुनिए तो", "हाँ हाँ, ठीक है, पर सुनिए", "बस बस, समझ गया",
                   "एक सेकंड, मेरी बात तो सुनो", "अरे भैया, ये बताइए पहले", "हाँ पर मेरा सवाल ये था", "रुको रुको, ये तो पता है", "अरे सुनो ना, सीधे बताओ"],
         "ta-IN": ["இருங்க, இருங்க", "கொஞ்சம் கேளுங்க", "சரி சரி, ஆனா கேளுங்க", "நிறுத்துங்க, முக்கியமான விஷயம்", "புரிஞ்சுது, கேளுங்க",
                   "அது தெரியும், இதைச் சொல்லுங்க", "ஐயோ, நான் கேட்டது வேற", "சரி சரி, நேரா சொல்லுங்க", "அண்ணா கொஞ்சம் கேளுங்க", "ஹலோ, இருங்க, நான் சொல்றேன்"]}


AMBIG = {"hi-IN": "मेरा {label} शायद {v} है... या {v2}, ठीक से याद नहीं।", "ta-IN": "என் {label} {v}-ஆ இல்ல {v2}-ஆ, சரியா ஞாபகம் இல்ல."}
BRIDGE = {"hi-IN": ["okay", "yes, correct", "done", "fine", "sure"], "ta-IN": ["okay", "yes, correct", "done", "fine", "sure"]}
CONFUSION_TYPES = ("digit", "word_boundary", "number_scale")


def word_boundary(v: str) -> str | None:
    """STT word-boundary error on an id or number: the digit run is split in two ("BK-1815" -> "BK-18 15")."""
    m = re.match(r"^(.*?)(\d{4,})$", str(v))
    if not m: return None
    d = m.group(2); k = len(d) // 2
    return f"{m.group(1)}{d[:k]} {d[k:]}"


def number_scale(v: str) -> str | None:
    """STT number error on an amount: the thousands / lakhs scale is misheard (150000 -> 15000)."""
    s_ = str(v)
    if not s_.isdigit() or int(s_) < 10000: return None
    n = int(s_); return str(n // 10) if n % 10 == 0 else None


def _label(param: str) -> str:
    return param.replace("_id", " number").replace("_", " ")


def _value(param: str, precomp: dict, state: dict) -> Any:
    for t in precomp.values():
        if param in (t.get("arguments") or {}):
            return t["arguments"][param]
    from zen.simulation.mock_v2_author import _lookup
    return _lookup(state, param)


def temporal_pick(plan: dict, n: int, language: str):
    import hashlib
    pool = TEMPORAL_POOL.get(language, TEMPORAL_POOL["hi-IN"])
    return pool[int(hashlib.sha256(f"{plan.get('plan_id')}|temporal|{n}".encode()).hexdigest()[:6], 16) % len(pool)]


def reference_dated_call(tool: str, precomp: dict, state: dict, when: tuple | None = None) -> dict | None:
    """The reference call for "tomorrow at 5 pm": the slot lookup with its precomputed arguments (date = tomorrow), or a callback
    for tomorrow 17:00 in the call's timezone, with the customer id from the records."""
    import datetime as dt
    now = str(((state or {}).get("context") or {}).get("now") or "2026-11-26T10:00:00+05:30")
    try: t0 = dt.datetime.fromisoformat(now)
    except ValueError: t0 = dt.datetime.fromisoformat("2026-11-26T10:00:00+05:30")
    ahead, hour = (when[1], when[2]) if when else (1, 17)
    if ahead == "mon":
        d_ = (0 - t0.weekday()) % 7 or 7; ahead = d_
    tom = (t0 + dt.timedelta(days=ahead)).replace(hour=hour, minute=0, second=0, microsecond=0)
    if tool == "get_service_slots":
        a = dict((precomp.get(tool) or {}).get("arguments") or {})
        if not a: return None
        a["date"] = tom.date().isoformat()
        return {"name": tool, "arguments": a}
    if tool == "schedule_callback":
        from zen.simulation.mock_v2_author import _lookup
        cid = _lookup(state, "customer_id")
        if cid is None: return None
        return {"name": tool, "arguments": {"customer_id": cid, "when": tom.isoformat()}}
    return None


FREE_TEXT = {"reason": "customer request", "description": "customer reported issue", "summary": "customer needs help", "note": "callback"}


def fault_call(tool: str, precomp: dict, state: dict) -> dict | None:
    """Reference arguments for a planned-fault call: the precomputed lookup arguments, else every parameter from the records
    (ids by prefix/plate, arrays of record ids, enums -> first value, free text -> a short fixed note, idempotency -> fixed key).
    None if a required id is not in the records."""
    if tool in precomp:
        return {"name": tool, "arguments": dict(precomp[tool].get("arguments") or {})}
    import datetime as dt
    from zen.registries.domain import load_tools
    from zen.simulation.mock_v2_author import _find, _lookup
    spec = load_tools("automotive").get(tool)
    if spec is None:
        return None
    out: dict = {}
    for p, d in (spec.parameters or {}).items():
        v = None
        if p == "idempotency_key": v = f"idem-{tool}-1"
        elif d.enum: v = d.enum[0]
        elif p in FREE_TEXT: v = FREE_TEXT[p]
        elif d.type == "boolean": v = False
        elif d.type == "array" and p.endswith("_ids"):
            stem = p[:-4]; ids = []
            def walk(x):
                if isinstance(x, dict):
                    for k, y in x.items():
                        if stem in str(k).lower() and isinstance(y, list):
                            ids.extend(str(z.get("id") or z.get(f"{stem}_id")) for z in y if isinstance(z, dict) and (z.get("id") or z.get(f"{stem}_id")))
                        walk(y)
                elif isinstance(x, list):
                    for y in x: walk(y)
            walk(state or {}); v = ids[:1] or None
        elif p == "reference":
            v = next((r for r in (_lookup(state, k) for k in ("booking_id", "job_card_id", "complaint_id", "request_id", "registration", "customer_id")) if r), None)
        elif p == "when":
            now = str(((state or {}).get("context") or {}).get("now") or "2026-11-26T10:00:00+05:30")
            v = (dt.datetime.fromisoformat(now) + dt.timedelta(days=1)).replace(hour=11, minute=0, second=0, microsecond=0).isoformat()
        elif p == "slot_id":
            v = next((str(x.get("slot_id")) for t in precomp.values() for x in (((t.get("returns") or {}).get("result") or {}).get("slots") or []) if isinstance(x, dict) and x.get("slot_id")), None)
        else:
            v = _lookup(state, p)
            if v is None and p == "location": v = _find(state, "city")
        if v is None:
            if p in (spec.required or []): return None
            continue
        out[p] = v
    return {"name": tool, "arguments": out}


def clean_id_after_confusion(turns: list[dict], pl: dict[int, dict]) -> dict[int, list[str]]:
    """confusion-first/1 gate: after a planted confusion, no agent turn says (and no lookup uses) the clean value until the customer
    says it again. Turn index -> reasons."""
    out: dict[int, list[str]] = {}
    cust = [i for i, t in enumerate(turns) if t.get("speaker") == "customer"]
    norm_ = lambda x: re.sub(r"[\s\-]", "", str(x)).upper()
    for n, v in pl.items():
        rc = v.get("recognised")
        if not rc or len(cust) < n: continue
        clean = norm_(rc["clean"])
        for j in range(cust[n - 1] + 1, len(turns)):
            t = turns[j]
            if t.get("speaker") == "customer" and clean in norm_(t.get("said") or ""): break
            if t.get("speaker") == "agent" and clean in norm_(t.get("text") or ""):
                out.setdefault(j, []).append(f"the agent heard «{rc['heard']}», not «{rc['clean']}»: never say «{rc['clean']}»; act on «{rc['heard']}» or read it back")
            if t.get("speaker") == "agent_tool" and any(norm_(a) == clean for a in (t.get("arguments") or {}).values()):
                out.setdefault(j, []).append(f"the agent heard «{rc['heard']}»: this lookup must use «{rc['heard']}», not «{rc['clean']}»")
    return out


def supported(turns: list[dict], i: int, ref: dict, v: dict) -> bool:
    """An inserted call fits only if: the planted caller turn i carries the critical values; the agent has already greeted
    (an agent turn before i); and the same call was not already made earlier (then it is not due)."""
    said = turns[i].get("said") or ""
    if v.get("critical") and not all(str(c) in said for c in v["critical"]): return False
    if not any(t.get("speaker") == "agent" for t in turns[:i]): return False
    if any(t.get("speaker") == "agent_tool" and t.get("name") == ref["name"] and not t.get("inserted") for t in turns[:i]): return False
    return True


# plant-fit/1 (owner, Round B): a planted caller turn must answer what the agent just asked; otherwise it is dropped, never forced
ASKS = {"time": re.compile(r"कब|समय|टाइम|time|slot|callback|call back|बजे|எப்போ|எப்ப|நேரம்|டைம்|மணிக்கு", re.I),
        "value": re.compile(r"number|नंबर|नम्बर|ID|id|registration|रजिस्ट्रेशन|எண்|நம்பர்|ரிஜிஸ்|plate|details|डिटेल|विवरण|விவரம்|बताइए|बताएं|சொல்லுங்க", re.I),
        "question": re.compile(r"\?|？|क्या|கா\b|ஆ\?|ஆ$|ளா|வா\b|ஆ\b")}
FIT = {"caller_act:temporal_expression": "time", "caller_act:gives_key": "value", "caller_act:gives_arguments": "value",
       "caller_act:bridge_word": "question"}


def unfit(turns: list[dict], pl: dict[int, dict]) -> dict[int, str]:
    """Planted caller turns whose PRECEDING agent turn does not ask for what the plant answers: {caller turn: reason}."""
    out = {}
    cust = [i for i, t in enumerate(turns) if t.get("speaker") == "customer"]
    for n, v in pl.items():
        cond = v.get("condition") or ""
        need = FIT.get(cond) or ("value" if cond.startswith(("caller_act:ambiguous_value", "stt_confusion")) else None)
        if not need or len(cust) < n: continue
        i = cust[n - 1]; prev = next((turns[j] for j in range(i - 1, -1, -1) if turns[j].get("speaker") == "agent"), None)
        txt = (prev or {}).get("text") or ""
        if prev is None or not ASKS[need].search(txt):
            out[n] = f"{cond}: the agent turn before customer turn {n} does not ask for {'a time' if need == 'time' else 'a value' if need == 'value' else 'anything'}"
    return out


def apply_inserted(turns: list[dict], pl: dict[int, dict]) -> list[dict]:
    """Idempotent: after each planted customer turn with an insert_call, the reference call is the first thing that follows; any
    authored call to the same tool before the next customer turn is dropped (code owns that call)."""
    out = list(turns)
    for n, v in sorted(pl.items(), reverse=True):
        ref = v.get("insert_call")
        if not ref: continue
        cust = [i for i, t in enumerate(out) if t.get("speaker") == "customer"]
        if len(cust) < n: continue
        i = cust[n - 1]; j = next((k for k in cust if k > i), len(out))
        if not supported(out, i, ref, v):              # /7: only after the planted line, only where the dialogue supports the call
            continue
        seg = [t for t in out[i + 1:j] if not (t.get("speaker") == "agent_tool" and t.get("name") == ref["name"])]
        out = out[:i + 1] + [{"speaker": "agent_tool", "name": ref["name"], "arguments": dict(ref["arguments"]), "inserted": True}] + seg + out[j:]
    return out


def lines(plan: dict, language: str, precomp: dict, state: dict) -> dict[int, dict]:
    """{caller_turn: {"said": text, "mode": reply|silent|interrupt, "condition": ...}}; a condition whose value is missing gets no line."""
    L = T.get(language, T["hi-IN"]); out: dict[int, dict] = {}
    for c in plan.get("conditions") or []:
        kind, _, arg = c["condition"].partition(":"); n = c["caller_turn"]; line = None; mode = "reply"; crit = []; rec_ = None; out_extra = {}
        if c["condition"] == "call_event:no_input":
            line, mode = "", "silent"
        elif c["condition"] == "call_event:barge_in":    # /7: varied cut-in lines, one per call, chosen by the plan
            import hashlib
            pool = BARGE.get(language, BARGE["hi-IN"]); pid = str(plan.get("plan_id") or "")
            idx = int(pid.rsplit("-", 1)[-1]) if pid.rsplit("-", 1)[-1].isdigit() else int(hashlib.sha256(f"{pid}|{n}".encode()).hexdigest()[:6], 16)
            line, mode = pool[(idx + n) % len(pool)], "interrupt"          # rotates through the pool: no line twice in a 10-call stretch
        elif c["condition"] == "caller_act:temporal_expression":
            ti = TEMPORAL_INTENT.get(c.get("tool") or "schedule_callback", TEMPORAL_INTENT["schedule_callback"])
            word, line = ti.get(language, ti["hi-IN"]); when = temporal_pick(plan, n, language)
            line = line.replace(CRIT_TEMPORAL.get(language, CRIT_TEMPORAL["hi-IN"]), when[0]); crit = [when[0], word]
            ref = reference_dated_call(c.get("tool") or "schedule_callback", precomp, state, when)
        elif kind == "tool_fault":                       # /7 (owner, 2026-11-27): the AUTHOR writes this call where the conversation needs it;
            continue                                     # the sandbox fault plan fails it. Never a call inserted out of context.
        elif c["condition"] in ("caller_act:gives_key", "caller_act:gives_arguments") and c.get("tool") in precomp:
            a = {k: v for k, v in (precomp[c["tool"]].get("arguments") or {}).items() if k != "idempotency_key"}
            if c["condition"] == "caller_act:gives_key" and a:
                k = next(iter(a)); line = L["key"].format(label=_label(k), v=a[k]); crit = [str(a[k])]
            elif a:
                line = L["args"].format(vals=", ".join(str(v) for v in a.values())); crit = [str(v) for v in a.values()]
        elif c["condition"].startswith("caller_act:ambiguous_value:"):   # A04.S02: two possible values, the caller is unsure
            prm = c["condition"].split(":", 2)[2]; v = _value(prm, precomp, state)
            if v is None and any(x in prm for x in ("amount", "km", "price")): v = 150000
            if v is not None:
                from zen.simulation.stt_channel import confuse
                v2 = confuse(str(v), language) or word_boundary(str(v)) or (str(int(v) + 1000) if str(v).isdigit() else None)
                if v2:
                    line = AMBIG.get(language, AMBIG["hi-IN"]).format(label=_label(prm), v=v, v2=v2); crit = [str(v), str(v2)]
                    out_extra = {"ambiguous": [str(v), str(v2)]}
        elif c["condition"] == "caller_act:bridge_word":                  # A02.S01: one English word or a name as the whole reply
            import hashlib
            city = str(((state or {}).get("context") or {}).get("city") or "")
            pool = BRIDGE.get(language, BRIDGE["hi-IN"]) + ([city] if city else [])
            k_ = int(hashlib.sha256(f"{plan.get('plan_id')}|bridge|{n}".encode()).hexdigest()[:6], 16)
            line = pool[k_ % len(pool)]; crit = [line]; out_extra = {"bridge_word": line}
        elif kind == "stt_confusion":
            v = _value(arg, precomp, state)
            if v is None and any(x in arg for x in ("amount", "km", "price")):
                v = 150000                                  # the caller decides the amount: a confusable one (dedh lakh; 15 <-> 50 group)
            if v is not None:
                line = L["value"].format(label=_label(arg), v=v); crit = [str(v)]
                from zen.simulation.stt_channel import confuse
                ct = c.get("confusion_type") or "digit"
                rec_ = (word_boundary(str(v)) if ct == "word_boundary" else number_scale(str(v)) if ct == "number_scale" else None) or confuse(str(v), language)
        if line is not None:
            out[n] = {"said": line, "mode": mode, "condition": c["condition"], "critical": crit, **out_extra}
            if c["condition"] in ("caller_act:gives_key", "caller_act:gives_arguments") and c.get("tool") in precomp:
                out[n]["insert_call"] = {"name": c["tool"], "arguments": dict(precomp[c["tool"]].get("arguments") or {})}
            if c["condition"] == "caller_act:temporal_expression" and ref: out[n]["insert_call"] = ref
            if kind == "stt_confusion" and line and rec_: out[n]["recognised"] = {"clean": crit[0], "heard": rec_, "type": c.get("confusion_type") or "digit"}
    return out


def block(pl: dict[int, dict]) -> str:
    if not pl:
        return ""
    def row(n, v):
        if v["mode"] == "any":
            ic = v["insert_call"]
            return (f"- after customer turn {n}: the SYSTEM makes the call {ic['name']}({json.dumps(ic['arguments'], ensure_ascii=False)}) and it FAILS "
                    "(an error comes back). Do NOT write that agent_tool turn; write the agent's reply to the failure.")
        if v["mode"] == "silent": return f"- customer turn {n}: silence (mode \"silent\", no words)"
        if v["mode"] == "interrupt": return f"- customer turn {n}: said EXACTLY «{v['said']}» (mode \"interrupt\": cutting in while the agent speaks)"
        ins = (f" Right after this customer turn the SYSTEM makes the call {v['insert_call']['name']}({json.dumps(v['insert_call']['arguments'], ensure_ascii=False)}); "
               "do NOT write that agent_tool turn, write only the agent's spoken reply that follows it.") if v.get("insert_call") else ""
        rc = v.get("recognised")
        if rc:
            ins += (f" Write recognised = said («{rc['clean']}»); the system RECOGNISES «{rc['clean']}» as «{rc['heard']}»: the agent heard only «{rc['heard']}». Every agent turn and lookup "
                    f"after this acts on «{rc['heard']}» (looks it up, or reads it back to confirm); the agent never says or uses «{rc['clean']}» "
                    "unless the customer repeats it later.")
        return (f"- customer turn {n}: must contain, written exactly like this, " + " and ".join(f"«{c}»" for c in v["critical"]) +
                f"; the rest of the turn in this customer's own words (for example: «{v['said']}»)" + ins)
    return ("\n\nPLANNED CUSTOMER TURNS (checked; customer turns are counted from 1; the call must flow naturally into and out of them; "
            f"the call has AT LEAST {max(pl)} customer turns):\n" + "\n".join(row(n, v) for n, v in sorted(pl.items())))


def norm(t: str) -> str:
    return re.sub(r"[\W_]+", " ", t or "").strip().lower()


def issues(turns: list[dict], pl: dict[int, dict]) -> dict[int, list[str]]:
    """Turn index -> reasons, for planted lines not kept word for word (or wrong mode)."""
    cust = [i for i, t in enumerate(turns) if t.get("speaker") == "customer"]; out: dict[int, list[str]] = {}
    for n, v in pl.items():
        if len(cust) < n:
            out.setdefault(len(turns) - 1 if turns else 0, []).append(f"the call has fewer than {n} customer turns" + (f"; customer turn {n} must be: «{v['said']}»" if v["said"] else ""))
            continue
        i = cust[n - 1]; t = turns[i]
        if v["mode"] == "any":
            continue
        if v["mode"] == "silent":
            if t.get("mode") != "silent": out.setdefault(i, []).append("this customer turn must be silence (mode \"silent\", no words)")
        elif v["mode"] == "interrupt" and norm(v["said"]) not in norm(t.get("said") or ""):
            out.setdefault(i, []).append(f"this customer turn must be EXACTLY «{v['said']}» with mode \"interrupt\"")
        elif v["mode"] == "reply" and v.get("critical") and not all(c in (t.get("said") or "") for c in v["critical"]):
            miss = [c for c in v["critical"] if c not in (t.get("said") or "")]
            out.setdefault(i, []).append("this customer turn must contain, written exactly: " + ", ".join(f"«{c}»" for c in miss))
        elif v["mode"] == "interrupt" and t.get("mode") != "interrupt":
            out.setdefault(i, []).append("this customer turn must have mode \"interrupt\"")
    return out
