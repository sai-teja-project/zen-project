"""meta-world/1: per-call world state for a compiled path, in three synced views (sandbox_state, agent_view, caller_view) plus the
hidden ground truth. Generic over the tools' declared return kinds; no situation hard-codes a figure.

Folds in amendment 17 (GOLD-T5 post-run fix 1, parked uncertified): prices vary per call inside the model's variant band
(+/- domain.price_tolerance), every amount is drawn per call, the diversity signature covers prices AND amounts, and an exhausted
draw space is a loud failure (WorldDiversityError), never a silent collision. Its 20 failing tests were an environment leak from
importing scripts/v2_run.py in a test; nothing here imports v2_run.

Caller-facing text is rendered from slot templates whose values come from the sandbox records after variation and ID remapping,
so a figure in the caller's situation can only be a figure in the records (GOLD-T5 009: 18,500 in the situation vs 23,125 in the record).
"""
from __future__ import annotations

import datetime as dt
import random
import re
import string
from typing import Any

from zen.meta.schemas import Domain, LocalePack, RuntimeContext, Scenario, SituationTemplate, ToolSpec

VERSION = "meta-world/1"
SLOT = re.compile(r"\{([a-z_]+)(?:\.([a-z_]+))?(?::([+-]?\d+))?\}")


class WorldDiversityError(Exception):
    pass


def _rid(rng: random.Random, prefix: str) -> str:
    return f"{prefix}-{''.join(rng.choice(string.digits) for _ in range(6))}"


def _round(v: float, step: int) -> int:
    return int(round(v / step) * step)


def _reg(rng: random.Random, prefix: str) -> str:
    return f"{prefix}{''.join(rng.choice(string.ascii_uppercase) for _ in range(2))}{rng.randint(1000, 9999)}"


def bind_locale(pack: LocalePack, rng: random.Random) -> dict[str, Any]:
    city = rng.choice(pack.cities)
    cg, ag = rng.choice(["male", "female"]), rng.choice(["male", "female"])
    cf = rng.choice(pack.first_names[cg]); af = rng.choice([n for n in pack.first_names[ag] if n != cf] or pack.first_names[ag])
    return {"city": city.name, "state": city.state, "reg_prefix": city.reg_prefix, "dealer": rng.choice(city.dealers) if city.dealers else "",
            "customer_first": cf, "customer_last": rng.choice(pack.surnames) if pack.surnames else "", "customer_gender": cg,
            "agent": af, "agent_gender": ag, "names": [cf, af]}


def _value(kind: str, field: str, rng: random.Random, ctx: dict) -> Any:
    dom: Domain = ctx["domain"]
    if kind == "id": return _rid(rng, field.split("_")[0][:3].upper())
    if kind == "ref": return _rid(rng, "REF")
    if kind == "date": return (ctx["call_date"] + dt.timedelta(days=rng.randint(1, 6))).isoformat()
    if kind == "price":
        m = ctx["model"]; lo, hi = min(m.prices()), max(m.prices()); t = dom.price_tolerance
        return _round(rng.uniform(lo * (1 - t), hi * (1 + t)), 1000)
    if kind == "amount":
        r = dom.figure_ranges.get(field) or dom.figure_ranges.get("default")
        if not r: raise ValueError(f"no figure range for amount field {field}")
        return _round(rng.uniform(r.lo, r.hi), r.step)
    if kind.startswith("enum:"): return rng.choice(kind[5:].split("|"))
    if kind == "slots":
        days = [(ctx["call_date"] + dt.timedelta(days=d)).isoformat() for d in range(1, 8)]
        return [{"date": d, "window": w} for d in days for w in rng.sample(["10:00-11:00", "11:00-12:00", "14:00-15:00", "16:00-17:00"], 2)]
    if kind == "int": return rng.randint(1, 9)
    if kind == "registration": return ctx["vehicle"]["registration"]
    if kind == "model": return ctx["vehicle"]["model"]
    if kind == "bool": return rng.choice([True, False])
    raise ValueError(f"unsupported return type {kind!r} for field {field}: the world cannot generate it (LES-059)")


def _preload_record_keys(screen: dict, state: dict, used: list[str], tools: dict[str, ToolSpec]) -> None:
    """amendment 20: an outbound call is about records the dealer holds, so their keys are on screen: every *_id a path tool reads by or
    takes from records, with the sandbox value. Decided by code from the tool contracts, never from what a scenario claims, and the
    same for every outcome (the screen at call start cannot depend on how the call ends)."""
    ents = [state[k] for k in ["customer"] + [k for k in state if k != "customer"] if isinstance(state.get(k), dict)]
    for name in dict.fromkeys(used):
        t = tools[name]
        for p in t.params:
            if not (p.name.endswith("_id") and (p.source == "record" or t.canonical[1] == "read")): continue
            v = next((e[p.name] for e in ents if p.name in e), None)
            if isinstance(v, str) and v and not v.startswith("<"): screen.setdefault(p.name, v)


