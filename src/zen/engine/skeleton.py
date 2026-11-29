"""turn-skeleton/1 (v2.5 A11, bounded experiment behind the profile flag `skeleton: true`, default off; owner 2026-11-28).

Extends storyline/1: code emits TYPED SLOTS and the author writes wording only.
- opening: the direction's order (outbound: caller pickup, agent confirms identity; inbound: agent greeting).
- beats: one goal per storyline step (behaviour, never an exact caller line).
- for every requires_confirmation tool the call uses: propose -> caller_yes -> tool_call, with the tool arguments bound by CODE
  (records / precomputed results; idempotency key derived from the call), so the author never formats structured arguments.
- close.
Code applies the bound arguments after authoring (`apply`, logged). Under the flag the author prompt drops the rules code now owns
(L2 loanwords, G1 totals, P1 verbatim lines, structured tool-argument formatting); every gate still enforces them."""
from __future__ import annotations

import hashlib
import re
from typing import Any

VERSION = "turn-skeleton/2"   # /2 (owner review 2026-11-28): binds only missing ID arguments; caller requests stated as beats
ID_KEY = re.compile(r"(_id|_ids)$|^registration$|^idempotency_key$")


def is_id_key(k: str) -> bool:
    return bool(ID_KEY.search(k)) and k not in ("item_ids", "line_ids", "approved_item_ids", "slot_id")   # chosen items / slots: the caller decides
OWNED_BY_CODE = ("L2 loanwords (loanword-normaliser/1)", "G1 totals (derived-totals/1)", "P1 verbatim caller lines (none in storyline mode)",
                 "structured tool arguments (skeleton binding)")


def _bound_args(tool: str, spec, world, precomp: dict, plan_id: str) -> tuple[dict, list[str]]:
    """(record ID arguments code can bind, every other required parameter: the author fills it from the dialogue)."""
    from zen.simulation.mock_v2_author import _lookup
    src = dict(precomp[tool]["arguments"]) if tool in precomp and precomp[tool].get("arguments") else {}
    a, free = {}, []
    for p in (spec.parameters or {}):
        if p == "idempotency_key": continue
        if is_id_key(p):
            v = src.get(p, _lookup(world.initial_state, p))
            if v is not None: a[p] = v; continue
        if p in (spec.required or []) or re.search(r"consent|destination|drop_location", p): free.append(p)   # business-required, author-filled
    if "idempotency_key" in (spec.parameters or {}):
        a["idempotency_key"] = "idem-" + hashlib.sha256(f"{plan_id}|{tool}".encode()).hexdigest()[:10]
    return a, free


def requests(world, precomp: dict) -> list[dict]:
    """caller-request beats (owner 1c): the choice arguments of the precomputed lookups (date, service, ...) and the bill line the
    records show as not approved, stated so the dialogue agrees with the call the system will run."""
    out = []
    for t, x in precomp.items():
        if " " in t or t.startswith("_") or not isinstance(x, dict): continue
        ch = {k: v for k, v in (x.get("arguments") or {}).items() if not is_id_key(k)}
        if ch:
            out.append({"slot": "beat", "kind": "caller_request", "tool": t,
                        "goal": "the customer's request fits this lookup: " + ", ".join(f"{k} {v}" for k, v in ch.items())})
    import json as _j
    st = _j.dumps(world.initial_state, ensure_ascii=False)
    for m in re.finditer(r'\{[^{}]*"description": "([^"]+)"[^{}]*"approv\w*": "(pending|rejected|not_approved|declined)"[^{}]*\}', st):
        out.append({"slot": "beat", "kind": "caller_request", "goal": f"the line the customer did not approve and disputes: {m.group(1)}"})
    return out


def slots(plan: dict, storyline: dict | None, world, precomp: dict) -> list[dict[str, Any]]:
    from zen.engine.storyline import TEXT
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); pid = plan.get("plan_id") or "plan"
    out: list[dict[str, Any]] = []
    if plan.get("direction") == "outbound":
        out += [{"slot": "opening", "speaker": "customer", "goal": "picks up (hello?)"},
                {"slot": "opening", "speaker": "agent", "goal": "greets, says who is calling and from where, confirms it is the account holder"}]
    else:
        out += [{"slot": "opening", "speaker": "agent", "goal": "greets and offers help"},
                {"slot": "opening", "speaker": "customer", "goal": "gives ONE reason for the call"}]
    for s in (storyline or {}).get("steps") or []:
        out.append({"slot": "beat", "step": s.get("k"), "kind": s.get("kind"), "goal": TEXT.get(s.get("kind"), s.get("kind"))
                    .split(";")[0].replace("{slot}", str(s.get("slot") or "value")).replace("{tool}", str(s.get("tool") or "lookup"))})
    out += requests(world, precomp)
    for t in world.scenario.tools:
        spec = tl.get(t)
        if not spec or not spec.mutating or not getattr(spec, "requires_confirmation", False):
            continue
        a, free = _bound_args(t, spec, world, precomp, pid)
        out += [{"slot": "propose", "speaker": "agent", "tool": t, "goal": f"proposes the action ({t}) and asks for a yes"},
                {"slot": "caller_yes", "speaker": "customer", "goal": "says yes explicitly (if the story reaches this point)"},
                {"slot": "tool_call", "speaker": "agent_tool", "name": t, "arguments": a, "caller_choice": free}]
    out.append({"slot": "close", "goal": "the call ends coherently: an outcome, no dangling promise"})
    return out


