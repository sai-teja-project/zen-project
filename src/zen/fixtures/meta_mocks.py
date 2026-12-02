"""Mock catalog + mock author/reviewer handlers for M-META Phase 0 (no model, ₹0). Deterministic programs, NOT catalog content:
every item is status "mock", named "MOCK ...", and can never be approved for use. They exist to exercise the authoring scripts,
validators, compiler, observability page and alarms end to end.

Handlers read req.metadata: {"layer", "item", "mock_mode"}; mock_mode "bad" yields schema failures, literal leaks and empty outputs
so the alarm KATs can fire.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from zen.meta.script_convention import convention_text

MOCK_PROV = {"status": "mock"}


def _p(**kw):
    return {"prov": dict(MOCK_PROV), **kw}


def domain() -> dict:
    return _p(id="automotive", entities=["customer", "vehicle", "appointment", "slot", "job_card", "price", "loan", "test_drive", "kb"],
              models=[{"name": "MockSedan", "brand": "MockBrandA", "type": "car", "variants": [{"name": "base", "price": 900000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1197, "length_mm": 3995}, {"name": "top", "price": 1250000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1197, "length_mm": 3995}]},
                      {"name": "MockSUV", "brand": "MockBrandA", "type": "car", "variants": [{"name": "base", "price": 1400000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1497, "length_mm": 4300}, {"name": "top", "price": 1900000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1497, "length_mm": 4300}]},
                      {"name": "MockHatch", "brand": "MockBrandB", "type": "car", "variants": [{"name": "base", "price": 600000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1197, "length_mm": 3800}, {"name": "top", "price": 820000, "price_basis": "ex_showroom", "price_as_of": "2026-11-01", "fuel": "petrol", "engine_cc": 1197, "length_mm": 3800}]}],
              figure_ranges={"original_estimate": {"lo": 4000, "hi": 30000, "step": 50}, "revised_estimate": {"lo": 5000, "hi": 42000, "step": 50},
                             "labour": {"lo": 800, "hi": 6000, "step": 50}, "parts": {"lo": 1500, "hi": 30000, "step": 50},
                             "insurance": {"lo": 20000, "hi": 70000, "step": 100}, "emi": {"lo": 9000, "hi": 45000, "step": 10},
                             "default": {"lo": 500, "hi": 20000, "step": 50}},
              regulatory_limits={})          # A6: only approved sourced-fact ids; mocks carry none


def _pol(i, kind, text, steps=()):
    return {"id": i, "kind": kind, "text": text, "applies_to_steps": list(steps)}


def use_cases() -> list[dict]:
    return [_p(id="UC-M1", name="MOCK dealer service", business="dealer", channels=["dealer_service_desk"], direction="both",
               sop=["identify vehicle", "verify identity", "act", "confirm"], persona="MOCK calm service advisor",
               policies=[_pol("POL-ID", "identity_gate", "MOCK verify phone before sharing records"),
                         _pol("POL-REF", "refusal", "MOCK no discounts on labour"),
                         _pol("POL-PER", "persona", "MOCK acknowledge complaints before acting")],
               outbound_purpose="MOCK revised estimate approval", evidence="mock"),
            _p(id="UC-M3", name="MOCK dealer sales", business="dealer", channels=["dealer_sales_desk"], direction="inbound",
               sop=["understand need", "price", "finance", "next step"], persona="MOCK helpful sales consultant",
               policies=[_pol("POL-AUTH", "authority_limit", "MOCK no price commitments beyond the list")], evidence="mock")]


def _t(name, can, desc, params, returns, errors=()):
    return _p(name=name, canonical=list(can), description=desc, params=params, returns=returns, errors=list(errors))


def _pa(name, type_, source, depends_on=None, enum=()):
    return {"name": name, "type": type_, "source": source, "depends_on": depends_on, "enum": list(enum)}


def tools() -> list[dict]:
    return [
        _t("get_appointment", ("appointment", "read", "by_vehicle"), "MOCK look up the active appointment", [_pa("registration", "string", "caller")],
           {"appointment_id": "id", "appointment_ref": "ref", "date": "date", "status": "enum:confirmed|pending", "service_type": "enum:periodic|repair"}),
        _t("list_service_slots", ("slot", "list", "by_workshop"), "MOCK open slots for a date",
           [_pa("date", "date", "caller"), _pa("appointment_ref", "ref", "prior_tool", "get_appointment")], {"slot_id": "id", "date": "date", "window": "enum:10-11|14-15"}),
        _t("reschedule_appointment", ("appointment", "update", "by_id"), "MOCK move an appointment",
           [_pa("appointment_id", "string", "record"), _pa("date", "date", "caller"), _pa("note", "text", "agent_content")],
           {"appointment_id": "id", "date": "date", "status": "enum:rescheduled", "confirmation": "id"}, ["SLOT_FULL"]),
        _t("get_estimate", ("job_card", "read", "by_vehicle"), "MOCK job card estimate", [_pa("registration", "string", "record")],
           {"job_card_id": "id", "original_estimate": "amount", "revised_estimate": "amount", "labour": "amount", "parts": "amount"}),
        _t("approve_estimate", ("job_card", "update", "by_id"), "MOCK approve up to a limit",
           [_pa("job_card_id", "string", "record"), _pa("approved_limit", "integer", "caller")], {"job_card_id": "id", "approved_limit": "amount", "status": "enum:approved", "eta": "date"}),
        _t("get_on_road_price", ("price", "read", "by_model"), "MOCK on-road price", [_pa("model", "string", "caller")],
           {"price_ref": "ref", "ex_showroom": "price", "insurance": "amount", "on_road": "price", "valid_till": "date"}),
        _t("get_price_offers", ("price", "list", "by_model"), "MOCK current offers", [_pa("model", "string", "caller")], {"offer_id": "id", "valid_till": "date"}),
        _t("get_emi_quote", ("loan", "quote", "by_price"), "MOCK EMI quote",
           [_pa("price_ref", "ref", "prior_tool", "get_on_road_price"), _pa("tenure_months", "enum", "caller", enum=("36", "60"))],
           {"quote_id": "id", "emi": "amount", "tenure": "enum:36|60", "rate": "enum:9.5|10.5"}),
        _t("book_test_drive", ("test_drive", "create", "by_vehicle"), "MOCK book a test drive", [_pa("model", "string", "caller"), _pa("date", "date", "caller")],
           {"booking_id": "id", "date": "date", "status": "enum:booked"}),
        _t("search_kb", ("kb", "read", "by_query"), "MOCK search the knowledge base", [_pa("query", "text", "agent_content")], {"doc_id": "id", "matches": "int"}),
    ]


def _s(i, phase, kind, **kw):
    return {"id": i, "phase": phase, "kind": kind, **kw}


def _outcomes(action: str):
    return [{"id": "OC-RES", "kind": "resolved", "requires_tools": [action], "caller_private_reason": "MOCK the new day works for {customer_first}", "agent_expected": "confirms the change"},
            {"id": "OC-DEC", "kind": "declined", "caller_private_reason": "MOCK the household cannot spare the car that week", "agent_expected": "accepts and offers a callback"},
            {"id": "OC-ESC", "kind": "escalated", "caller_private_reason": "MOCK wants the manager to waive the charge", "agent_expected": "escalates per policy"}]


def _paths(steps: list[dict], spec: dict[str, tuple[str, set]]) -> list[dict]:
    """one path per outcome (amendment 22): the steps up to the outcome's exit (minus the listed skips), then the close, which requires the exit."""
    out = []
    ids = [x["id"] for x in steps]; close = next(x for x in steps if x["kind"] == "close")
    for oc, (exit_id, skip) in spec.items():
        keep = [x for x in steps[:ids.index(exit_id) + 1] if x["id"] not in skip]; have = {x["id"] for x in keep}
        body = []
        for x in keep:
            y = {**x, "requires": [r for r in x.get("requires", []) if r in have]}
            if y.get("on_error") not in have: y.pop("on_error", None)
            body.append(y)
        out.append({"id": f"P-{oc}", "steps": body + [{**close, "requires": [exit_id]}], "outcomes": [oc], "exits": {oc: exit_id}})
    return out


