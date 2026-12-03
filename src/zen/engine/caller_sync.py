"""caller-view-sync/1 (GOLD-T1b item 0, owner 2026-11-29). The caller's view is built AFTER record variation and ID remap, from the
same authoritative sandbox records the agent's tools read. zen-v3 GOLD-T1 discarded the remap/variation maps and showed the caller the
situation's pre-remap texts, so the caller's car, registration, IDs, city and amounts could differ from the sandbox.

- `synced_view(sit, world, valmap)`: the customer view with the call's id/value map applied to every text, plus `your_records`: the
  caller's own records read from world.initial_state (name, city, branch, vehicle model + registration, booking / appointment /
  job-card / complaint / bill ids, their amounts and dates). A third party gets only the account holder's name.
- `mismatches(view, state, sit)`: the pre-flight check. Every vehicle model, registration, record id, city, branch, customer name,
  amount and date the view states must equal the sandbox. Designed exceptions (grounding_exceptions: a wrong identifier the caller
  misremembers, or one it does not hold) and beliefs marked untrue are exempt. Any mismatch blocks the call before spend.
"""
from __future__ import annotations

import json
import re
from typing import Any

VERSION = "caller-view-sync/1"
ID_RX = re.compile(r"\b[A-Z]{2,5}-\d{3,}\b|\b[A-Z]{2}\d{1,2}[A-Z]{1,3}\d{3,4}\b")
DATE_RX = re.compile(r"\b20\d\d-\d\d-\d\d\b")
AMT_RX = re.compile(r"(?<![\w-])\d{1,3}(?:,\d{2,3})+(?!\d)|(?<![\w-])\d{4,7}(?![\w-])")
OWN = {"bookings": ("model", "variant", "on_road_price", "amount_paid", "balance_due", "status"),
       "appointments": ("registration", "date", "window", "service_type", "status"),
       "job_cards": ("registration", "original_estimate", "promised_delivery", "status"),
       "complaints": ("registration", "issue", "status"),
       "bills": ()}


def canon(s: Any) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(s).upper())


def _holder(state: dict) -> tuple[str | None, dict]:
    cs = state.get("customers") or {}
    for k, v in cs.items():
        if isinstance(v, dict): return k, v
    return None, {}


def caller_records(sit, state: dict) -> dict[str, Any]:
    """The caller's own records, read from the sandbox state (the agent's tools read the same dict)."""
    cid, cust = _holder(state); ctx = state.get("context") or {}
    if (getattr(sit, "recipient", None) or {}).get("answered_by") == "third_party":
        return {"account_holder_name": cust.get("name"), "note": "you are not the account holder; you know their name and what they told you"}
    exc = {canon(e.get("identifier", "")): e for e in getattr(sit, "grounding_exceptions", None) or []}
    unknown = {k for k, e in exc.items() if e.get("kind") == "unknown_to_customer"}
    r: dict[str, Any] = {"your_name_on_the_account": cust.get("name"), "customer_id": cid, "city": ctx.get("city"),
                         "dealer_branch": ctx.get("dealer")}
    mine = set(cust.get("vehicles") or []) or set((state.get("vehicles") or {}).keys())
    r["your_vehicles"] = [{"registration": reg, "model": v.get("model")} for reg, v in (state.get("vehicles") or {}).items()
                          if isinstance(v, dict) and reg in mine and canon(reg) not in unknown]
    for coll, keys in OWN.items():
        recs = state.get(coll) or {}
        if not isinstance(recs, dict): continue
        rows = []
        for rid, rec in recs.items():
            if not isinstance(rec, dict) or canon(rid) in unknown: continue
            if rec.get("registration") and rec["registration"] not in mine: continue
            rows.append({"id": rid, **{k: rec[k] for k in keys if k in rec}})
        if rows: r[coll] = rows
    wrong = [e for e in getattr(sit, "grounding_exceptions", None) or [] if e.get("kind") == "wrong_identifier"]
    if wrong:
        r["what_you_remember_differently"] = [f"you remember it as {e.get('identifier')} ({e.get('reason', '')})" for e in wrong]
    r["note"] = "these are on your documents and messages; you may not remember every detail exactly, and you only say what you need"
    return {k: v for k, v in r.items() if v not in (None, [], "")}


def _inr(n: int) -> str:
    s = str(n)
    if len(s) <= 3: return s
    head, tail = s[:-3], s[-3:]; parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    return ",".join(([head] if head else []) + parts) + "," + tail


