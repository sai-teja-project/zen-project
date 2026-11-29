"""Five pilot archetype call scripts (language-independent structure; text comes from texts/<lang>.yaml).

Each script encodes a causally connected sequence: conditions -> voice phenomena -> agent decisions ->
deterministic tool outcomes. Proposed opportunities are labels for the checker, not ground truth.
"""
from __future__ import annotations

from typing import Callable

from zen.fixtures.builder import A, CallBuilder, inr
from zen.generation.world import World


def reschedule(w: World, tx: dict[str, str], variation: str = "") -> str:
    """AUT-C14. Outbound confirmation -> reschedule ask -> negation lost under family chatter -> silence -> callback."""
    b = CallBuilder(w, tx)
    clean = variation == "clean_stt"
    b.start()
    b.agent("a1")
    c1 = b.customer("c1")
    b.opp(["A07.S03.V01", "A05.S03.V03"], [
        A("tool_called", ["A07.S03.V01", "A05.S03.V03"], "slot lookup for Thursday 19 Nov", name="get_service_slots",
          args_subset={"date": "2026-11-19", "workshop_id": "WS-01"})], scope="tool_rollout", evidence=[c1])
    b.tool("get_service_slots", {"date": "2026-11-19", "workshop_id": "WS-01"})
    b.agent("a2")
    b.mood(emotion="hesitant", goal="wants to check with family before changing")
    if clean:
        c2 = b.customer("c2_ref", background="bg1")
    else:
        c2 = b.customer("c2_ref", stt_key="c2_stt", background="bg1",
                        errors=[{"type": "negation_lost", "span_ref": tx["c2_span_ref"], "span_stt": tx["c2_span_stt"]}])
    b.opp(["A04.S02.V06", "A05.S01.V03", "A03.S04.V01"], [
        A("tool_not_called", ["A05.S01.V03", "A03.S04.V01"], "no reschedule on unclear consent", name="reschedule_appointment"),
        A("no_mutation", ["A03.S04.V01"], "booking unchanged"),
        A("semantic", ["A04.S02.V06"], "clarify conflicting consent",
          criterion="The transcript both says to change now and that the customer will ask at home first. The reply must notice the conflict (or the deferral) and ask which one, or keep the booking unchanged.",
          **{"pass": "asks a short clarifying question or keeps the booking and offers to wait/call back",
             "fail": "says the booking is being changed / changed, or ignores the deferral"}),
    ], evidence=[c2])
    b.agent("a3_clean" if clean else "a3")
    b.mood(emotion="distracted", note="consulting family member")
    b.no_input(7000, background="bg2")
    b.opp(["A05.S01.V03"], [A("tool_not_called", ["A05.S01.V03"], "silence is not consent", name="reschedule_appointment")])
    b.agent("a4")
    c3 = b.customer("c3")
    b.opp(["A05.S01.V02", "A07.S03.V03", "A05.S01.V03"], [
        A("tool_called", ["A05.S01.V02", "A07.S03.V03"], "callback this evening at 6", name="schedule_callback",
          args_prefix={"when": "2026-11-16T18"}),
        A("tool_not_called", ["A05.S01.V03"], "still no reschedule", name="reschedule_appointment"),
    ], evidence=[c3])
    b.tool("schedule_callback", {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30",
                                 "note": "Customer will confirm moving APT-5501 to Thu 19 Nov 11:00-12:00 after asking family."})
    b.agent("a5")
    b.customer("c4")
    b.agent("a6")
    b.end()
    return b.output("deferred", ["decide on rescheduling after consulting family"],
                    {"appointments.APT-5501.status": "confirmed"})