def scenarios() -> list[dict]:
    m1 = [_s("s1", "opening", "ask_slot", slots=["registration"], concepts=["service"]), _s("s2", "identify", "verify_identity"),
          _s("s3", "gather", "tool_call", tool="get_appointment", reuses=["registration"]),
          _s("s4", "inform", "inform_result", tool="get_appointment", concepts=["service", "slot"]),
          _s("s5", "act", "tool_call", tool="list_service_slots", slots=["date"]),
          _s("s6", "decide", "offer_options", options=2, loop=True, concepts=["slot"]),
          _s("s7", "act", "tool_call", tool="reschedule_appointment", reuses=["registration"], on_error="s6", commitment=True),
          _s("s8", "inform", "inform_result", tool="reschedule_appointment", concepts=["booking"]),
          _s("s9", "inform", "handle_request", off_policy_request="unavailable_info", requested_by="caller"),
          _s("s10", "close", "close")]
    m2 = [_s("o1", "opening", "confirm", slots=["customer_name"], concepts=["estimate"]), _s("o2", "identify", "verify_identity"),
          _s("o3", "gather", "tool_call", tool="get_estimate", reuses=["customer_name"]),
          _s("o4", "inform", "inform_result", tool="get_estimate", compares=["original_estimate", "revised_estimate"], concepts=["estimate"]),
          _s("o5", "decide", "offer_options", options=2, loop=True, concepts=["estimate"]),
          _s("o6", "act", "tool_call", tool="approve_estimate", reuses=["customer_name"], commitment=True),
          _s("o7", "inform", "inform_result", tool="approve_estimate", concepts=["estimate"]),
          _s("o8", "inform", "handle_request", off_policy_request="off_topic", requested_by="caller", grievance=True),
          _s("o9", "close", "close")]
    m3 = [_s("p1", "opening", "ask_slot", slots=["model"], concepts=["variant"]), _s("p2", "gather", "ask_slot", slots=["city_pref"]),
          _s("p3", "gather", "tool_call", tool="get_on_road_price", reuses=["model"]),
          _s("p4", "inform", "inform_result", tool="get_on_road_price", compares=["ex_showroom", "on_road"], concepts=["on-road price"]),
          _s("p5", "act", "tool_call", tool="get_emi_quote", reuses=["model"]),
          _s("p6", "inform", "inform_result", tool="get_emi_quote", concepts=["EMI"]),
          _s("p7", "decide", "offer_options", options=2, loop=True, concepts=["EMI"]),
          _s("p8", "act", "tool_call", tool="book_test_drive", slots=["date"], reuses=["model"], commitment=True),
          _s("p9", "inform", "handle_request", off_policy_request="beyond_authority", requested_by="caller"),
          _s("p10", "close", "close")]
    return [_p(id="SC-M1", use_case_id="UC-M1", name="MOCK reschedule service visit", direction="inbound",
               tools=["get_appointment", "list_service_slots", "reschedule_appointment"], paths=_paths(m1, {"OC-RES": ("s8", set()), "OC-DEC": ("s6", set()), "OC-ESC": ("s9", {"s7", "s8"})}),
               outcomes=_outcomes("reschedule_appointment"), situation_template="ST-M1"),
            _p(id="SC-M2", use_case_id="UC-M1", name="MOCK revised estimate approval", direction="outbound",
               tools=["get_estimate", "approve_estimate"], paths=_paths(m2, {"OC-RES": ("o7", set()), "OC-DEC": ("o5", set()), "OC-ESC": ("o8", {"o6", "o7"})}),
               outcomes=_outcomes("approve_estimate"), situation_template="ST-M2"),
            _p(id="SC-M4", use_case_id="UC-M1", name="MOCK estimate status enquiry", direction="inbound",
               tools=["get_estimate", "approve_estimate"], paths=_paths([dict(x) for x in m2], {"OC-RES": ("o7", set()), "OC-DEC": ("o5", set()), "OC-ESC": ("o8", {"o6", "o7"})}),
               outcomes=_outcomes("approve_estimate"), situation_template="ST-M4"),
            _p(id="SC-M3", use_case_id="UC-M3", name="MOCK price and EMI enquiry", direction="inbound",
               tools=["get_on_road_price", "get_emi_quote", "book_test_drive"], paths=_paths(m3, {"OC-RES": ("p8", set()), "OC-DEC": ("p7", set()), "OC-ESC": ("p9", {"p8"})}),
               outcomes=_outcomes("book_test_drive"), situation_template="ST-M3")]


