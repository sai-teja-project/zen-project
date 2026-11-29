"""world-consistency/1 (owner, 2026-11-26). Checks a call's world before any spend:
  - no two-wheeler in a car archetype's records (all v2 archetypes are car archetypes);
  - a record's `type` matches its model's vehicle type;
  - a record's variant is one the domain knows for that model (where the domain lists variants);
  - a model price field (ex_showroom / on_road / price) is within the model's known range (+/- price_tolerance).
Returns problems (empty = consistent)."""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

VERSION = "world-consistency/1"
PRICE_KEYS = ("ex_showroom", "on_road", "price", "vehicle_price")


@lru_cache(maxsize=1)
def models() -> dict[str, Any]:
    from zen.paths import PROMPTS
    return yaml.safe_load((PROMPTS.parent / "registries/domains/automotive/vehicle_models.yaml").read_text())


def plate_issues(state: Any) -> list[str]:
    """region/2: every plate carries the dealer city's state code (TN in Tamil Nadu, UP in Lucknow...)."""
    import json, re
    from zen.simulation.author_mode import CITIES
    city = ((state or {}).get("context") or {}).get("city")
    rto = next((r for L in CITIES.values() for c, _, r in L if c == city), None)
    if not rto:
        return []
    plates = set(re.findall(r"\b([A-Z]{2})\d{1,2}[A-Z]{1,3}\d{3,4}\b", json.dumps(state, ensure_ascii=False)))
    return [f"plate state {p} does not match the dealer city {city} ({rto[:2]})" for p in sorted(plates) if p != rto[:2]]


def issues(state: Any) -> list[str]:
    M = models(); mm = M["models"]; tol = float(M.get("price_tolerance", 0.15)); out = plate_issues(state)
    def walk(x, path=""):
        if isinstance(x, dict):
            m = x.get("model") if isinstance(x.get("model"), str) else None
            if m:
                spec = mm.get(m)
                if spec is None:
                    out.append(f"{path}: unknown model {m!r}")
                else:
                    if spec["type"] != "car":
                        out.append(f"{path}: {m} is a {spec['type']} in a car archetype's records")
                    if x.get("type") and x["type"] != spec["type"]:
                        out.append(f"{path}: {m} recorded as type {x['type']!r}, but it is a {spec['type']}")
                    vs = spec.get("variants") or {}
                    if x.get("variant") and vs and x["variant"] not in vs:
                        out.append(f"{path}: {m} has no variant {x['variant']!r} in the domain")
                    for k in PRICE_KEYS:
                        if isinstance(x.get(k), (int, float)) and vs:
                            lo, hi = min(vs.values()) * (1 - tol), max(vs.values()) * (1 + tol) * (1.2 if k == "on_road" else 1)
                            if not lo <= x[k] <= hi:
                                out.append(f"{path}: {m} {k} {x[k]} outside the model's range {int(lo)}-{int(hi)}")
            for k, v in x.items(): walk(v, f"{path}/{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x): walk(v, f"{path}[{i}]")
        elif isinstance(x, str) and x in mm and mm[x]["type"] != "car":
            out.append(f"{path}: {x} is a {mm[x]['type']} in a car archetype's records")
    walk(state)
    return out



# ---- world-checks/2 (owner Phase B review, 2026-11-28)
def brand_issues(state: dict, prompt: str) -> list[str]:
    from zen.simulation.author_mode import MAKE, brand_of
    import json as _j, re as _re
    br = brand_of(prompt); models = set(_re.findall(r'"model": "([^"]+)"', _j.dumps(state, ensure_ascii=False)))
    return [f"dealer brand {br} but the records hold a {m} ({MAKE[m]})" for m in sorted(models) if br and MAKE.get(m) and MAKE[m] != br]


def bill_issues(state: dict) -> list[str]:
    """a disputed / final bill must be above the quote it is disputed against."""
    out = []
    def walk(o):
        if isinstance(o, dict):
            q = next((o[k] for k in ("quoted_total", "estimate_total", "quote", "original_estimate", "quoted") if isinstance(o.get(k), (int, float))), None)
            b = next((o[k] for k in ("bill_total", "final_total", "invoice_total", "billed_total", "total") if isinstance(o.get(k), (int, float))), None)
            if q is not None and b is not None and b <= q and any(x in o for x in ("dispute", "disputed", "lines", "line_items")):
                out.append(f"bill {b} is not above the quote {q}")
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(state); return out


def figure_signature(state: dict) -> tuple:
    import json as _j, re as _re
    return tuple(sorted(int(x) for x in _re.findall(r'"(?:amount|total|original_estimate|price|quoted_total|bill_total)[a-z_]*": (\d+)',
                                                     _j.dumps(state, ensure_ascii=False)) if int(x) >= 100))



def booking_issues(state: dict) -> list[str]:
    """owner B3 review 8: on_road_price - loan_disbursed - amount_paid = balance_due."""
    out = []
    def walk(o, k=""):
        if isinstance(o, dict):
            if all(isinstance(o.get(x), int) for x in ("on_road_price", "amount_paid", "balance_due")):
                want = max(0, o["on_road_price"] - (o.get("loan_disbursed") or 0) - o["amount_paid"])
                if want != o["balance_due"]: out.append(f"{k}: balance_due {o['balance_due']} != on_road {o['on_road_price']} - loan {o.get('loan_disbursed') or 0} - paid {o['amount_paid']} ({want})")
            for kk, v in o.items(): walk(v, kk)
        elif isinstance(o, list):
            for v in o: walk(v, k)
    walk(state); return out
