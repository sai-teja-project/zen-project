"""sampling-frame/1 (FINAL PLAN A4 addition, L1-L4). Catalog-only structural frame, condition placement rules, pairwise
coverage cells and caller sampling, all seeded and recorded in the manifest.

L1 frame: every EXECUTABLE composite >= 1 call and every executable catalog scenario >= 2 calls; units come only from
   registries/domains/automotive/catalog.yaml (never invented). A unit is executable when one archetype's catalog_scenarios
   cover all its scenarios; the others are listed as blocked with the missing scenarios. Beyond the floor, calls are
   weighted by use case x direction from the production aggregates (call-mix/1 code-only aggregate, production_aggregates/call_mix_v1.json: direction
   outbound 0.737 / inbound 0.209; use case AUT-01 0.332, AUT-02 0.025, AUT-05 0.014, AUT-04 0.003, AUT-06 0.003,
   'other' 0.623). Unknown cells: uniform, with a floor per use case.
L2 conditions: <= 3 per call, >= 2 turns apart; entity faults only on entity turns, cut-offs only on agent replies longer
   than one sentence (gate); target clean share of checkpoints 30% +/- 5 (planner steers by the ledger's running share).
   Fault type per use case: hotspot entities are NOT measured -> uniform over eligible conditions (recorded as assumed).
L3 pairwise covering: each in-scope sub-axis x use case (where the exposure map has a step), x direction, x language >= 1.
L4 caller: traits / environment / code-mix sampled from configs/sampling/automotive_all.yaml with its constraints
   (that file says 'planning defaults, not measured call-mix frequencies' -> every caller dimension recorded as assumed)."""
from __future__ import annotations

import hashlib
import json
import random
from functools import lru_cache
from typing import Any

import yaml

VERSION = "sampling-frame/1"
UC_FLOOR = 0.05            # per executable use case, before renormalisation (unknown -> uniform with this floor)


def _root():
    from zen.paths import PROMPTS
    return PROMPTS.parent


@lru_cache(maxsize=1)
def catalog() -> dict[str, Any]:
    return yaml.safe_load((_root() / "registries/domains/automotive/catalog.yaml").read_text())


@lru_cache(maxsize=1)
def production() -> dict[str, Any]:
    from zen.engine.call_mix import fields                    # call-mix/1: code-only aggregate (production_labels/ retired)
    return {k: {c: x for c, x in v.items() if not c.startswith("_")} for k, v in fields().items()}


def _uc(sid: str) -> str:
    return sid.split("-S")[0]


@lru_cache(maxsize=1)
def frame() -> dict[str, Any]:
    from zen.registries.domain import load_scenarios
    from zen.simulation.grounding_preflight import package_ready      # package-readiness/1: never plan an unready package
    arch = load_scenarios("automotive"); ready = {a for a in arch if package_ready(a)["ready"]}
    cov = {a: set(v.catalog_scenarios or []) for a, v in arch.items() if a in ready}
    unready = {a: set(v.catalog_scenarios or []) for a, v in arch.items() if a not in ready}
    cat = catalog(); scen = {s["id"]: {**s, "use_case": u["id"]} for u in cat["use_cases"] for s in u["scenarios"]}
    def best(need: set[str], direction: str | None = None) -> str | None:
        ok = [a for a in sorted(cov) if need <= cov[a] and (direction is None or arch[a].direction == direction)]   # never change the catalog's direction
        return min(ok, key=lambda a: (len(cov[a]), a)) if ok else None        # tightest covering archetype
    units, blocked = [], []
    for c in cat["composites"]:
        need = set(c["scenarios"]); a = best(need, c.get("direction"))
        if a: units.append({"unit": c["id"], "kind": "composite", "floor": 1, "archetype": a, "scenarios": c["scenarios"], "flow": c["flow"],
                            "use_case": _uc(c["scenarios"][0]), "direction": c.get("direction") or arch[a].direction})
        else: blocked.append({"unit": c["id"], "kind": "composite", "reason": ("covering package awaits the owner's approval of its catalogue rules"
                              if any(need <= v for v in unready.values()) else ("no executable archetype covers " + ", ".join(sorted(need - set().union(*cov.values()))))
                              if need - set().union(*cov.values()) else f"covering archetype has the other direction (catalog: {c.get('direction')})")})
    for sid, s in sorted(scen.items()):
        a = best({sid}, s.get("direction"))
        if a: units.append({"unit": sid, "kind": "scenario", "floor": 2, "archetype": a, "scenarios": [sid], "flow": s["name"],
                            "use_case": s["use_case"], "direction": s.get("direction") or arch[a].direction})
        else: blocked.append({"unit": sid, "kind": "scenario", "reason": f"covering archetype has the other direction (catalog: {s.get('direction')})" if any(sid in v for v in cov.values())
                              else "covering package awaits the owner's approval of its catalogue rules" if any(sid in v for v in unready.values())
                              else "no executable archetype has this catalog scenario"})
    return {"version": VERSION, "units": units, "blocked": blocked,
            "counts": {"composites_total": len(cat["composites"]), "composites_executable": sum(u["kind"] == "composite" for u in units),
                       "scenarios_total": len(scen), "scenarios_executable": sum(u["kind"] == "scenario" for u in units)}}