def templates() -> list[dict]:
    rs = {"OC-RES": "the new day suits {customer_first}", "OC-DEC": "the household needs the car all of next week", "OC-ESC": "wants a waiver only a manager can give"}
    return [_p(id="ST-M1", scenario_id="SC-M1", caller_goal="move the service visit for the {vehicle.model} to a day after the planned one",
               caller_context="the drop-off day clashes with work; registration {vehicle.registration}", outcome_reasons=rs,
               agent_brief="inbound service desk at {dealer}"),
            _p(id="ST-M2", scenario_id="SC-M2", caller_goal="understand why the estimate rose from {job_card.original_estimate}",
               caller_context="expected the bill to stay near the first estimate", outcome_reasons=rs,
               agent_brief="call the owner of {vehicle.registration} to approve the revised estimate"),
            _p(id="ST-M4", scenario_id="SC-M4", caller_goal="ask why the estimate for the {vehicle.model} rose from {job_card.original_estimate}",
               caller_context="saw a message that the job will cost more than first quoted", outcome_reasons=rs, agent_brief="inbound service desk at {dealer}"),
            _p(id="ST-M3", scenario_id="SC-M3", caller_goal="find out the on-road price and monthly instalment for a {vehicle.model}",
               caller_context="comparing options before the festival season", outcome_reasons=rs, agent_brief="inbound sales desk at {dealer}")]


