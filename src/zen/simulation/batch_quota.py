"""batch-quota/1: diversity quotas for a batch plan; checked before any spend. A situation type is (package, sorted planned targets)."""
from __future__ import annotations

import math
import random
from collections import Counter

REGIONS = [{"city": c, "dealer": d, "reg_prefix": r} for c, d, r in (("Lucknow", "Awadh Motors", "UP32"), ("Kanpur", "Ganga Auto", "UP78"), ("Jaipur", "Aravali Motors", "RJ14"), ("Indore", "Malwa Wheels", "MP09"),
           ("Patna", "Magadh Motors", "BR01"), ("Bhopal", "Tal Autohub", "MP04"), ("Ranchi", "Chhota Nagpur Cars", "JH01"))]
AGENTS = [("Rohit", "male"), ("Neha", "female"), ("Sameer", "male"), ("Pooja", "female"), ("Aditya", "male"), ("Ritika", "female"), ("Kabir", "male"), ("Swati", "female")]
TEMPERS = ["rushed", "confused", "irritated", "chatty", "cooperative"]
SECOND = "PX.SECOND_INTENT"


def assign(name: str, n: int) -> list[dict]:
    """Deterministic rotation: every list is cycled after one shuffle, so shares are even."""
    def cyc(xs, k):
        r = random.Random(f"batch-quota/1|{name}|{k}"); xs = list(xs); r.shuffle(xs); out = [xs[i % len(xs)] for i in range(n)]; return out
    R, A, T = cyc(REGIONS, "region"), cyc(AGENTS, "agent"), cyc(TEMPERS, "temper")
    return [{"region": {**R[i], "agent_names": [A[i][0]]}, "agent_gender": A[i][1], "temperament": T[i]} for i in range(n)]


def problems(calls: list[dict], slots: list[dict]) -> list[str]:
    n, p = len(calls), []
    ty = Counter((c["package"], tuple(sorted(t for t in c["targets"] if t != SECOND))) for c in calls)
    need = 20 if n >= 20 else n
    if len(ty) < need: p.append(f"{len(ty)} situation types; {need} needed")
    p += [f"{k[0]} {k[1]}: {v} calls, at most 2" for k, v in ty.items() if v > 2]
    if sum(SECOND in c["targets"] for c in calls) < math.ceil(.3 * n): p.append("fewer than 30% of calls have a second intent or tangent")
    k = min(n, len(TEMPERS))
    if len({s["temperament"] for s in slots}) < k: p.append("caller temperaments not rotated")
    if len({s["region"]["city"] for s in slots}) < min(n, 5): p.append("cities not rotated")
    if len({s["region"]["agent_names"][0] for s in slots}) < min(n, 5) or len({s["agent_gender"] for s in slots}) < 2: p.append("agent name/gender not rotated")
    return p