def signature(state: dict[str, Any]) -> tuple:
    """every price and amount in the records (sorted): two worlds with the same signature share their figures."""
    nums: list[int] = []

    def walk(x, k=""):
        if isinstance(x, dict):
            for kk, v in x.items(): walk(v, kk)
        elif isinstance(x, list):
            for v in x: walk(v, k)
        elif isinstance(x, (int, float)) and not isinstance(x, bool) and k in state.get("_figure_fields", ()):
            nums.append(int(x))
    walk({k: v for k, v in state.items() if k != "_figure_fields"})
    return tuple(sorted(nums))


def _render(t: str, vals: dict[str, Any], call_date: dt.date, missing: list[str]) -> str:
    def rep(m):
        a, b, off = m.group(1), m.group(2), m.group(3)
        if a == "date" and off is not None: return (call_date + dt.timedelta(days=int(off))).isoformat()
        v = vals.get(a)
        if b is not None: v = v.get(b) if isinstance(v, dict) else None
        if v is None: missing.append(m.group(0)); return m.group(0)
        return f"{v:,}" if isinstance(v, int) and v >= 1000 else str(v)
    return SLOT.sub(rep, t)


def build(scenario: Scenario, path, tools: dict[str, ToolSpec], domain: Domain, pack: LocalePack, template: SituationTemplate,
          outcome_id: str, seed: int, call_date: dt.date, taken: set | None = None, tries: int = 60, direction: str | None = None,
          deployment: Any = None) -> dict[str, Any]:
    taken = taken if taken is not None else set()
    for k in range(tries):
        w = _build_once(scenario, path, tools, domain, pack, template, outcome_id, random.Random(seed * 1009 + k), call_date, direction, deployment)
        if not w["signature"] or tuple(w["signature"]) not in taken:
            w["draw"] = k; return w
    raise WorldDiversityError(f"world-diversity: all {tries} draws for {scenario.id} collide with the batch (space exhausted)")