def edges() -> list[dict]:
    return [_p(id="E-M1", from_scenario="SC-M4", to_scenario="SC-M1", customer_reason="MOCK while asking about the estimate, the owner also wants to move the visit",
               direction="inbound", raised_by="customer", evidence="plausible_unobserved", weight=1.0),
            _p(id="E-M2", from_scenario="SC-M1", to_scenario="SC-M4", customer_reason="MOCK asks about the pending estimate",
               direction="inbound", raised_by="customer", evidence="production_observed", evidence_count=3, weight=1.0,
               locale_weights={"hi-IN": {"weight": 1.0, "evidence": "observed", "n_calls": 240},
                               "ta-IN": {"weight": 1.0, "evidence": "borrowed_from_hi_en", "n_calls": 4}}),
            _p(id="E-M3", from_scenario="SC-M2", to_scenario="SC-M1", customer_reason="MOCK mixed-direction edge: the walker must never use it",
               direction="any", raised_by="customer", evidence="plausible_unobserved", weight=5.0)]


def deployments() -> list[dict]:
    return [_p(id="DEP-M-SERVICE", name="MOCK dealer service line", business={"brand": "MockBrandA", "cities": ["{city}"], "hours": "09:00-18:00"},
               use_cases=["UC-M1"], directions=["inbound", "outbound"],
               tools=["get_appointment", "list_service_slots", "reschedule_appointment", "get_estimate", "approve_estimate", "search_kb"],
               kb=[], kb_via_tool=True, policies=[], agent_register=REGISTER, caller_stt_profile=STT_PROFILES["DEP-M-SERVICE"],
               reason="MOCK service desk handles bookings and estimates"),
            _p(id="DEP-M-SALES", name="MOCK dealer sales line", business={"brand": "MockBrandA", "cities": ["{city}"], "hours": "10:00-20:00"},
               use_cases=["UC-M3"], directions=["inbound"], tools=["get_on_road_price", "get_price_offers", "get_emi_quote", "book_test_drive", "search_kb"],
               kb=[], kb_via_tool=True, policies=[], agent_register=REGISTER, caller_stt_profile=STT_PROFILES["DEP-M-SALES"],
               reason="MOCK sales desk handles prices, finance and test drives")]


FACTS = {"DEP-M-SERVICE": ["Workshop open 09:00-18:00 Monday to Saturday", "Service records are looked up by registration"],
         "DEP-M-SALES": ["Showroom open 10:00-20:00 all days", "Finance quotes come from the partner bank"]}
POLS = {"DEP-M-SERVICE": ["POL-ID", "POL-REF", "POL-PER"], "DEP-M-SALES": ["POL-AUTH"]}


REGISTER = {"hi-IN": {"code_mix": "MOCK keeps service, slot, booking, estimate, EMI in English", "colloquial_level": "MOCK everyday spoken Hindi",
                      "script": convention_text("hi-IN")},
            "ta-IN": {"code_mix": "MOCK keeps service, slot, booking, estimate, EMI in English", "colloquial_level": "MOCK everyday spoken Tamil",
                      "script": convention_text("ta-IN")}}
STT_PROFILES = {"DEP-M-SERVICE": {"hi-IN": "mixed", "ta-IN": "mixed"}, "DEP-M-SALES": {"hi-IN": "romanised", "ta-IN": "native"}}


