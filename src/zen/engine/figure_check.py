"""figure-check/1 (owner 2026-12-03, item 2): every figure in the caller's situation matches the sandbox, derived figures included.
The caller view is checked section by section (beliefs not marked untrue, decision_rules, knows, history, objectives). A figure is allowed when it is
(a) a number stored in the sandbox state, (b) DERIVED from numbers of the same record (a - b, a + b, a * pct/100, e.g. refund = amount_paid - cancellation_deduction,
balance = on_road_price - amount_paid), (c) a date offset (now + k days) for ISO dates, (d) in a belief explicitly tagged `true_in_world: false` (a planted
misconception), or (e) a designed grounding exception. Caller-owned quantities (a budget, a distance) are not records and are not checked.
Pure code; no model call."""
from __future__ import annotations

import itertools
import json
import re
from datetime import date, timedelta
from typing import Any

VERSION = "figure-check/1"
AMT = re.compile(r"(?<![\w.-])\d{1,3}(?:,\d{2,3})+(?![\d-])|(?<![\w.-])\d{4,8}(?![\w-])")
DUR = re.compile(r"(?<![\w.-])(\d{1,3})\s*(weeks?|days?|months?)\b", re.I)
DATE = re.compile(r"\b20\d\d-\d\d-\d\d\b")
OWN_BUDGET = re.compile(r"budget|afford|can pay|won't pay|at most|up to|limit|salary|income|km\b|kilomet|lakh|laakh", re.I)
RECORD_TERMS = re.compile(r"refund|deduct|balance|paid|amount|estimate|bill|charge|fee|penalty|वापस|कटौती|बकाया|भुगतान|बिल|शुल्क|கட்டணம்|பில்|ரீஃபண்ட்", re.I)
SECTIONS = ("beliefs", "decision_rules", "knows", "history", "objectives")


def _nums(o: Any, out: list[tuple[str, float]] | None = None, path: str = "") -> list[tuple[str, float]]:
    out = [] if out is None else out
    if isinstance(o, dict):
        for k, v in o.items(): _nums(v, out, f"{path}.{k}" if path else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): _nums(v, out, f"{path}[{i}]")
    elif isinstance(o, (int, float)) and not isinstance(o, bool): out.append((path, float(o)))
    elif isinstance(o, str):
        for m in AMT.finditer(o): out.append((path, float(m.group(0).replace(",", ""))))
    return out


def _records(state: dict):
    for coll, recs in state.items():
        if isinstance(recs, dict) and coll != "context":
            for rid, r in recs.items():
                if isinstance(r, dict): yield coll, rid, r


def allowed(state: dict) -> tuple[set[int], dict[int, str]]:
    """(allowed values, how derived value -> 'a-b' description) for the sandbox state."""
    base: set[int] = {int(v) for _, v in _nums(state) if v == int(v)}; derived: dict[int, str] = {}
    for coll, rid, r in _records(state):
        f = {k: float(v) for k, v in r.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0}
        for (ka, a), (kb, b) in itertools.permutations(f.items(), 2):
            for tag, v in ((f"{ka}-{kb}", a - b), (f"{ka}+{kb}", a + b)):
                if v > 0 and v == int(v): derived.setdefault(int(v), tag)
        for ka, a in f.items():
            for pct in (5, 10, 15, 20, 25, 30, 50):
                v = a * pct / 100
                if v == int(v) and v > 0: derived.setdefault(int(v), f"{pct}% of {ka}"); derived.setdefault(int(a - v), f"{ka} less {pct}%")
    return base, derived


OUTSIDE_FIGURE = re.compile(r"\bquot(?:e|ed)\b|friend|another (?:dealer|shop|workshop)|nearby shop|other (?:dealer|shop)|online|website|competitor|neighbou?r|relative", re.I)   # a figure from a third party is caller knowledge, not a record
MONEY_KEY = re.compile(r"paid|deduct|balance|estimate|amount|charge|fee|total|due|refund|penalty", re.I)


def has_money_record(state: dict) -> bool:
    """the sandbox state holds at least one record with a money field (booking, appointment, job card, bill). A sales or enquiry state holds none: its figures (a quotation,
    an exchange value, a down payment) are caller-owned or tool-computed, so they cannot be checked against the initial state."""
    return any(MONEY_KEY.search(k) and isinstance(v, (int, float)) for _, _, r in _records(state) for k, v in r.items())


def violations(view: dict, state: dict, sit=None) -> list[dict]:
    """[{section, figure, kind, sentence_role}] for figures not allowed by the sandbox. kind: amount | duration | date.
    role `record` = the sentence is about a record figure (refund, deduction, balance, paid, estimate, bill, charge): a violation is certain to matter.
    role `caller_or_tool` = a caller-owned quantity (a down payment, an exchange value) or a figure a tool computes (on-road price): not in the initial state, so it
    cannot be checked here; counted separately and never as a hard violation."""
    exempt_ids = {re.sub(r"\W", "", str(e.get("identifier", ""))).lower() for e in (getattr(sit, "grounding_exceptions", None) or [])}
    base, derived = allowed(state); ctx = state.get("context") or {}; out = []; money = has_money_record(state)
    now = None
    try: now = date.fromisoformat(str(ctx.get("now", ""))[:10])
    except ValueError: pass
    sb_json = json.dumps(state, ensure_ascii=False)
    for sec in SECTIONS:
        items = view.get(sec) or []
        if isinstance(items, (str, dict)): items = [items]
        for it in items:
            if isinstance(it, dict):
                if it.get("true_in_world") is False: continue                  # a planted misconception: tagged, exempt
                text = " ".join(str(v) for k, v in it.items() if k not in ("true_in_world", "id", "priority", "flexible", "source"))
            else: text = str(it)
            for m in AMT.finditer(text):
                s = m.group(0); n = int(s.replace(",", ""))
                if 1900 <= n <= 2100 and "," not in s: continue
                if OWN_BUDGET.search(text[max(0, m.start() - 40):m.end() + 25]): continue
                if re.sub(r"\W", "", s).lower() in exempt_ids: continue
                if n in base: continue
                out.append({"section": sec, "figure": n, "kind": "amount", "derived_ok": False, "role": "record" if (money and RECORD_TERMS.search(text) and not OUTSIDE_FIGURE.search(text)) else "caller_or_tool",
                            "is_derived_value": n in derived})
            for m in DUR.finditer(text):
                n = int(m.group(1))
                if str(n) not in re.sub(r"[^\d]+", " ", sb_json).split() and n not in base and not OWN_BUDGET.search(text[max(0, m.start() - 40):m.end()]):
                    out.append({"section": sec, "figure": n, "kind": "duration", "unit": m.group(2).lower(), "role": "other", "is_derived_value": False})
            for m in DATE.finditer(text):
                if m.group(0) in sb_json: continue
                try: d = date.fromisoformat(m.group(0))
                except ValueError: continue
                if now and abs((d - now).days) <= 120: continue                   # date from an offset of the call date
                out.append({"section": sec, "figure": m.group(0), "kind": "date", "role": "other", "is_derived_value": False})
    return [v for v in out if not (v["kind"] == "amount" and v.get("is_derived_value"))]      # derived figures are allowed (b)


def blocking(view: dict, state: dict, sit=None) -> list[str]:
    """pre-call blocking list (GOLD): the record-figure violations, as short strings (no conversation text)."""
    return [f"figure {v['figure']} in {v['section']}: not a stored or derived sandbox figure" for v in violations(view, state, sit) if v["role"] == "record"]