def block(sl: list[dict]) -> str:
    L = []
    for i, s in enumerate(sl, 1):
        if s["slot"] == "tool_call":
            L.append(f"{i}. tool_call {s['name']} (the system binds {sorted(s['arguments']) or 'no'} from the records"
                     + (f"; you fill {[p for p in s['caller_choice'] if not FREE_TEXT.search(p)]} from what the customer chose" if [p for p in s.get('caller_choice') or [] if not FREE_TEXT.search(p)] else "")
                     + (f"; you write {[p for p in s['caller_choice'] if FREE_TEXT.search(p)]} as one short sentence from what the customer said, never empty" if [p for p in s.get('caller_choice') or [] if FREE_TEXT.search(p)] else "") + ")")
        else:
            L.append(f"{i}. {s['slot']}{(' / ' + s['speaker']) if s.get('speaker') else ''}: {s['goal']}")
    return ("\n\nTURN SKELETON (the system owns structure; you write the WORDING of each turn, in the call language, as people speak. "
            "If the storyline ends in a line drop or the caller hanging up, the call ends there; otherwise the agent closes it. Every other tool turn carries all its required arguments, "
            "filled from the dialogue and the records):\n" + "\n".join(L))


def idem_keys(turns: list[dict], plan_id: str) -> list[dict]:
    """idempotency/2 (owner 2026-11-28, 5): code writes the key of EVERY mutating tool call (idem-<hash of plan, tool, occurrence>); the
    author never writes one. Returns the log."""
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); seen: dict[str, int] = {}; log = []
    for i, t in enumerate(turns):
        spec = tl.get(t.get("name") or "") if t.get("speaker") == "agent_tool" else None
        if spec is None or "idempotency_key" not in (spec.parameters or {}): continue
        a_ = {k: v for k, v in (t.get("arguments") or {}).items() if k != "idempotency_key"}     # owner B3 review 3: a retry (same
        sig = __import__("json").dumps(a_, sort_keys=True, ensure_ascii=False)                    # arguments) reuses the same key
        key = "idem-" + hashlib.sha256(f"{plan_id}|{t['name']}|{sig}".encode()).hexdigest()[:10]
        if (t.get("arguments") or {}).get("idempotency_key") != key:
            log.append({"turn": i, "tool": t["name"], "idempotency_key": key}); t["arguments"] = {**(t.get("arguments") or {}), "idempotency_key": key}
    return log


def apply(turns: list[dict], sl: list[dict], precomp: dict | None = None, heard: set[str] | None = None) -> list[dict]:
    """turn-skeleton/2: fill ONLY missing record-ID arguments (never overwrite an authored value; never a date, slot, enum, description
    or chosen item, which come from the dialogue). A lookup on a misheard value (stt-first/1) keeps the heard value. Returns the log."""
    ids: dict[str, dict] = {}
    for k, x in (precomp or {}).items():
        if isinstance(x, dict) and x.get("arguments") and " " not in k:
            ids[k] = {a: v for a, v in x["arguments"].items() if is_id_key(a)}
    for s in sl:
        if s["slot"] == "tool_call": ids.setdefault(s["name"], {}).update({a: v for a, v in s["arguments"].items() if is_id_key(a)})
    heard = {str(h) for h in (heard or set())}; log = []
    for i, t in enumerate(turns):
        if t.get("speaker") != "agent_tool" or t.get("name") not in ids: continue
        a = dict(t.get("arguments") or {})
        if any(str(v) in heard for v in a.values()): continue
        add = {k: v for k, v in ids[t["name"]].items() if a.get(k) in (None, "", [], {})}
        if add:
            log.append({"turn": i, "tool": t["name"], "filled": sorted(add)}); t["arguments"] = {**a, **add}
    return log


# ---- preflight/1 (owner item a, 2026-11-28): every skeleton tool call is validated against its schema and dry-run in a scratch
# sandbox BEFORE authoring. Caller-choice arguments get representative values from the world (pending items, the unapproved line,
# a short sentence for free text). Anything but success (unless that tool's fault is planted) is an infra error: the call is dropped
# before any authoring spend.
FREE_TEXT = re.compile(r"reason|description|summary|note|message|details|comment|location|address|landmark", re.I)


