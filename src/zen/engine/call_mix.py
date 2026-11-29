"""call-mix/1 (owner pre-B4 3, 2026-11-29): use case, direction and outcome shares from the CODE-ONLY production aggregate
(registries/linguistic/production_aggregates/call_mix_v1.json). Replaces every use of production_labels_automotive_v1.json, which was
built by sending production text to external models (incident, 2026-11-23). 'unclear' calls are excluded and the rest renormalised;
the unclear share is reported, not hidden."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

F = Path(__file__).resolve().parents[3] / "registries/linguistic/production_aggregates/call_mix_v1.json"


@lru_cache(maxsize=1)
def fields() -> dict:
    d = json.loads(F.read_text()); out = {}
    for k, v in d["fields"].items():
        known = {c: x for c, x in v.items() if c != "unclear"}; tot = sum(x["share"] for x in known.values()) or 1.0
        out[k] = {c: {"share": round(x["share"] / tot, 3), "n": x["n"]} for c, x in known.items()}
        out[k]["_unclear_share"] = v.get("unclear", {}).get("share", 0.0)
    return out


def calls() -> int:
    return json.loads(F.read_text())["calls"]