def _build_once(scenario, path, tools, domain, pack, template, outcome_id, rng, call_date, direction, deployment) -> dict[str, Any]:
    b = bind_locale(pack, rng)
    model = rng.choice([m for m in domain.models if m.variants] or domain.models)
    vehicle = {"model": model.name, "brand": model.brand, "registration": _reg(rng, b["reg_prefix"])}
    ctx = {"domain": domain, "model": model, "call_date": call_date, "vehicle": vehicle}
    customer = {"customer_id": _rid(rng, "CUS"), "name": f"{b['customer_first']} {b['customer_last']}".strip(), "phone": f"9{rng.randint(10**8, 10**9 - 1)}",
                "city": b["city"]}
    state: dict[str, Any] = {"customer": customer, "vehicle": vehicle, "_figure_fields": set()}
    results, args, errors, same = {}, {}, {}, {}
    used = [s.tool for s in path.steps if s.tool]
    for name in dict.fromkeys(used):
        t = tools[name]; ent = t.canonical[0]
        n = 2 if t.canonical[1] == "list" else 1
        recs = []
        for _ in range(n):
            r = {f: _value(kind, f, rng, ctx) for f, kind in t.returns.items()}
            state["_figure_fields"].update(f for f, kind in t.returns.items() if kind in ("price", "amount"))
            recs.append(r)
        state.setdefault(ent, recs[0] if n == 1 else recs)
        results[name] = recs[0] if n == 1 else {"items": recs}
        if n > 1: same[name] = {"items": [r.get(next(iter(r))) for r in recs], "referred": 1}
    slots = {"registration": vehicle["registration"], "customer_name": customer["name"], "phone": customer["phone"]}
    target = call_date + dt.timedelta(days=rng.choice([1, 2, 3]))
    for name in dict.fromkeys(used):
        t = tools[name]; a = {}
        for p in t.params:
            if p.type == "ref": a[p.name] = next((v for v in (results.get(p.depends_on) or {}).values() if isinstance(v, str) and v.startswith("REF-")), None)
            elif p.type == "date": a[p.name] = target.isoformat(); slots[p.name] = target.isoformat()
            elif p.name in slots: a[p.name] = slots[p.name]
            elif p.source == "record":
                ent = state.get(tools[name].canonical[0]) or {}
                a[p.name] = (ent.get(p.name) if isinstance(ent, dict) else None) or next((v for e in state.values() if isinstance(e, dict) for k, v in e.items() if k == p.name), None) or _rid(rng, p.name[:3].upper())
            elif p.enum: a[p.name] = rng.choice(p.enum)
            elif p.type == "integer": a[p.name] = rng.randint(1, 5)
            else: a[p.name] = f"<{p.name}>"
        args[name] = a
    for s in path.steps:
        if s.on_error and s.tool and tools[s.tool].errors: errors[s.tool] = rng.choice(tools[s.tool].errors)
    rel = [w for w, offs in pack.relative_days.items() if (target - call_date).days in offs]
    oc = next(o for o in scenario.outcomes if o.id == outcome_id)
    fraction = None
    if pack.fractions:
        amt_fields = [(s, f) for s in path.steps if s.kind == "inform_result" for f, k in tools[s.tool].returns.items() if k == "amount"]
        if amt_fields:
            s, f = amt_fields[0]; frac, forms = next(iter(pack.fractions.items()))
            val = int(float(frac) * 1000); r = domain.figure_ranges.get(f) or domain.figure_ranges.get("default")
            if r and r.lo <= val <= r.hi:
                results[s.tool][f] = val; (state[tools[s.tool].canonical[0]])[f] = val
                fraction = {"step": s.id, "value": val, "form": f"{forms[0]} thousand", "field": f}
    comparisons = {}
    for s in path.steps:
        if s.compares:
            vals = {f: next((r.get(f) for r in results.values() if isinstance(r, dict) and f in r), None) for f in s.compares}
            nums = {k: v for k, v in vals.items() if isinstance(v, (int, float))}
            if len(nums) >= 2:
                hi_ = max(nums, key=nums.get); comparisons[s.id] = {"values": nums, "larger": hi_, "difference": max(nums.values()) - min(nums.values())}
    choices = {s.id: rng.randrange(s.options) for s in path.steps if s.kind == "offer_options"}
    truth = {"call_date": call_date.isoformat(), "target_date": target.isoformat(), "relative_day_word": rel[0] if rel else None,
             "slots": slots, "tool_results": results, "tool_args": args, "business_errors": errors, "outcome": {"id": oc.id, "kind": oc.kind},
             "same_kind_entities": same, "comparisons": comparisons, "choices": choices, "agent_gender": b["agent_gender"],
             "identity": {"registration": vehicle["registration"], "phone": customer["phone"]}, "fraction_amount": fraction,
             "caller_facts": [f"vehicle {vehicle['model']} {vehicle['registration']}"]}
    figure_fields = state.pop("_figure_fields")
    sig = signature({**state, "_figure_fields": figure_fields})
    vals = {"customer_first": b["customer_first"], "customer": customer["name"], "agent": b["agent"], "city": b["city"], "dealer": b["dealer"],
            "vehicle": vehicle, "customer_rec": customer, **{k: v for k, v in state.items() if isinstance(v, dict)}}
    for k, v in state.items():
        if isinstance(v, list) and v and isinstance(v[0], dict): vals[k] = v[0]
    missing: list[str] = []
    caller_view = {"name": customer["name"], "gender": b["customer_gender"], "city": b["city"], "phone": customer["phone"], "vehicle": dict(vehicle),
                   "goal": _render(template.caller_goal, vals, call_date, missing), "context": _render(template.caller_context, vals, call_date, missing),
                   "planned_outcome": {"id": oc.id, "kind": oc.kind, "private_reason": _render(template.outcome_reasons.get(oc.id, oc.caller_private_reason), vals, call_date, missing)},
                   "date_intent": {"day_offset": (target - call_date).days, "say_as": rel[0] if rel else None},
                   "knows": {k: v for k, v in state.items() if k in ("vehicle",)}}
    if fraction: caller_view["say_amount_as"] = {"field": fraction["field"], "form": fraction["form"]}
    direction = direction or scenario.direction
    on_screen = [{"customer": customer["name"], "phone": customer["phone"], "vehicle": vehicle["model"], "registration": vehicle["registration"]}] if direction == "outbound" else []
    if direction == "outbound": _preload_record_keys(on_screen[0], state, used + [t for t in scenario.tools if t in tools], tools)
    rc = RuntimeContext(date_time=f"{call_date.isoformat()} 11:00", direction=direction,
                        outbound_purpose=(getattr(deployment, "name", "") and _render(template.agent_brief, vals, call_date, missing)) if direction == "outbound" else "-",
                        caller_id=customer["phone"], language=pack.locale, records=on_screen)
    agent_view = {"agent_name": b["agent"], "agent_gender": b["agent_gender"], "dealer": b["dealer"], "city": b["city"],
                  "brief": _render(template.agent_brief, vals, call_date, missing), "runtime_context": rc.model_dump(), "tools": sorted(tools)}
    return {"binding": b, "sandbox_state": state, "agent_view": agent_view, "caller_view": caller_view, "truth": truth,
            "signature": list(sig), "unfilled_slots": sorted(set(missing)), "runtime_context": rc}