def _representative(p: str, d, world, precomp: dict, tool: str):
    import datetime as _dt, json as _j
    from zen.simulation.mock_v2_author import _lookup
    st = world.initial_state
    if FREE_TEXT.search(p): return "customer request as stated in the call"
    if "slot" in p:                                                # the first OPEN slot the precomputed lookup returned
        for x in precomp.values():
            m = re.search(r'"slot_id": "([^"]+)"[^{}]*"(?:available|open|status)": (?:true|"open"|"available")', _j.dumps((x or {}).get("returns"), ensure_ascii=False))
            if m: return m.group(1)
            ids = re.findall(r'"slot_id": "([^"]+)"', _j.dumps((x or {}).get("returns"), ensure_ascii=False))
            if ids: return ids[0]
    if re.search(r"destination|drop_location", p):               # towing goes to the dealer's workshop unless the caller says otherwise
        ctx = (world.initial_state.get("context") or {})
        return ctx.get("dealer") or ctx.get("workshop_id") or "dealer workshop"
    if re.search(r"consent", p):                                   # rupees the customer agreed to = the quoted charge (caller_yes precedes)
        for x in precomp.values():
            r_ = (x or {}).get("returns")
            r_ = r_.get("result", r_) if isinstance(r_, dict) else r_        # sandbox payloads wrap the data in "result"
            if isinstance(r_, dict):
                for k in ("estimated_total", "total_charge", "charge", "base_charge", "amount"):
                    if isinstance(r_.get(k), int): return r_[k]
        return None
    if p in ("chargeable", "is_chargeable"):
        for x in precomp.values():
            r_ = (x or {}).get("returns"); r_ = r_.get("result", r_) if isinstance(r_, dict) else r_
            if isinstance(r_, dict) and "chargeable" in r_: return r_["chargeable"]
        blob = _j.dumps({k: (x or {}).get("returns") for k, x in precomp.items()}, ensure_ascii=False)
        return bool(re.search(r'"(?:active|cover_active|is_active)": false|"status": "(?:inactive|expired|lapsed)"', blob))   # no cover -> paid
    if p in ("item_ids", "approved_item_ids"):
        ids = re.findall(r'"item_id": "([^"]+)"[^{}]*"approv\w*": "(?:pending|rejected|not_approved)"', _j.dumps(st, ensure_ascii=False))
        return ids[:1] or None
    if p == "line_ids":
        ids = re.findall(r'"line_id": "([^"]+)"[^{}]*"approv\w*": "(?:pending|rejected|not_approved|declined)"', _j.dumps(st, ensure_ascii=False))
        return ids[:1] or re.findall(r'"line_id": "([^"]+)"', _j.dumps(st, ensure_ascii=False))[-1:] or None
    if "date" in p or p == "when":
        now = str((st.get("context") or {}).get("now", "2026-11-16"))[:10]
        return (_dt.date.fromisoformat(now) + _dt.timedelta(days=1)).isoformat() + ("T18:00:00+05:30" if p == "when" else "")
    for x in precomp.values():
        if isinstance(x, dict) and p in (x.get("arguments") or {}): return x["arguments"][p]
    v = _lookup(st, p)
    if v is None and getattr(d, "enum", None): v = d.enum[0]
    return v


def preflight(sl: list[dict], world, precomp: dict, plan: dict | None) -> list[str]:
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); sb = world.sandbox(faults=[])
    planted = {c["condition"].split(":", 1)[1] for c in (plan or {}).get("conditions") or [] if c["condition"].startswith("tool_fault:")}
    out = []
    for t, x in precomp.items():                                   # the precomputed lookups must succeed on the scratch sandbox
        if " " in t or t.startswith("_") or not isinstance(x, dict) or t in planted: continue
        o = sb.execute(t, x.get("arguments") or {})
        if getattr(o, "error", None): out.append(f"lookup {t}{x.get('arguments')}: {o.error.get('code')} {o.error.get('message', '')[:80]}")
    for s in sl:
        if s["slot"] != "tool_call" or s["name"] in planted: continue
        spec = tl.get(s["name"]); a = dict(s["arguments"])
        for p in s.get("caller_choice") or []:
            v = _representative(p, (spec.parameters or {}).get(p), world, precomp, s["name"])
            if v is not None: a[p] = v
        miss = [p for p in (spec.required or []) if a.get(p) in (None, "", [], {})]
        if miss: out.append(f"action {s['name']}: no world value for required {miss}"); continue
        o = sb.execute(s["name"], a)
        if getattr(o, "error", None): out.append(f"action {s['name']}{a}: {o.error.get('code')} {o.error.get('message', '')[:80]}")
    return out
