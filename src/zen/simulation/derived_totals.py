"""derived-totals/1 (v2.5 A5, owner 2026-11-28): code computes the totals an agent may state, so the author never has to add up.

From every precomputed tool result (and the records) code derives subtotals, approval-state sums, base + pending combinations, GST,
rounding and balance. They are added to the tool results the author sees (key `derived_totals`) and so become part of the G1 allowlist
(the draft figure check and the validator both read the precomputed results). Pure code; no model call.
Grounded in group1-b1 P1101-004 (19,920 = 14,800 + 2,240 + 2,880), -023 (27,690; 32,370) and -033 (7,680; 29,880)."""
from __future__ import annotations

import itertools
from typing import Any

VERSION = "derived-totals/2"
AMOUNT_KEYS = ("amount", "price", "cost", "charge", "total", "value", "fee")
BASE_KEYS = ("original_estimate", "estimate", "base_amount", "subtotal", "invoice_total", "total")
GST_KEYS = ("gst_rate", "gst_percent", "gst_pct", "tax_rate", "tax_percent")
PAID_KEYS = ("paid", "amount_paid", "advance", "advance_paid", "deposit", "booking_amount")
MAX_SUBSETS = 6                  # item lists longer than this get only the per-state sums (no subset explosion)


def _num(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _amount(it: dict) -> float | None:
    for k in AMOUNT_KEYS:
        for kk, v in it.items():
            if kk == k or kk.endswith("_" + k):
                n = _num(v)
                if n is not None: return n
    return None


def _item_lists(o: Any, path: str = ""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from _item_lists(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list) and o and all(isinstance(x, dict) for x in o):
        if sum(_amount(x) is not None for x in o) >= 2:
            yield path, o
        for i, x in enumerate(o):
            yield from _item_lists(x, f"{path}[{i}]")


def derive(payload: Any) -> dict[str, int | float]:
    """Named derived figures for one tool result or record set. Deterministic (sorted keys); values are rounded to the rupee."""
    out: dict[str, float] = {}
    if not isinstance(payload, (dict, list)):
        return {}
    top = payload if isinstance(payload, dict) else {}
    base = next((_num(top.get(k)) for k in BASE_KEYS if _num(top.get(k)) is not None), None)
    for path, items in _item_lists(payload):
        amts = [(x, _amount(x)) for x in items if _amount(x) is not None]
        name = path.split(".")[-1] or "items"
        out[f"{name}.sum_all"] = sum(a for _, a in amts)
        states: dict[str, float] = {}
        for x, a in amts:
            st = next((str(x[k]) for k in ("approval", "status", "state") if isinstance(x.get(k), str)), None)
            if st: states[st] = states.get(st, 0.0) + a
        for st, s in sorted(states.items()):
            out[f"{name}.sum_{st}"] = s
        if len(amts) <= MAX_SUBSETS:                       # every combination of 2+ items (what "if you approve X and Y" totals to)
            for r in range(2, len(amts) + 1):
                for comb in itertools.combinations(range(len(amts)), r):
                    ids = "+".join(str(amts[i][0].get("item_id") or amts[i][0].get("id") or i) for i in comb)
                    out[f"{name}.sum[{ids}]"] = sum(amts[i][1] for i in comb)
        if base is not None:                               # base + each non-approved item, base + all non-approved items
            pend = [(x, a) for x, a in amts if str(x.get("approval") or x.get("status") or "") not in ("approved", "paid", "done")]
            already = any(abs(a - base) < 1e-9 for _, a in amts)
            for x, a in pend:
                out[f"base+{x.get('item_id') or x.get('id') or 'item'}"] = base + a
            if pend:
                out["base+all_pending"] = base + sum(a for _, a in pend)
            if not already:
                out["base+sum_all"] = base + sum(a for _, a in amts)
    rate = next((_num(top.get(k)) for k in GST_KEYS if _num(top.get(k)) is not None), None)
    taxable = base if base is not None else out.get(next((k for k in out if k.endswith(".sum_all")), ""), None)
    if rate is not None and taxable is not None:
        r = rate / 100.0 if rate > 1 else rate
        out["gst"] = taxable * r; out["total_with_gst"] = taxable * (1 + r)
    paid = next((_num(top.get(k)) for k in PAID_KEYS if _num(top.get(k)) is not None), None)
    tot = out.get("total_with_gst", base)
    if paid is not None and tot is not None:
        out["balance"] = tot - paid
    return {k: int(round(v)) for k, v in sorted(out.items())}


DEDUCT_KEYS = ("cancellation_deduction", "cancellation_fee", "cancellation_charge", "deduction", "penalty", "processing_fee")
TOTAL_KEYS = ("total", "invoice_total", "bill_total", "final_total", "ex_showroom", "on_road_price", "price", "revised_total")


def derive_nested(o, path: str = "") -> dict[str, int]:
    """derived-totals/2 (owner item b, 2026-11-28): the per-record figures an agent may state, at every nesting level:
    net_refund = amount_paid - deduction; refund_after_fee; balance = total - paid (when no balance is stored); paid + balance."""
    out: dict[str, float] = {}
    if isinstance(o, dict):
        n = lambda k: _num(o.get(k))
        paid = next((n(k) for k in PAID_KEYS + ("amount_paid",) if n(k) is not None), None)
        ded = next((n(k) for k in DEDUCT_KEYS if n(k) is not None), None)
        tot = next((n(k) for k in TOTAL_KEYS if n(k) is not None), None)
        tag = path or "record"
        if paid is not None and ded is not None: out[f"{tag}.net_refund"] = paid - ded
        if paid is not None and tot is not None:
            out[f"{tag}.balance"] = tot - paid
        if paid is not None and n("balance_due") is not None: out[f"{tag}.paid_plus_balance"] = paid + n("balance_due")
        for k, v in o.items():
            if isinstance(v, (dict, list)): out.update(derive_nested(v, k))
    elif isinstance(o, list):
        for v in o: out.update(derive_nested(v, path))
    return {k: int(round(v)) for k, v in out.items()}


def add_to_precomputed(pc: dict[str, Any], initial_state: Any = None) -> dict[str, Any]:
    """Put `derived_totals` into every precomputed result that has any, and a records-level entry. Returns pc (mutated)."""
    for t, x in pc.items():
        d = {**derive(x.get("returns")), **derive_nested(x.get("returns"))}
        if d:
            x["derived_totals"] = d
    if initial_state is not None:
        d = {**derive(initial_state), **derive_nested(initial_state)}
        if d:
            pc["_records_derived_totals"] = {"derived_totals": d, "note": "computed by code from the records"}
    return pc


def figures(pc: dict[str, Any]) -> set[str]:
    """Every derived figure as a digit string (the G1 allowlist entries this module adds)."""
    out = set()
    for x in pc.values():
        for v in ((x or {}).get("derived_totals") or {}).values():
            out.add(str(v))
    return out