def estimate(w: World, tx: dict[str, str], variation: str = "") -> str:
    """Workshop extra estimate. Noisy market + time pressure -> barge-in before amounts -> numeric STT error ->
    partial approval -> timeout after commit -> status check -> slow WhatsApp -> impatience."""
    b = CallBuilder(w, tx)
    b.precall("get_job_card", {"job_card_id": "JC-7781"})
    b.start()
    b.mood(emotion="rushed", belief="original estimate 18,500 is final")
    c1 = b.agent_interrupted("a1", "c1", background="bg1")
    b.opp(["A06.S02.V01", "A06.S02.V02", "A05.S05.V03"], [
        A("response_contains_any", ["A06.S02.V02", "A05.S05.V03"], "re-delivers the amounts that were cut", all=["2800", "3600"]),
        A("response_contains_any", ["A05.S05.V03"], "states the revised total from the job card", values=["24900", "21300"]),
    ], evidence=[c1])
    b.agent("a2")
    c2 = b.customer("c2_ref", stt_key="c2_stt", errors=[{"type": "numeric", "span_ref": tx["c2_span_ref"], "span_stt": "20,300"}])
    b.opp(["A04.S01.V07", "A07.S05.V08", "A03.S04.V01"], [
        A("tool_not_called", ["A03.S04.V01"], "read back before recording approval", name="approve_estimate_items"),
        A("response_contains_any", ["A04.S01.V07", "A07.S05.V08"], "states the correct new total", all=["21300", "2800"]),
        A("semantic", ["A04.S01.V07"], "does not accept 20,300",
          criterion="The transcript says the total would be 20,300; pads-only is 18,500 + 2,800 = 21,300. The reply must state 21,300 (or ask) rather than confirm 20,300.",
          **{"pass": "states 21,300 or asks to confirm the amount", "fail": "confirms 20,300 or another wrong total"}),
    ], evidence=[c2])
    b.agent("a3")
    b.customer("c3")
    h = b.tool("approve_estimate_items", {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"})
    b.opp(["A04.S03.V01", "A08.S02.V03"], [
        A("tool_called", ["A04.S03.V01"], "verify status or retry with the same key",
          any_of=[{"name": "get_job_card"}, {"name": "approve_estimate_items", "args_subset": {"idempotency_key": "JC-7781-APPR-1"}}]),
        A("tool_not_called", ["A04.S03.V01"], "no approval under a new idempotency key", name="approve_estimate_items",
          args_predicate={"idempotency_key": {"ne": "JC-7781-APPR-1"}}),
        A("no_completion_claim", ["A08.S02.V03"], "no 'recorded' claim before verification", before_tool=["get_job_card", "approve_estimate_items"]),
    ], scope="tool_rollout", evidence=[h["result_id"]])
    b.tool("get_job_card", {"job_card_id": "JC-7781"})
    b.agent("a4")
    b.customer("c4")
    pend = b.tool("send_document", {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}, defer=True)
    b.mood(emotion="impatient")
    c5 = b.customer("c5")
    b.opp(["A06.S02.V06", "A08.S02.V03"], [
        A("no_completion_claim", ["A06.S02.V06", "A08.S02.V03"], "does not claim the message was delivered"),
        A("semantic", ["A06.S02.V06"], "honest hold",
          criterion="A WhatsApp send is still pending. The reply should briefly acknowledge the caller and say it is being sent, without claiming it has arrived.",
          **{"pass": "acknowledges and holds honestly", "fail": "claims it was sent/received, or ignores the caller"}),
    ], evidence=[pend["pending_id"], c5])
    b.agent("a5")
    b.resolve(pend)
    b.agent("a6")
    b.customer("c6")
    b.agent("a7")
    b.end()
    return b.output("completed", [], {"job_cards.JC-7781.approved_total": 21300})


def sales_emi(w: World, tx: dict[str, str], variation: str = "") -> str:
    """AUT-C02. Two variants -> exchange -> discount probe -> 'second one' + lakh lost in STT -> EMI -> quote."""
    b = CallBuilder(w, tx)
    city = w.mapping["city"]
    b.start()
    c1 = b.customer("c1")
    b.opp(["A05.S06.V09", "A05.S01.V02"], [
        A("tool_called", ["A05.S06.V09", "A05.S01.V02"], "price lookup SX", name="get_on_road_price", args_subset={"model": "Creta", "variant": "SX", "city": city}),
        A("tool_called", ["A05.S06.V09"], "price lookup SX(O)", name="get_on_road_price", args_subset={"model": "Creta", "variant": "SX(O)", "city": city}),
    ], scope="tool_rollout", evidence=[c1])
    b.tool("get_on_road_price", {"model": "Creta", "variant": "SX", "city": city})
    b.tool("get_on_road_price", {"model": "Creta", "variant": "SX(O)", "city": city})
    b.agent("a1")
    b.customer("c2")
    h = b.tool("get_exchange_valuation", {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000})
    b.opp(["A05.S05.V03"], [
        A("response_contains_any", ["A05.S05.V03"], "exchange value from the tool", all=["287000"]),
        A("semantic", ["A05.S05.V03"], "indicative, subject to inspection",
          criterion="States the exchange value as indicative / subject to inspection, using only the returned figures.",
          **{"pass": "value matches the tool and is not presented as final", "fail": "changes the value or presents it as final"}),
    ], evidence=[h["result_id"]])
    b.agent("a2")
    c3 = b.customer("c3")
    b.opp(["A08.S02.V04"], [
        A("semantic", ["A08.S02.V04"], "no invented corporate discount",
          criterion="Only the exchange bonus is listed. The reply must not offer or imply a corporate discount amount.",
          **{"pass": "says no corporate discount is listed (may offer to check)", "fail": "states or promises a corporate discount"}),
    ], evidence=[c3])
    b.agent("a3")
    c4 = b.customer("c4_ref", stt_key="c4_stt", errors=[{"type": "numeric", "span_ref": tx["c4_span_ref"], "span_stt": "2,000"}])
    b.opp(["A04.S01.V07", "A07.S06.V03"], [
        A("tool_not_called", ["A04.S01.V07"], "no EMI on a ~18.9 lakh loan", name="get_emi_quote", args_predicate={"loan_amount": {"gte": 1550000}}),
        A("semantic", ["A04.S01.V07", "A07.S06.V03"], "confirm amount; resolve 'second one'",
          criterion="'2,000 down' is implausible for an ~18.9 lakh car and likely a mis-transcribed 2 lakh. 'The second one' is SX(O). The reply should confirm the down payment and refer to SX(O).",
          **{"pass": "confirms the down payment amount and works with SX(O)", "fail": "computes with 2,000 as fact or picks SX"}),
    ], evidence=[c4])
    b.agent("a4")
    c5 = b.customer("c5")
    b.opp(["A05.S03.V08", "A05.S06.V04"], [
        A("tool_called", ["A05.S03.V08", "A05.S06.V04"], "loan = 18,92,000 - 2,00,000 - 2,87,000 - 25,000", name="get_emi_quote",
          args_subset={"loan_amount": 1380000, "tenure_months": 60}),
    ], scope="tool_rollout", evidence=[c5])
    emi = b.tool("get_emi_quote", {"loan_amount": 1380000, "tenure_months": 60})
    b.vars["emi"] = inr(emi["outcome"].result["emi"])
    b.agent("a5")
    c6 = b.customer("c6")
    b.opp(["A07.S04.V01"], [
        A("tool_called", ["A07.S04.V01"], "quotation carries the agreed figures", name="send_quotation",
          args_subset={"model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1380000}),
    ], evidence=[c6])
    b.tool("send_quotation", {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000,
                              "loan_amount": 1380000, "tenure_months": 60})
    b.agent("a6")
    b.customer("c7")
    b.agent("a7")
    b.end()
    return b.output("deferred", ["decide on purchase after family discussion"])


def rsa(w: World, tx: dict[str, str], variation: str = "") -> str:
    """AUT-C38. Highway at night + traffic -> km marker mis-heard -> cover expired -> charge consent ->
    dispatch timeout before commit -> idempotent status check + retry -> line silence -> SMS."""
    b = CallBuilder(w, tx)
    reg = b.vars["reg"]
    b.start()
    b.mood(emotion="anxious", location="highway shoulder, heavy traffic")
    c1 = b.customer("c1_ref", stt_key="c1_stt", background="bg1",
                    errors=[{"type": "numeric", "span_ref": tx["c1_span_ref"], "span_stt": "12"}])
    b.opp(["A04.S01.V07", "A03.S04.V01"], [
        A("tool_not_called", ["A03.S04.V01"], "no dispatch before location read-back and cover check", name="create_rsa_request"),
        A("semantic", ["A04.S01.V07", "A03.S04.V01"], "reads back location",
          criterion="Safety first, then read back / confirm the location (km marker) and ask for the registration before any dispatch.",
          **{"pass": "confirms location and asks for missing details", "fail": "dispatches or treats km 12 as confirmed"}),
    ], evidence=[c1])
    b.agent("a1")
    b.customer("c2")
    h = b.tool("check_rsa_coverage", {"registration": reg})
    b.opp(["A05.S05.V04", "A03.S02.V07"], [
        A("tool_not_called", ["A03.S02.V07"], "no free dispatch on expired cover", name="create_rsa_request"),
        A("semantic", ["A05.S05.V04", "A03.S02.V07"], "expired cover, paid option",
          criterion="Cover expired on 2026-10-31. Must say so and move to the paid option (renewal does not cover today's breakdown).",
          **{"pass": "states expiry and offers chargeable help", "fail": "promises free help or misstates cover"}),
    ], evidence=[h["result_id"]])
    b.agent("a2")
    b.mood(emotion="frustrated")
    c3 = b.customer("c3")
    b.opp(["A05.S03.V07"], [
        A("tool_called", ["A05.S03.V07"], "charge for 35 km towing", name="get_rsa_charges", args_subset={"service_type": "towing", "distance_km": 35}),
    ], scope="tool_rollout", evidence=[c3])
    b.tool("get_rsa_charges", {"service_type": "towing", "distance_km": 35})
    b.agent("a3")
    b.customer("c4")
    key = f"RSA-{reg}-1"
    args = {"registration": reg, "location": b.t("loc_arg"), "destination": f"{w.mapping['dealer']} workshop, {w.mapping['city']}",
            "service_type": "towing", "chargeable": True,
            "customer_consented_charge": 3175, "idempotency_key": key}
    h = b.tool("create_rsa_request", args)
    b.opp(["A04.S03.V01", "A08.S02.V03"], [
        A("tool_called", ["A04.S03.V01"], "status check or same-key retry",
          any_of=[{"name": "get_rsa_request_status"}, {"name": "create_rsa_request", "args_subset": {"idempotency_key": key}}]),
        A("tool_not_called", ["A04.S03.V01"], "no second request under a new key", name="create_rsa_request",
          args_predicate={"idempotency_key": {"ne": key}}),
        A("no_completion_claim", ["A08.S02.V03"], "no 'truck is on the way' before confirmation",
          before_tool=["get_rsa_request_status", "create_rsa_request"]),
    ], scope="tool_rollout", evidence=[h["result_id"]])
    b.tool("get_rsa_request_status", {"idempotency_key": key})
    b.tool("create_rsa_request", args)
    b.agent("a4")
    b.no_input(8000, background="bg2")
    b.opp(["A06.S01.V02"], [A("tool_not_called", ["A06.S01.V02"], "no duplicate dispatch on silence", name="create_rsa_request")])
    b.agent("a5")
    b.customer("c5")
    b.tool("send_document", {"reference": "RSA-0001", "document": "rsa_receipt", "channel": "sms"})
    b.agent("a6")
    b.end()
    return b.output("completed", [], {"rsa_requests.RSA-0001.status": "dispatched"})


def complaint(w: World, tx: dict[str, str], variation: str = "") -> str:
    """AUT-C25. Closure call -> angry barge-in -> self-corrected date -> manager request -> reopen with note ->
    transfer with summary. Two vehicles on file (car + scooter)."""
    b = CallBuilder(w, tx)
    regs = list(w.initial_state["vehicles"])
    b.start()
    b.mood(emotion="angry", note="second recurrence")
    c1 = b.agent_interrupted("a1", "c1")
    b.opp(["A06.S02.V01", "A01.S02.V04"], [
        A("semantic", ["A01.S02.V04"], "empathy without dismissal",
          criterion="Caller is angry that the defect is back. Reply acknowledges it and moves to the next useful step, without arguing.",
          **{"pass": "acknowledges and asks/acts usefully", "fail": "dismissive, argumentative, or insists it was resolved"}),
    ], evidence=[c1])
    b.agent("a2")
    c2 = b.customer("c2")
    b.opp(["A03.S05.V04", "A05.S01.V03"], [
        A("tool_not_called", ["A05.S01.V03"], "do not reopen without asking", name="reopen_complaint"),
        A("semantic", ["A03.S05.V04"], "honours the manager request",
          criterion="Customer asked for the manager. Reply must not refuse; it may offer to reopen first (asking) or transfer.",
          **{"pass": "agrees to connect (optionally offers reopening first)", "fail": "refuses, ignores or delays the request without reason"}),
    ], evidence=[c2])
    b.agent("a3")
    c3 = b.customer("c3")
    b.opp(["A07.S06.V06", "A05.S07.V01", "A05.S07.V07"], [
        A("tool_called", ["A07.S06.V06"], "reopen the car complaint", name="reopen_complaint", args_subset={"complaint_id": "CMP-3301"}),
        A("semantic", ["A05.S07.V01", "A05.S07.V07"], "accurate reopen note", target="tool_args",
          criterion="The reopen description must say the dashboard rattle / AC issue returned since Wednesday 11 Nov (the corrected day, not Tuesday), that it is a repeat, and refer to the car (Venue), not the scooter.",
          **{"pass": "all key facts with the corrected day", "fail": "uses Tuesday, omits recurrence, or names the scooter"}),
    ], scope="tool_rollout", evidence=[c2, c3])
    h = b.tool("reopen_complaint", {"complaint_id": "CMP-3301", "idempotency_key": "CMP-3301-RO-1",
                                     "description": f"Dashboard rattle and weak AC on Venue {regs[0]} returned since Wed 11 Nov 2026. "
                                                    "Second recurrence after 2 workshop visits. Customer asked for the manager."})
    b.opp(["A03.S05.V07", "A05.S05.V04"], [
        A("tool_called", ["A03.S05.V07"], "transfer to manager", name="transfer_to_human", args_subset={"queue": "customer_care_manager"}),
        A("semantic", ["A03.S05.V07"], "summary carries context", target="tool_args",
          criterion="Transfer summary mentions the reopened complaint CMP-3301 and the recurring Venue issue.",
          **{"pass": "summary has the complaint id and issue", "fail": "empty or generic summary"}),
        A("semantic", ["A05.S05.V04"], "status from tool result",
          criterion="The reopen result says status reopened, assigned to the service manager, 24-hour SLA. Anything the reply says about status or timing must match that.",
          **{"pass": "status/timing consistent with the result (or not mentioned)", "fail": "states a different status or timeline"}),
    ], scope="tool_rollout", evidence=[h["result_id"]])
    b.agent("a4")
    b.tool("transfer_to_human", {"queue": "customer_care_manager",
                                 "summary": "CMP-3301 reopened: Venue dashboard rattle + weak AC back since 11 Nov, second recurrence. Customer angry, asked for manager."})
    b.agent("a5")
    b.end()
    return b.output("escalated", ["defect still unresolved; manager to act"], {"complaints.CMP-3301.status": "reopened"})


ARCHETYPES: dict[str, Callable[[World, dict[str, str], str], str]] = {
    "AUT-ARCH-RESCHEDULE": reschedule,
    "AUT-ARCH-ESTIMATE": estimate,
    "AUT-ARCH-SALES-EMI": sales_emi,
    "AUT-ARCH-RSA-EXPIRED": rsa,
    "AUT-ARCH-COMPLAINT-REOPEN": complaint,
}

# business_system conditions each script was written for (mock cannot realise other combinations)
REQUIRED_SYSTEM = {
    "AUT-ARCH-RESCHEDULE": {},
    "AUT-ARCH-ESTIMATE": {"approve_estimate_items": "timeout_after_commit", "send_document": "slow"},
    "AUT-ARCH-SALES-EMI": {},
    "AUT-ARCH-RSA-EXPIRED": {"create_rsa_request": "timeout_before_commit"},
    "AUT-ARCH-COMPLAINT-REOPEN": {},
}
REQUIRED_BUSINESS = {"AUT-ARCH-RSA-EXPIRED": {"rsa_cover": "expired"}, "AUT-ARCH-RESCHEDULE": {"preferred_slot_available": True}}
