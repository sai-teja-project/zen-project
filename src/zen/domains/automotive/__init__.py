"""Automotive domain package (first supplied domain)."""
from zen.domains import DomainPackage
from zen.domains.automotive.sandbox import IMPLS, apply_business_conditions
from zen.paths import PROMPTS

SKILL_MAP = {
    "AUT-ARCH-RESCHEDULE": ["outbound_opening", "scheduling", "closing"],
    "AUT-ARCH-ESTIMATE": ["outbound_opening", "estimate_approval", "closing"],
    "AUT-ARCH-SALES-EMI": ["sales_finance", "closing"],
    "AUT-ARCH-RSA-EXPIRED": ["roadside", "closing"],
    "AUT-ARCH-COMPLAINT-REOPEN": ["complaint", "closing"],
    "AUT-ARCH-DELIVERY-BLOCKED": ["sales_finance", "closing"],
    "AUT-ARCH-BILL-DISPUTE": ["complaint", "estimate_approval", "closing"],
    "AUT-ARCH-BOOKING-CANCEL": ["sales_finance", "closing"],
}

from typing import Any


def visible_records(sd, state: dict) -> dict:
    """CRM screen-pop the agent legitimately has at call start. Never includes future/hidden facts."""
    cid = next(iter(state['customers']))
    cust = state["customers"][cid]
    rec: dict[str, Any] = {"customer_id": cid, "customer_name": cust["name"]}
    if sd.direction == "outbound":
        rec["registered_vehicles"] = [{"registration": r, "model": state["vehicles"][r]["model"]} for r in cust["vehicles"]]
        import os
        chain = os.environ.get("ZEN_TOOL_CHAIN") == "1"      # tool-chain/1: the appointment is looked up, not shown (A05.S06 chain)
        colls = [("appointments", ("registration", "date", "window", "status", "service_type")),
                 ("job_cards", ("registration", "status", "original_estimate", "promised_delivery")),
                 ("complaints", ("registration", "issue", "status", "resolved_on", "workshop_visits")),
                 ("bookings", ("model", "variant", "status"))]
        for coll, keep in [c for c in colls if not (chain and c[0] == "appointments")]:
            items = {k: {f: v[f] for f in keep if f in v} for k, v in state.get(coll, {}).items()}
            if items:
                rec[coll] = items
    return rec



def context_lines(ctx: dict) -> list[str]:
    return [f"- Workshop id: {ctx.get('workshop_id')}. City: {ctx.get('city')}."]


PACKAGE = DomainPackage(name="automotive", impls=IMPLS, apply_business_conditions=apply_business_conditions,
                        sampling_path=PROMPTS.parent / "configs" / "sampling" / "automotive_all.yaml", skill_map=SKILL_MAP,
                        description="Indian car-dealer voice agents", version="automotive-catalog/1.0+scenarios/0.3+tools/0.3",
                        business_name=lambda rd: rd.dealer, english_terms=lambda lang: lang.automotive_terms_retained_in_english,
                        visible_records=visible_records, context_lines=context_lines)
