"""Fictional caller personas (persona/1), drawn by code per call; no production text. Within a batch no name and no combination of driver and
company repeats, and a third person who must agree is only used where the situation needs a decision-maker."""
from __future__ import annotations

import random
from typing import Any

VERSION = "persona/1"
FIRST = {"male": ["Arvind", "Deepak", "Faisal", "Harish", "Imran", "Jagdish", "Karan", "Manoj", "Nitin", "Pankaj", "Sandeep", "Tarun", "Vikas", "Yusuf"],
         "female": ["Anjali", "Bhavna", "Farah", "Geeta", "Kavita", "Meenakshi", "Nazia", "Pallavi", "Renu", "Shalini", "Tanvi", "Usha", "Vandana", "Zoya"]}
LAST = ["Tiwari", "Chauhan", "Ansari", "Gupta", "Maurya", "Pandey", "Siddiqui", "Rastogi", "Bajpai", "Khan", "Dubey", "Saxena", "Nigam", "Kushwaha"]
AGE = ["21-28", "29-38", "39-50", "51-65"]
AREA = ["Gomti Nagar, Lucknow", "Alambagh, Lucknow", "Civil Lines, Kanpur", "a village near Barabanki", "Aliganj, Lucknow", "Unnao town", "Rae Bareli", "Indira Nagar, Lucknow"]
WORK = ["school teacher", "shop owner", "software tester", "bank clerk", "farmer", "nurse", "cab fleet owner", "government office assistant", "college student", "retired railway employee", "interior designer", "pharma sales representative"]
TEMPER = ["patient", "rushed", "irritated", "confused", "suspicious"]
STYLE = ["terse", "terse", "chatty"]
WITH = ["alone", "alone", "with a colleague nearby", "with a young child", "with an elderly parent", "driving with a friend", "in a shop with customers waiting"]
# persona/1 large batches (> 24): more names and jobs; companions spread evenly (a background child repeated in the rated set)
MORE_FIRST = {"male": ["Ashok", "Rizwan", "Gaurav", "Mohit"], "female": ["Ritu", "Sadhna", "Huma", "Poonam"]}
MORE_WORK = ["tailor", "civil contractor", "lab technician", "chartered accountant", "electrician", "homemaker", "travel agent", "lawyer"]
DECISION_DRIVER = "a third person who must agree"
# persona/2 (2026-11-26, FINAL PLAN A6/L4): a Tamil Nadu pool for ta-IN calls (fictional; assumed, not production-derived), so a
# ta-IN caller is never a Lucknow name and area (implausible combination)
POOLS = {"ta-IN": {"NAMES": [("male", "Arun Kumar"), ("male", "Balaji Raman"), ("male", "Dinesh Subramanian"), ("male", "Ganesh Pandian"),
                             ("male", "Karthik Krishnan"), ("male", "Murugan Velu"), ("male", "Prakash Natarajan"), ("male", "Ramesh Sundaram"),
                             ("male", "Saravanan Selvam"), ("male", "Senthil Rajendran"), ("male", "Mohammed Basha"), ("male", "Joseph Fernando"),
                             ("female", "Anitha Raman"), ("female", "Bhuvana Krishnan"), ("female", "Deepa Natarajan"), ("female", "Gayathri Iyer"),
                             ("female", "Kavitha Murthy"), ("female", "Lakshmi Sundaram"), ("female", "Meena Pandian"), ("female", "Priya Subramanian"),
                             ("female", "Revathi Selvam"), ("female", "Sangeetha Rajendran"), ("female", "Fathima Basha"), ("female", "Mary Fernando")],
                   "AREA": ["Anna Nagar, Chennai", "Tambaram, Chennai", "RS Puram, Coimbatore", "a village near Thanjavur", "Madurai town", "Velachery, Chennai", "Salem", "Tiruchirappalli"]}}


def draw(batch: str, n: int, allow_third_party: list[bool] | None = None, language: str | None = None) -> list[dict[str, Any]]:
    P = POOLS.get(language or "", {}); AREA_ = P.get("AREA", AREA)
    rng = random.Random(f"{VERSION}|{batch}" + (f"|{language}" if language in POOLS else ""))
    big = n > len(WORK) * 2
    jobs = WORK + MORE_WORK if big else WORK
    if P:                                    # coherent full names (first name and surname from the same community)
        pairs = list(P["NAMES"]); rng.shuffle(pairs); last = None
    else:
        pairs = [(g, f) for g in FIRST for f in FIRST[g] + (MORE_FIRST[g] if big else [])]; rng.shuffle(pairs); last = rng.sample(LAST, len(LAST))
    if n > min(len(pairs), len(jobs) * 2):
        raise ValueError("batch larger than the persona pool")
    temper = (TEMPER * (n // len(TEMPER) + 1))[:n]; rng.shuffle(temper); work = rng.sample(jobs * 2, n) if n > len(jobs) else rng.sample(jobs, n)
    out = []
    for i in range(n):
        g, f = pairs[i]
        out.append({"version": VERSION if not P else "persona/2", "name": f if last is None else f"{f} {last[i % len(last)]}", "gender": g, "age": rng.choice(AGE), "area": rng.choice(AREA_), "occupation": work[i], "temperament": temper[i],
                    "speaking_style": rng.choice(STYLE), "with": rng.choice(WITH), "third_party_decision": bool((allow_third_party or [False] * n)[i])})
    if big:
        kinds = list(dict.fromkeys(WITH)); ws = (kinds * (n // len(kinds) + 1))[:n]; rng.shuffle(ws)
        for p, w in zip(out, ws):
            p["with"] = w
    return out


def block(p: dict[str, Any]) -> str:
    return (f"WHO THE CUSTOMER IS (fixed, fictional): {p['name']}, {p['gender']}, age {p['age']}, {p['area']}, {p['occupation']}; temperament: {p['temperament']}; "
            f"speaks: {p['speaking_style']}; during the call: {p['with']}. Build the whole situation around this person. "
            + ("" if p["third_party_decision"] else "They decide for themselves: do not make the decision depend on asking a spouse, family member or anyone else.") + "\n")