def apply_map(text: str, mp: dict[str, str]) -> str:
    """one map step: ids/plates (substring), names/cities/models (whole word), amounts in plain, Indian or Western comma style."""
    if not mp: return text
    from zen.simulation.author_mode import remap_plates
    nums = {k: v for k, v in mp.items() if k.isdigit()}
    ids = {k: v for k, v in mp.items() if k not in nums and re.search(r"\d", k) and re.search(r"[A-Za-z]", k)}
    words = {k: v for k, v in mp.items() if k not in ids and k not in nums}
    if ids:
        rx = re.compile("|".join(map(re.escape, sorted(ids, key=len, reverse=True)))); text = rx.sub(lambda m: ids[m.group(0)], text)
    if words:
        rx = re.compile(r"(?<![\w])(" + "|".join(map(re.escape, sorted(words, key=len, reverse=True))) + r")(?![\w])")
        text = rx.sub(lambda m: words[m.group(0)], text)
    if nums:
        def amt(m):
            a = m.group(0); n = a.replace(",", "")
            if n not in nums: return a
            new = int(nums[n])
            if "," not in a: return str(new)
            return _inr(new) if re.search(r"\d,\d\d,", a) or a.count(",") == 1 and len(a.split(",")[0]) <= 2 and len(n) > 5 else f"{new:,}"
        text = AMT_RX.sub(amt, text)
    return remap_plates(text, mp)


def derived_map(orig: dict, new: dict) -> dict[str, str]:
    """figure-check/1 root cause (owner 2026-12-03, item 2): a situation text states DERIVED figures (refund = paid - deduction) computed from the ORIGINAL records; record
    variation changes the base amounts and the value map rewrites those, but not the derived ones (refund 22,500 stayed while the sandbox refund became 30,375). For each record
    pair (same collection, same position) and each pair of numeric fields, a derived value of the original that is not itself a stored number maps to the same derivation
    on the new record. A derived value claimed by two different new values is dropped (ambiguous)."""
    import itertools
    out: dict[str, set[str]] = {}
    base_orig = {int(x) for x in re.findall(r"(?<![\w.-])\d{3,9}(?![\w.-])", json.dumps(orig, ensure_ascii=False))}
    for coll, recs in (orig or {}).items():
        nrecs = (new or {}).get(coll)
        if coll == "context" or not isinstance(recs, dict) or not isinstance(nrecs, dict): continue
        for (_, r0), (_, r1) in zip(recs.items(), nrecs.items()):
            if not (isinstance(r0, dict) and isinstance(r1, dict)): continue
            f0 = {k: v for k, v in r0.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0 and isinstance(r1.get(k), (int, float))}
            for (ka, a), (kb, b) in itertools.permutations(f0.items(), 2):
                a1, b1 = r1[ka], r1[kb]
                for v0, v1 in ((a - b, a1 - b1), (a + b, a1 + b1)):
                    if v0 > 0 and v0 == int(v0) and int(v0) not in base_orig and v1 > 0 and v1 == int(v1) and int(v0) != int(v1) and int(v0) >= 100:
                        out.setdefault(str(int(v0)), set()).add(str(int(v1)))
    return {k: next(iter(v)) for k, v in out.items() if len(v) == 1}


def synced_view(sit, world, maps) -> dict[str, Any]:
    from zen.simulation.author_mode import CITIES
    from zen.simulation.situation import customer_view
    v = customer_view(sit); v.pop("your_account_facts", None); t = json.dumps(v, ensure_ascii=False)
    for mp in (maps if isinstance(maps, list) else [maps]):
        t = apply_map(t, mp)
    dm = derived_map(getattr(world, "_orig_state", None) or {}, world.initial_state)       # derived figures follow the base amounts (figure-check/1)
    if dm: t = apply_map(t, dm)
    orig = getattr(world, "_orig_state", None) or {}       # a text plate with another RTO prefix (persona-language override): map by
    pairs = list(zip(list((orig.get("vehicles") or {})), list((world.initial_state.get("vehicles") or {}))))   # series+number
    PL = re.compile(r"\b[A-Z]{2}\d{1,2}([A-Z]{1,3}\d{3,4})\b")
    for m in set(PL.findall(t)):
        hit = [new for old, new in pairs if old.endswith(m)]
        if len(hit) == 1:
            t = re.sub(rf"\b[A-Z]{{2}}\d{{1,2}}{re.escape(m)}\b", lambda x, h=hit[0]: x.group(0) if x.group(0) == h else h, t)
    ctx = world.initial_state.get("context") or {}          # a stored situation text may name another city / branch of the pool
    for cty, dlr, _ in [x for L in CITIES.values() for x in L]:
        if ctx.get("dealer") and dlr != ctx["dealer"]: t = t.replace(dlr, ctx["dealer"])
        if ctx.get("city") and cty != ctx["city"]: t = re.sub(rf"(?<![\w]){re.escape(cty)}(?![\w])", ctx["city"], t)
    v = json.loads(t)
    v["your_records"] = caller_records(sit, world.initial_state)
    return v


