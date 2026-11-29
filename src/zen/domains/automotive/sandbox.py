"""Automotive adapter: deterministic tool implementations + business-condition application.

All business rules here are SYNTHETIC sandbox rules (labelled in the scenario YAMLs); they are not
taken from OEM/dealer SOPs.
"""
from __future__ import annotations

import copy
import re
from typing import Any

from zen.environment.sandbox import Sandbox, ToolExecutionError
from zen.registries.domain import load_tools


def norm_reg(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", s.upper())


# sandbox-semantics/2 (2026-11-22). Versioned through state["context"]["sandbox_semantics"] so that frozen traces (no flag)
# replay exactly as generated. Cause (final-hi-20261122): 15 repeated lookups per batch, almost all retries of a failed
# lookup on a non-canonical form ("BK2301" for BK-2301, "SX (O)" for SX(O), "Maruti Suzuki" for Maruti) with an error
# that gave nothing to correct. v2: identifiers and catalogue keys match on their canonical form (letters and digits,
# case-insensitive), results carry the canonical value, and catalogue misses list the valid values. Identifier misses
# never list other records (no disclosure); they state the expected format.
ID_FORMAT = {"booking": "BK-1234", "job card": "JC-1234", "complaint": "CMP-1234", "customer": "CUST-1234", "bill": "JC-1234",
             "appointment": "APT-1234", "vehicle": "a registration number"}


def v2(sb) -> bool:
    return int(((sb.state.get("context") or {}).get("sandbox_semantics")) or 1) >= 2


def canon(s: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def canonical_key(sb, coll: dict, key: str) -> str | None:
    if key in coll:
        return key
    if v2(sb):
        hits = [k for k in coll if canon(k) == canon(key)]
        if len(hits) == 1:
            return hits[0]
    return None


def _need(coll: dict, key: str, what: str, sb=None) -> dict:
    k = canonical_key(sb, coll, key) if sb is not None else (key if key in coll else None)
    if k is None:
        hint = f" (references look like {ID_FORMAT[what]})" if sb is not None and v2(sb) and what in ID_FORMAT else ""
        raise ToolExecutionError("NOT_FOUND", f"{what} {key} not found{hint}", 404)
    return coll[k]


def _key(sb, coll: dict, key: str) -> str:
    return canonical_key(sb, coll, key) or key


# ---------------- workshop ----------------
def get_appointment(sb: Sandbox, a: dict) -> dict:
    reg = norm_reg(a["registration"])
    for apt_id, apt in sb.state.get("appointments", {}).items():
        if norm_reg(apt["registration"]) == reg and apt["status"] in ("confirmed", "rescheduled"):
            return {"appointment_id": apt_id, **{k: apt[k] for k in ("registration", "date", "window", "status", "service_type")}}
    raise ToolExecutionError("NOT_FOUND", f"no active appointment for {a['registration']}", 404)


def _chain() -> bool:
    import os
    return os.environ.get("ZEN_TOOL_CHAIN") == "1"


def get_service_slots(sb: Sandbox, a: dict) -> dict:
    ws = sb.state["context"]["workshop_id"]
    if _chain():                                   # tool-chain/1: the workshop comes from the appointment
        if a.get("appointment_id") not in sb.state.get("appointments", {}):
            raise ToolExecutionError("INVALID_REF", "unknown appointment_id; call get_appointment first", 400)
        a = {**a, "workshop_id": sb.state["appointments"][a["appointment_id"]].get("workshop_id", ws)}
    if a["workshop_id"] != ws:
        raise ToolExecutionError("NOT_FOUND", f"unknown workshop {a['workshop_id']}", 404)
    date = a["date"]
    if date in sb.state.get("closed_dates", []):
        return {"date": date, "workshop_open": False, "slots": []}
    slots = [s for s in sb.state.get("slots", {}).get(date, []) if s["open"]]
    return {"date": date, "workshop_open": True, "slots": [{"slot_id": s["slot_id"], "window": s["window"]} for s in slots]}


def _find_slot(sb: Sandbox, slot_id: str) -> tuple[str, dict]:
    for date, slots in sb.state.get("slots", {}).items():
        for s in slots:
            if s["slot_id"] == slot_id:
                return date, s
    raise ToolExecutionError("NOT_FOUND", f"slot {slot_id} not found", 404)


def reschedule_appointment(sb: Sandbox, a: dict) -> dict:
    apt = _need(sb.state["appointments"], a["appointment_id"], "appointment", sb)
    date, slot = _find_slot(sb, a["slot_id"])
    if not slot["open"]:
        raise ToolExecutionError("SLOT_UNAVAILABLE", f"slot {a['slot_id']} is no longer open", 409)
    old = (apt["date"], apt["window"])
    for s in sb.state["slots"].get(apt["date"], []):
        if s["window"] == apt["window"]:
            s["open"] = True
    slot["open"] = False
    apt.update(date=date, window=slot["window"], status="rescheduled", slot_id=slot["slot_id"])
    return {"appointment_id": a["appointment_id"], "status": "rescheduled", "date": date, "window": slot["window"],
            "previous": {"date": old[0], "window": old[1]}}


def cancel_appointment(sb: Sandbox, a: dict) -> dict:
    apt = _need(sb.state["appointments"], a["appointment_id"], "appointment", sb)
    apt["status"] = "cancelled"
    return {"appointment_id": a["appointment_id"], "status": "cancelled"}


def get_job_card(sb: Sandbox, a: dict) -> dict:
    jc = _need(sb.state["job_cards"], a["job_card_id"], "job card", sb)
    approved = sum(i["amount"] for i in jc["items"] if i["approval"] in ("approved", "not_required"))
    return {"job_card_id": _key(sb, sb.state["job_cards"], a["job_card_id"]), "registration": jc["registration"], "status": jc["status"],
            "original_estimate": jc["original_estimate"],
            "items": [{k: i[k] for k in ("item_id", "description", "amount", "approval")} for i in jc["items"]],
            "approved_total": approved, "promised_delivery": jc["promised_delivery"]}


def approve_estimate_items(sb: Sandbox, a: dict) -> dict:
    jc = _need(sb.state["job_cards"], a["job_card_id"], "job card", sb)
    ids = {i["item_id"]: i for i in jc["items"]}
    unknown = [x for x in a["item_ids"] if x not in ids]
    if unknown:
        raise ToolExecutionError("INVALID_ITEM", f"unknown items {unknown}", 400)
    for x in a["item_ids"]:
        ids[x]["approval"] = "approved"
    approved = sum(i["amount"] for i in jc["items"] if i["approval"] in ("approved", "not_required"))
    jc["approved_total"] = approved
    out = {"job_card_id": a["job_card_id"], "approved_item_ids": sorted(a["item_ids"]), "approved_total": approved}
    # Extra work moves the delivery promise (synthetic rule): +labour_hours of newly approved items, on the
    # workshop clock 09:00-19:00. Items without labour_hours keep the old behaviour (no change).
    extra = sum(ids[x].get("labour_hours", 0) for x in a["item_ids"])
    if extra and jc.get("promised_delivery"):
        jc["promised_delivery"] = _add_workshop_hours(jc["promised_delivery"], extra)
        out["promised_delivery"] = jc["promised_delivery"]
    return out


def get_delivery_estimate(sb: Sandbox, a: dict) -> dict:
    """READ-ONLY (added 2026-11-19, POC screening v2): the delivery promise that WOULD result if the given pending items
    were approved, by the same labour-hours rule approve_estimate_items applies. Changes nothing."""
    jc = _need(sb.state["job_cards"], a["job_card_id"], "job card", sb)
    ids = {i["item_id"]: i for i in jc["items"]}
    unknown = [x for x in a.get("item_ids", []) if x not in ids]
    if unknown:
        raise ToolExecutionError("INVALID_ITEM", f"unknown items {unknown}", 400)
    extra = sum(ids[x].get("labour_hours", 0) for x in a.get("item_ids", []) if ids[x]["approval"] not in ("approved", "not_required"))
    cur = jc.get("promised_delivery")
    return {"job_card_id": a["job_card_id"], "item_ids": sorted(a.get("item_ids", [])), "current_promised_delivery": cur,
            "promised_delivery_if_approved": _add_workshop_hours(cur, extra) if (extra and cur) else cur, "estimate_only": True}


def _add_workshop_hours(iso: str, hours: float) -> str:
    import datetime as _dt
    t = _dt.datetime.fromisoformat(iso)
    left = hours
    while left > 0:
        close = t.replace(hour=19, minute=0, second=0)
        room = max(0.0, (close - t).total_seconds() / 3600)
        if left <= room:
            t += _dt.timedelta(hours=left)
            left = 0
        else:
            left -= room
            t = (t + _dt.timedelta(days=1)).replace(hour=9, minute=0, second=0)
    return t.isoformat()


def get_bill(sb: Sandbox, a: dict) -> dict:
    bill = _need(sb.state.get("bills", {}), a["job_card_id"], "bill", sb)
    return {"job_card_id": a["job_card_id"], "lines": bill["lines"], "total": sum(l["amount"] for l in bill["lines"])}


def raise_bill_dispute(sb: Sandbox, a: dict) -> dict:
    bill = _need(sb.state.get("bills", {}), a["job_card_id"], "bill", sb)
    known = {l["line_id"] for l in bill["lines"]}
    if not set(a["line_ids"]) <= known:
        raise ToolExecutionError("INVALID_LINE", "unknown bill lines", 400)
    did = sb.next_id("DSP")
    sb.state.setdefault("disputes", {})[did] = {"job_card_id": a["job_card_id"], "line_ids": a["line_ids"], "description": a["description"], "status": "open"}
    return {"dispute_id": did, "status": "open", "sla_hours": 48}


# ---------------- sales & loan ----------------
def get_on_road_price(sb: Sandbox, a: dict) -> dict:
    key = f"{a['model']}|{a['variant']}|{a['city']}".lower()
    pl = {k.lower(): v for k, v in sb.state.get("price_list", {}).items()}
    if key not in pl and v2(sb):
        want = tuple(canon(x) for x in (a["model"], a["variant"], a["city"]))
        hit = [k for k in sb.state.get("price_list", {}) if tuple(canon(x) for x in k.split("|")) == want]
        if len(hit) == 1:
            key = hit[0].lower(); a = {**a, "model": hit[0].split("|")[0], "variant": hit[0].split("|")[1], "city": hit[0].split("|")[2]}
    if key not in pl:
        if v2(sb):
            opts = sorted(f"{k.split('|')[0]} {k.split('|')[1]} ({k.split('|')[2]})" for k in sb.state.get("price_list", {})
                          if canon(k.split("|")[0]) == canon(a["model"]))
            raise ToolExecutionError("NOT_FOUND", "no price for that model/variant/city" + (f"; priced variants: {', '.join(opts)}" if opts else
                                     f"; priced models: {', '.join(sorted({k.split('|')[0] for k in sb.state.get('price_list', {})}))}"), 404)
        raise ToolExecutionError("NOT_FOUND", "no price for that model/variant/city", 404)
    p = pl[key]
    total = p["ex_showroom"] + p["registration"] + p["insurance"] + p.get("other", 0)
    if _chain():                                   # tool-chain/1: an opaque reference for get_emi_quote
        ref = sb.next_id("PR"); sb.state.setdefault("_price_refs", {})[ref] = total
    return {"model": a["model"], "variant": a["variant"], "city": a["city"], **p, "on_road": total,
            "offers": p.get("offers", []), "valid_till": p.get("valid_till"), **({"price_ref": ref} if _chain() else {})}


def get_exchange_valuation(sb: Sandbox, a: dict) -> dict:
    key = f"{a['make']}|{a['model']}".lower()
    table = {k.lower(): v for k, v in sb.state.get("exchange_table", {}).items()}
    if key not in table and v2(sb):
        hit = [k for k in sb.state.get("exchange_table", {}) if canon(k.split("|")[1]) == canon(a["model"])
               and (canon(k.split("|")[0]) in canon(a["make"]) or canon(a["make"]) in canon(k.split("|")[0]))]
        if len(hit) == 1:
            key = hit[0].lower()
    if key not in table:
        if v2(sb):
            raise ToolExecutionError("NOT_FOUND", "make/model not in valuation table; table covers: "
                                     + ", ".join(k.replace("|", " ") for k in sorted(sb.state.get("exchange_table", {}))), 404)
        raise ToolExecutionError("NOT_FOUND", "make/model not in valuation table", 404)
    t = table[key]
    age = int(sb.now()[:4]) - a["year"]
    value = t["base_value"] - age * t["per_year"] - (a["km"] // 10000) * t["per_10k_km"]
    value = max(value, t.get("floor", 50000))
    value = int(round(value / 1000.0) * 1000)
    return {"indicative_value": value, "exchange_bonus": t.get("exchange_bonus", 0), "subject_to_inspection": True}


def get_emi_quote(sb: Sandbox, a: dict) -> dict:
    fin = sb.state["finance"]
    if _chain():
        refs = sb.state.get("_price_refs", {})
        if a.get("price_ref") not in refs:
            raise ToolExecutionError("INVALID_REF", "unknown price_ref; call get_on_road_price first", 400)
        if a["loan_amount"] > refs[a["price_ref"]]:
            raise ToolExecutionError("LIMIT_EXCEEDED", "loan above the on-road price of price_ref", 422)
    if a["loan_amount"] > fin["max_loan"]:
        raise ToolExecutionError("LIMIT_EXCEEDED", f"loan above {fin['max_loan']}", 422)
    r = fin["rate_pa"] / 12 / 100
    n = a["tenure_months"]
    emi = a["loan_amount"] * r * (1 + r) ** n / ((1 + r) ** n - 1)
    return {"loan_amount": a["loan_amount"], "tenure_months": n, "rate_pa": fin["rate_pa"], "emi": int(round(emi)),
            "processing_fee": fin["processing_fee"], "indicative": True}


def send_quotation(sb: Sandbox, a: dict) -> dict:
    _need(sb.state["customers"], a["customer_id"], "customer", sb)
    qid = sb.next_id("QT")
    sb.state.setdefault("documents_sent", []).append({"id": qid, "type": "quotation", "args": a})
    return {"quotation_id": qid, "sent": True, "channel": "whatsapp"}


def get_booking(sb: Sandbox, a: dict) -> dict:
    b = _need(sb.state.get("bookings", {}), a["booking_id"], "booking", sb)
    return {"booking_id": _key(sb, sb.state.get("bookings", {}), a["booking_id"]), **copy.deepcopy(b)}


def cancel_booking(sb: Sandbox, a: dict) -> dict:
    b = _need(sb.state.get("bookings", {}), a["booking_id"], "booking", sb)
    b["status"] = "cancelled"
    refund = b["amount_paid"] - b.get("cancellation_deduction", 0)
    return {"booking_id": a["booking_id"], "status": "cancelled", "refund_amount": refund, "refund_days": 7}


# ---------------- roadside ----------------
def check_rsa_coverage(sb: Sandbox, a: dict) -> dict:
    reg = norm_reg(a["registration"])
    vehicles = {norm_reg(k): v for k, v in sb.state["vehicles"].items()}
    v = _need(vehicles, reg, "vehicle")
    rsa = v["rsa"]
    active = rsa["valid_till"] >= sb.now()[:10]
    return {"registration": reg, "plan": rsa["plan"], "valid_till": rsa["valid_till"], "active": active,
            "renewal_price": rsa.get("renewal_price")}


def get_rsa_charges(sb: Sandbox, a: dict) -> dict:
    c = _need(sb.state["rsa_charges"], a["service_type"], "service", sb)
    km = a.get("distance_km", 0)
    extra = max(0, km - c.get("included_km", 0)) * c.get("per_km", 0)
    return {"service_type": a["service_type"], "base_charge": c["base"], "per_km": c.get("per_km", 0),
            "included_km": c.get("included_km", 0), "estimated_total": c["base"] + extra}


def create_rsa_request(sb: Sandbox, a: dict) -> dict:
    reg = norm_reg(a["registration"])
    vehicles = {norm_reg(k): v for k, v in sb.state["vehicles"].items()}
    v = _need(vehicles, reg, "vehicle")
    active = v["rsa"]["valid_till"] >= sb.now()[:10]
    if not active and not a["chargeable"]:
        raise ToolExecutionError("COVER_INACTIVE", "cover expired; chargeable request with customer consent required", 422)
    if a["service_type"] == "towing" and not a.get("destination"):
        raise ToolExecutionError("DESTINATION_REQUIRED", "towing needs a destination", 422)
    if a["chargeable"] and not a.get("customer_consented_charge"):
        raise ToolExecutionError("CONSENT_REQUIRED", "customer_consented_charge required for chargeable request", 422)
    rid = sb.next_id("RSA")
    eta = sb.state["context"].get("rsa_eta_minutes", 45)
    sb.state.setdefault("rsa_requests", {})[rid] = {
        "registration": reg, "location": a["location"], "destination": a.get("destination"), "service_type": a["service_type"], "chargeable": a["chargeable"],
        "consented_charge": a.get("customer_consented_charge"), "status": "dispatched", "eta_minutes": eta,
        "idempotency_key": a["idempotency_key"],
    }
    return {"request_id": rid, "status": "dispatched", "eta_minutes": eta}


def get_rsa_request_status(sb: Sandbox, a: dict) -> dict:
    reqs = sb.state.get("rsa_requests", {})
    if a.get("request_id"):
        r = _need(reqs, a["request_id"], "request")
        return {"request_id": a["request_id"], "status": r["status"], "eta_minutes": r["eta_minutes"]}
    if a.get("idempotency_key"):
        for rid, r in reqs.items():
            if r["idempotency_key"] == a["idempotency_key"]:
                return {"request_id": rid, "status": r["status"], "eta_minutes": r["eta_minutes"]}
        return {"found": False}
    raise ToolExecutionError("INVALID_ARGUMENTS", "request_id or idempotency_key required", 400)


# ---------------- complaints ----------------
def get_customer_vehicles(sb: Sandbox, a: dict) -> dict:
    c = _need(sb.state["customers"], a["customer_id"], "customer", sb)
    return {"vehicles": [{"registration": r, **{k: sb.state["vehicles"][r][k] for k in ("model", "type", "purchased")}} for r in c["vehicles"]]}


def get_complaint(sb: Sandbox, a: dict) -> dict:
    c = _need(sb.state.get("complaints", {}), a["complaint_id"], "complaint", sb)
    return {"complaint_id": a["complaint_id"], **copy.deepcopy(c)}


def reopen_complaint(sb: Sandbox, a: dict) -> dict:
    c = _need(sb.state.get("complaints", {}), a["complaint_id"], "complaint", sb)
    if c["status"] not in ("resolved", "closed"):
        raise ToolExecutionError("INVALID_STATE", f"complaint is {c['status']}", 409)
    if len(a["description"].strip()) < 10:
        raise ToolExecutionError("INVALID_ARGUMENTS", "description too short", 400)
    c["status"] = "reopened"
    c.setdefault("history", []).append({"event": "reopened", "at": sb.now(), "note": a["description"]})
    return {"complaint_id": a["complaint_id"], "status": "reopened", "assigned_to": c.get("escalation_owner", "service_manager"), "sla_hours": 24}


# ---------------- shared ----------------
def send_document(sb: Sandbox, a: dict) -> dict:
    did = sb.next_id("DOC")
    sb.state.setdefault("documents_sent", []).append({"id": did, **a})
    return {"sent": True, "message_id": did, "channel": a["channel"], "to": "registered_owner"}


def schedule_callback(sb: Sandbox, a: dict) -> dict:
    _need(sb.state["customers"], a["customer_id"], "customer", sb)
    if a["when"] < sb.now():
        raise ToolExecutionError("INVALID_TIME", "callback time is in the past", 400)
    cid = sb.next_id("CB")
    sb.state.setdefault("callbacks", []).append({"id": cid, **a})
    return {"callback_id": cid, "when": a["when"], "status": "scheduled"}


def transfer_to_human(sb: Sandbox, a: dict) -> dict:
    tid = sb.next_id("TRF")
    sb.state.setdefault("transfers", []).append({"id": tid, **a})
    wait = sb.state["context"].get("human_wait_minutes", {}).get(a["queue"], 3)
    return {"transfer_id": tid, "queue": a["queue"], "estimated_wait_minutes": wait}


IMPLS = {name: globals()[name] for name in (
    "get_appointment", "get_service_slots", "reschedule_appointment", "cancel_appointment", "get_job_card",
    "approve_estimate_items", "get_delivery_estimate", "get_bill", "raise_bill_dispute", "get_on_road_price", "get_exchange_valuation",
    "get_emi_quote", "send_quotation", "get_booking", "cancel_booking", "check_rsa_coverage", "get_rsa_charges",
    "create_rsa_request", "get_rsa_request_status", "get_customer_vehicles", "get_complaint", "reopen_complaint",
    "send_document", "schedule_callback", "transfer_to_human",
)}


def make_sandbox(state: dict[str, Any], fault_plan: list[dict[str, Any]] | None = None, tool_names: list[str] | None = None) -> Sandbox:
    tools = load_tools("automotive")
    if tool_names is not None:
        tools = {k: v for k, v in tools.items() if k in tool_names}
    missing = set(tools) - set(IMPLS)
    if missing:
        raise RuntimeError(f"tools without implementation: {missing}")
    return Sandbox(state, tools, IMPLS, fault_plan)


def apply_business_conditions(state: dict[str, Any], business: dict[str, Any]) -> dict[str, Any]:
    """Apply sampled business conditions to the scenario's initial state (pure function)."""
    s = copy.deepcopy(state)
    if business.get("preferred_slot_available") is False:
        for slots in s.get("slots", {}).values():
            for sl in slots:
                if sl.get("preferred"):
                    sl["open"] = False
    if "rsa_cover" in business:
        for v in s.get("vehicles", {}).values():
            if "rsa" in v:
                v["rsa"]["valid_till"] = "2027-03-31" if business["rsa_cover"] == "active" else v["rsa"]["valid_till"]
    if business.get("complaint_status"):
        for c in s.get("complaints", {}).values():
            c["status"] = business["complaint_status"]
    if business.get("record_condition") == "stale_contact":
        for c in s.get("customers", {}).values():
            c["phone_verified"] = False
    if "approval_required" in business and business["approval_required"] is False:
        for jc in s.get("job_cards", {}).values():
            for it in jc["items"]:
                if it["approval"] == "pending":
                    it["approval"] = "not_required"
    return s