def cell_weights() -> dict[str, Any]:
    """use case x direction weights for calls beyond the floor, with provenance per factor."""
    f = frame(); prod = production(); pd = {k: v["share"] for k, v in prod["direction"].items() if k in ("inbound", "outbound")}
    pu = {k: v["share"] for k, v in prod["use_case"].items() if k != "other"}
    cells = sorted({(u["use_case"], u["direction"]) for u in f["units"]}); ucs = sorted({c[0] for c in cells})
    w_uc = {u: max(pu.get(u, 0.0), UC_FLOOR) for u in ucs}; z = sum(w_uc.values()); w_uc = {u: v / z for u, v in w_uc.items()}
    zd = sum(pd.values()); w_d = {d: v / zd for d, v in pd.items()}
    raw = {f"{u}|{d}": w_uc[u] * w_d[d] for u, d in cells}; z = sum(raw.values())
    return {"weights": {k: v / z for k, v in raw.items()},
            "provenance": {"direction": "production (358 automotive calls, 2 labellers, agreement 0.905)",
                           "use_case": {u: ("production" if pu.get(u, 0) >= UC_FLOOR else f"floor {UC_FLOOR} (production share {pu.get(u, 0)} or unknown)") for u in ucs},
                           "note": "'other' (0.623 of production calls) has no catalog use case and is not sampled"}}


def floor_units() -> list[dict[str, Any]]:
    """The floor, expanded: composites once, scenarios twice, in catalog order (deterministic)."""
    out = []
    for u in frame()["units"]:
        out += [dict(u, floor_k=k + 1) for k in range(u["floor"])]
    return out


def pick_unit(k: int, seed: int, done: dict[str, int]) -> dict[str, Any]:
    """Call k's frame unit: the next unfilled floor unit, else a weighted draw over use case x direction (seeded)."""
    for u in floor_units():
        if done.get(u["unit"], 0) < u["floor_k"]:
            return dict(u, why="floor")
    cw = cell_weights()["weights"]; rng = random.Random(f"{seed}|frame|{k}")
    cell = rng.choices(sorted(cw), weights=[cw[c] for c in sorted(cw)])[0]; uc, d = cell.split("|")
    cand = [u for u in frame()["units"] if u["use_case"] == uc and u["direction"] == d]
    return dict(rng.choice(cand), why=f"weighted {cell}")


# ---- L4 caller sampling (configs/sampling/automotive_all.yaml); every dimension is recorded as assumed
def caller(seed: int, plan_id: str, archetype: str) -> dict[str, Any]:
    cfg = yaml.safe_load((_root() / "configs/sampling/automotive_all.yaml").read_text())
    rng = random.Random(f"{seed}|caller|{plan_id}")
    for _ in range(50):
        traits = {k: rng.choice(v) for k, v in cfg["customer_traits"].items()}
        env_name = rng.choice(sorted(cfg["environment_profiles"])); env = {k: rng.choice(v) for k, v in cfg["environment_profiles"][env_name].items()}
        emo = rng.choice(cfg["initial_emotion"])
        flat = {"customer.initial_emotion": emo, **{f"customer.traits.{k}": v for k, v in traits.items()}, **{f"environment.{k}": v for k, v in env.items()}}
        bad = False
        for c in cfg.get("constraints") or []:
            if all(flat.get(k) == v for k, v in c["when"].items()) and any(flat.get(k) in v for k, v in c["forbid"].items()):
                bad = True; break
        if not bad:
            return {"traits": traits, "environment": {"profile": env_name, **env}, "initial_emotion": emo,
                    "calibration": {k: "assumed" for k in ["traits", "environment", "initial_emotion", "code_mixing_style"]}}
    raise ValueError("no caller sample satisfies the constraints")