def _vocab(state: dict, language: str) -> tuple[set, set, set]:
    from zen.simulation.author_mode import CARS, CITIES
    cities = {c for L in CITIES.values() for c, _, _ in L}; dealers = {d for L in CITIES.values() for _, d, _ in L}
    return set(CARS), cities, dealers


def mismatches(view: dict, state: dict, sit, orig: dict | None = None) -> list[str]:
    """pre-flight: the view's vehicle models, registrations/ids, city, branch, name, amounts and dates vs the sandbox."""
    exempt = {canon(e.get("identifier", "")) for e in getattr(sit, "grounding_exceptions", None) or []}
    v = dict(view); v["beliefs"] = [b for b in v.get("beliefs") or [] if not (isinstance(b, dict) and b.get("true_in_world") is False)]
    v.pop("what_you_remember_differently", None)
    if isinstance(v.get("your_records"), dict):
        v["your_records"] = {k: x for k, x in v["your_records"].items() if k != "what_you_remember_differently"}
    txt = json.dumps(v, ensure_ascii=False); sb = json.dumps(state, ensure_ascii=False); sbc = canon(sb)
    cars, cities, dealers = _vocab(state, getattr(sit, "language", ""))
    ctx = state.get("context") or {}; _, cust = _holder(state); out = []
    for m in dict.fromkeys(ID_RX.findall(txt)):
        if canon(m) not in sbc and canon(m) not in exempt: out.append(f"id {m}: not in the sandbox records")   # ids: always strict
    sb_models = set(re.findall(r'"model": "([^"]+)"', sb))
    wb = lambda c, x: re.search(rf"(?<![\w]){re.escape(c)}(?![\w])", x)
    for c in sorted(cars):
        if wb(c, txt) and not wb(c, sb): out.append(f"vehicle model {c}: sandbox has {sorted(sb_models)}")
    for c in sorted(cities):
        if re.search(rf"(?<![\w]){re.escape(c)}(?![\w])", txt) and c != ctx.get("city"): out.append(f"city {c}: sandbox city is {ctx.get('city')}")
    for d in sorted(dealers):
        if d in txt and d != ctx.get("dealer"): out.append(f"branch {d}: sandbox branch is {ctx.get('dealer')}")
    third = (getattr(sit, "recipient", None) or {}).get("answered_by") == "third_party"
    rn = (v.get("your_records") or {}).get("your_name_on_the_account") or (v.get("your_records") or {}).get("account_holder_name")
    if rn and rn != cust.get("name"): out.append(f"customer name {rn}: sandbox name is {cust.get('name')}")
    pn = (str(v.get("persona") or "").split(",")[0]).strip()
    if pn and not third and cust.get("name") and pn.split()[0] not in str(cust.get("name")):
        out.append(f"customer name {pn}: sandbox name is {cust.get('name')}")
    # amounts and dates: a value of the ORIGINAL records that is not in the final sandbox is stale (a caller's own budget, never a
    # record, is not a record value); without the original state, every amount must be a sandbox value
    nums_of = lambda x: {int(y) for y in re.findall(r"(?<![\w.-])\d{3,9}(?![\w.-])", x)}
    sb_nums = nums_of(sb); og = json.dumps(orig, ensure_ascii=False) if orig is not None else None
    og_nums = nums_of(og) if og else None
    for a in dict.fromkeys(AMT_RX.findall(txt)):
        n = int(a.replace(",", ""))
        if 1900 <= n <= 2100 and "," not in a: continue          # a year
        if n in sb_nums or canon(a) in exempt: continue
        if og_nums is None or n in og_nums: out.append(f"amount {a}: not in the sandbox records")
    for d in dict.fromkeys(DATE_RX.findall(txt)):
        if d not in sb and (og is None or d in og): out.append(f"date {d}: not in the sandbox records")
    return out
