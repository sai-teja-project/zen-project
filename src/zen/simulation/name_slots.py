"""name-slots/1 (owner, 2026-11-27). Person names in situations are slots, filled per call from the call language's name pool.

Slots: {customer} {customer_first} {customer_last} (the plan persona), {person_k} {person_k_first} {person_x_last} (other people:
relatives, neighbours, staff; gender recorded in the situation's `name_slots`), {agent} (the agent persona).
Lexicons below list the names found in the stored situations (scripts/slot_names.py) so a test can prove none is left."""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any

FEMALE = set("""Sunita Vandana Kavita Zoya Neha Renu Usha Geeta Tanvi Shalini Farah Meenakshi Anjali Nazia Pallavi Ritika Pooja Swati Meena
Huma Sadhna Poonam Ritu Bhavna Priya Divya Lakshmi Kavitha""".split())
MALE = set("""Rakesh Karan Manoj Sandeep Faisal Deepak Rizwan Nitin Arvind Yusuf Rohit Vikas Mohit Tarun Sumit Imran Pankaj Aditya Rajesh Sameer
Jagdish Mahesh Harish Kabir Gaurav Manish Suresh Karthik Senthil Vignesh""".split())
FIRST_NAMES = FEMALE | MALE
SURNAMES = set("""Verma Pandey Ansari Chauhan Rastogi Dubey Tiwari Bajpai Maurya Khan Saxena Kushwaha Gupta Siddiqui Nigam Mehra Sharma
Malhotra Yadav Srivastava Mishra Singh""".split())
SLOT = re.compile(r"\{(customer(?:_first|_last)?|person_\d+(?:_first)?|person_x_last|agent)\}")


def _pool(language: str) -> dict[str, list[tuple[str, str]]]:
    """gender -> [(first, last)] for the language; Tamil names come as full names, Hindi from first-name and surname lists."""
    from zen.simulation import persona as P
    if language in P.POOLS:
        out: dict[str, list[tuple[str, str]]] = {"male": [], "female": []}
        for g, full in P.POOLS[language]["NAMES"]:
            f, _, l = full.partition(" "); out.setdefault(g, []).append((f, l))
        return out
    return {g: [(f, l) for i, f in enumerate(P.FIRST[g] + P.MORE_FIRST.get(g, [])) for l in [P.LAST[i % len(P.LAST)]]] for g in ("male", "female")}


def values(situation: dict, language: str, persona: dict | None, key: str, agent: str | None = None) -> dict[str, str]:
    """Slot -> name for one call: the customer from the plan persona (or the pool), others from the pool by gender, all distinct."""
    pool = _pool(language); used = set(); out: dict[str, str] = {}
    h = lambda tag: int(hashlib.sha256(f"name-slots/1|{key}|{tag}".encode()).hexdigest()[:8], 16)
    cust = (persona or {}).get("name")
    if cust:
        f, _, l = cust.partition(" ")
    else:
        g = (persona or {}).get("gender") or (situation.get("name_slots") or {}).get("customer")
        if g not in ("male", "female"): g = "male"
        f, l = pool[g][h("customer") % len(pool[g])]
    out.update({"customer": f"{f} {l}".strip(), "customer_first": f, "customer_last": l or f}); used.add(f)
    for slot, g in sorted((situation.get("name_slots") or {}).items()):
        if not slot.startswith("person_") or g not in ("male", "female"): continue
        cand = [x for x in pool.get(g, pool["male"]) if x[0] not in used] or pool.get(g, pool["male"])
        pf, pl = cand[h(slot) % len(cand)]; used.add(pf)
        out.update({slot: f"{pf} {pl}".strip(), f"{slot}_first": pf})
    others = [x for x in pool["male"] + pool["female"] if x[1] and x[1] != out["customer_last"]]
    out["person_x_last"] = others[h("x_last") % len(others)][1] if others else out["customer_last"]
    out["agent"] = agent or "the agent"
    return out


def fill(obj: Any, vals: dict[str, str]) -> Any:
    s = json.dumps(obj, ensure_ascii=False)
    s = SLOT.sub(lambda m: json.dumps(vals.get(m.group(1), m.group(0)), ensure_ascii=False)[1:-1], s)
    return json.loads(s)


def unfilled(obj: Any) -> list[str]:
    return sorted(set(SLOT.findall(json.dumps(obj, ensure_ascii=False))))
