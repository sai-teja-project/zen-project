"""meta-transitions/1: the transition registry and the composition walker. Code never invents a composition: it walks only APPROVED
edges. Constraints (M-META COMPOSITIONS): same customer/vehicle/state through the chain (one world per CallInfo); an outbound call
has one business purpose and every later scenario is raised by the customer; chain length is sampled from the production
distribution; no cross-business chain without a shared channel; cross-use-case only inside one deployment (amendment A1);
plausible-unobserved edges are capped; edges that keep failing the naturalness audit are demoted.
"""
from __future__ import annotations

import random
from typing import Any

from zen.meta.schemas import Composition, Scenario, TransitionEdge, UseCase

VERSION = "meta-transitions/2"
UNOBSERVED_CAP = 0.25          # proposed: at most 25% of compiled chains may use a plausible-unobserved edge (owner to confirm)
DEMOTE_AFTER = 3               # naturalness audit failures before an edge is demoted


def approved(edges: list[TransitionEdge]) -> list[TransitionEdge]:
    return [e for e in edges if e.prov.status == "approved" and e.audit_failures < DEMOTE_AFTER]


def demote(e: TransitionEdge) -> TransitionEdge:
    st = "demoted" if e.audit_failures + 1 >= DEMOTE_AFTER else e.prov.status
    return e.model_copy(update={"audit_failures": e.audit_failures + 1, "prov": e.prov.model_copy(update={"status": st}) if st == "demoted" else e.prov})


def edge_problems(e: TransitionEdge, sc: dict[str, Scenario], uc: dict[str, UseCase]) -> list[str]:
    out = []
    if e.from_scenario not in sc or e.to_scenario not in sc: return [f"{e.id}: unknown scenario"]
    a, b = uc[sc[e.from_scenario].use_case_id], uc[sc[e.to_scenario].use_case_id]
    if a.business != b.business and not (e.shared_channel and e.shared_channel in a.channels and e.shared_channel in b.channels):
        out.append(f"{e.id}: cross-business ({a.business}->{b.business}) without a shared channel")
    if not e.customer_reason.strip(): out.append(f"{e.id}: no customer reason")
    return out


def walk(start: str, direction: str, edges: list[TransitionEdge], sc: dict[str, Scenario], uc: dict[str, UseCase], rng: random.Random,
         length_dist: dict[int, float], deployment_use_cases: set[str], allow_unobserved: bool = True) -> Composition:
    """sample a chain length from the production distribution and walk approved edges from `start`."""
    lens, ws = zip(*sorted(length_dist.items()))
    n = rng.choices(lens, ws)[0]
    chain, used = [start], []
    ok = approved(edges)
    while len(chain) < n:
        cur = chain[-1]
        cand = [e for e in ok if e.from_scenario == cur and e.to_scenario not in chain and e.direction in (direction, "any")
                and sc[e.to_scenario].use_case_id in deployment_use_cases and not edge_problems(e, sc, uc)
                and (allow_unobserved or e.evidence == "production_observed")
                and (direction == "inbound" or e.raised_by == "customer")
                and sc[e.to_scenario].direction == direction]          # meta-transitions/2: every scenario valid for the call's direction
        if not cand: break
        e = rng.choices(cand, [max(c.weight, 1e-9) for c in cand])[0]
        chain.append(e.to_scenario); used.append(e.id)
    ucs = {sc[s].use_case_id for s in chain}
    kind = "single" if len(chain) == 1 else "within_use_case" if len(ucs) == 1 else "cross_use_case"
    return Composition(kind=kind, direction=direction, scenarios=chain, edges=used)


def composition_problems(c: Composition, edges: list[TransitionEdge], sc: dict[str, Scenario], deployment_use_cases: set[str]) -> list[str]:
    ok = {e.id: e for e in approved(edges)}; out = []
    if len(c.edges) != len(c.scenarios) - 1: out.append("composition edges do not link its scenarios")
    for i, eid in enumerate(c.edges):
        e = ok.get(eid)
        if not e: out.append(f"edge {eid} is not an approved edge"); continue
        if (e.from_scenario, e.to_scenario) != (c.scenarios[i], c.scenarios[i + 1]): out.append(f"edge {eid} does not join {c.scenarios[i]}->{c.scenarios[i+1]}")
        if c.direction == "outbound" and e.raised_by != "customer": out.append(f"edge {eid}: a later scenario on an outbound call must be raised by the customer")
    for s in c.scenarios:
        if sc[s].use_case_id not in deployment_use_cases: out.append(f"{s}: use case outside the deployment")
    if c.direction == "outbound" and sc[c.scenarios[0]].direction != "outbound": out.append("outbound call must open on its business purpose")
    return out


def direction_problems(c: Composition, sc: dict[str, Scenario]) -> list[str]:
    """meta-transitions/2 (owner 2026-12-01: SC-M1 inbound was chained with SC-M2 outbound): every scenario in a chain must be valid
    for the call's direction."""
    return [f"{s}: {sc[s].direction} scenario in a {c.direction} call (mixed-direction chain)" for s in c.scenarios if sc[s].direction != c.direction]


def unobserved_share(comps: list[Composition], edges: list[TransitionEdge]) -> float:
    ev = {e.id: e.evidence for e in edges}
    multi = [c for c in comps if c.edges]
    return round(sum(1 for c in multi if any(ev.get(x) == "plausible_unobserved" for x in c.edges)) / len(multi), 3) if multi else 0.0