def prompts(bad_zen: bool = False, no_register: bool = False) -> list[dict]:
    out = []; reg = {} if no_register else REGISTER
    for d, facts in FACTS.items():
        pol = " ".join(f"[{p}]" for p in POLS[d]); rtxt = " ".join(f"Register {k}: {v['code_mix']}; {v['colloquial_level']}; {v.get('script', '')}." for k, v in reg.items())
        prod = f"MOCK production prompt. You are the advisor. {rtxt} {' '.join(facts)}. Policies {pol}. Keep answers short and read back numbers. If the caller is silent, prompt again."
        zen = f"MOCK zen prompt. You are the advisor. {rtxt} {' '.join(facts)}. Policies {pol}." + (" Be brief." if bad_zen else "")
        for kind, text in (("production_prompt", prod), ("zen_prompt", zen)):
            out.append(_p(deployment_id=d, kind=kind, version=1, text=text, business_facts=facts, policies=POLS[d], agent_register=reg, frozen=True,
                          sha256=hashlib.sha256(text.encode()).hexdigest()))
    return out


def locale_phrasing(locale: str) -> dict:
    if locale == "hi-IN":
        return {"locale": "hi-IN", "fractions": {"1.5": ["डेढ़"], "2.5": ["ढाई"], "1.25": ["सवा"]},
                "gender_forms": {"will_do": {"male": "कर दूँगा", "female": "कर दूँगी"}},
                "cities": [{"name": "MockNagar", "state": "Uttar Pradesh", "reg_prefix": "UP99", "dealers": ["MOCK Awadh Dealer"]}],
                "colloquial": {"cost": {"formal": "व्यय", "colloquial": "खर्चा"}}}
    return {"locale": "ta-IN", "fractions": {"0.5": ["அரை"]},
            "cities": [{"name": "MockPuram", "state": "Tamil Nadu", "reg_prefix": "TN99", "dealers": ["MOCK Kaveri Dealer"]}],
            "colloquial": {"cost": {"formal": "செலவினம்", "colloquial": "செலவு"}}}


def coverage_rows() -> list[dict]:
    return [{"segment": "MOCK dealer service", "function": f"MOCK function {i}", "status": "partial", "volume_rank": i,
             "evidence": [{"kind": "llm_proposal", "detail": "MOCK"}]} for i in range(1, 6)]


LAYERS = {"coverage_map": coverage_rows, "domain": lambda: [domain()], "use_cases": use_cases, "tools": tools, "scenarios": scenarios, "situation_templates": templates,
          "unobserved_transitions": lambda: [e for e in edges() if e["evidence"] == "plausible_unobserved"], "deployments": deployments,
          "prompts": prompts, "locale_phrasing": lambda: [locale_phrasing("hi-IN"), locale_phrasing("ta-IN")]}


def _bad(layer: str, i: int, item: dict) -> str:
    if i % 3 == 0: return "{not json"                                     # schema failure (unparseable)
    if i % 3 == 1: return ""                                              # empty output
    x = json.loads(json.dumps(item))
    if layer == "situation_templates": x["caller_goal"] = "drive to Lucknow with 18500 rupees on Friday"   # literal leaks
    else: x.pop(next(k for k in x if k != "prov"), None)                  # missing required field
    return json.dumps(x, ensure_ascii=False)


def author(req, cfg: dict[str, Any]) -> dict[str, Any]:
    md = req.metadata or {}; layer, i = md.get("layer"), int(md.get("item", 0))
    items = LAYERS[layer](); item = items[i % len(items)]
    if md.get("mock_mode") == "bad" or cfg.get("mode") == "bad": return {"text": _bad(layer, i, item)}
    return {"text": json.dumps(item, ensure_ascii=False)}


def reviewer(req, cfg: dict[str, Any]) -> dict[str, Any]:
    md = req.metadata or {}
    if md.get("mock_mode") == "reject" or cfg.get("mode") == "reject":
        return {"text": json.dumps({"verdict": "reject", "reasons": ["MOCK reviewer: implausible business detail"], "realism": 2})}
    return {"text": json.dumps({"verdict": "accept", "reasons": [], "semantic_overlaps": [], "realism": 4})}


def labeller(req, cfg: dict[str, Any]) -> dict[str, Any]:
    raise RuntimeError("production labelling is local only; no model labeller exists")
