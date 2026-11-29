"""Per-decision-point taxonomy annotation for review pages (turn-annotation/1, 2026-11-22). Read-only: assembles what the
pipeline already recorded; never credits anything new.

A decision point is a boundary event (recognised customer input, tool result, silence) after which the agent must act.
For each, every sub-axis that reached any stage is listed with the furthest stage it reached:
  structural   its structural preconditions hold here (zen.evaluation.discovery.candidates; deterministic)
  shortlisted  its contract triggers fired here (discovery/2 shortlist)
  assessed     discovery judged it (applicable / measurable, with the reasons)
  proposed     discovery proposed it as an opportunity (decision, required behaviour)
  rejected     rejected by deterministic verification or mutation qualification (with the reason)
  qualified    a benchmark item was exported here (the only stage that counts as coverage)"""
from __future__ import annotations

from typing import Any

RANK = {"structural": 0, "shortlisted": 1, "assessed": 2, "proposed": 3, "rejected": 4, "qualified": 5}


def taxonomy_names() -> dict[str, tuple[str, str]]:
    from zen.registries.taxonomy import load_taxonomy
    return {s.id: (a.id + " " + a.name.strip(), s.name.strip()) for a in load_taxonomy().axes for s in a.sub_axes}


def annotate(trace, downstream: dict[str, Any] | None) -> dict[str, list[dict[str, Any]]]:
    from zen.evaluation.discovery import candidates
    names = taxonomy_names()
    out: dict[str, dict[str, dict[str, Any]]] = {}

    def put(b, sa, level, detail=""):
        cur = out.setdefault(b, {}).get(sa)
        if cur is None or RANK[level] >= RANK[cur["level"]]:
            out[b][sa] = {"sub_axis": sa, "axis": names.get(sa, ("", ""))[0], "name": names.get(sa, ("", sa))[1],
                          "level": level, "detail": detail}

    for c in candidates(trace):
        for sa in c["candidates"]:
            put(c["boundary_event_id"], sa, "structural")
    disc = (downstream or {}).get("discovery") or {}
    hard = (downstream or {}).get("hardened") or {}
    for s in disc.get("shortlist") or []:
        put(s["boundary_event_id"], s["sub_axis_id"], "shortlisted", "triggers: " + ", ".join(s.get("matched_triggers") or []))
    for a in disc.get("assessments") or []:
        if a.get("boundary_event_id") and a.get("sub_axis_id"):
            put(a["boundary_event_id"], a["sub_axis_id"], "assessed",
                f"applicable={a.get('applicable')}: {a.get('applicability_reason') or ''} | measurable={a.get('measurable')}: {a.get('measurability_reason') or ''}")
    for p in disc.get("proposed") or []:
        put(p["boundary_event_id"], p["sub_axis_id"], "proposed", f"{p.get('decision', '')} | required: {p.get('required', '')}")
    for r in disc.get("rejected_by_verification") or []:
        p = r.get("opportunity") or r
        if isinstance(p, dict) and p.get("boundary_event_id"):
            put(p["boundary_event_id"], p["sub_axis_id"], "rejected", "verification: " + "; ".join(r.get("problems") or [str(r.get("status", ""))]))
    for r in hard.get("rejected_by_mutation") or []:
        p = r.get("opportunity") or {}
        if p.get("boundary_event_id"):
            put(p["boundary_event_id"], p["sub_axis_id"], "rejected", f"mutation qualification: {r.get('status', '')}")
    exported = {(c.get("boundary"), c.get("sub_axis_id")) for c in (downstream or {}).get("checkpoints") or []}
    for p in hard.get("verified") or []:
        lvl = "qualified" if (p["boundary_event_id"], p["sub_axis_id"]) in exported else "rejected"
        put(p["boundary_event_id"], p["sub_axis_id"], lvl,
            (p.get("required") or "") if lvl == "qualified" else "passed mutation qualification but not exported (source trace not eligible)")
    return {b: sorted(v.values(), key=lambda x: (-RANK[x["level"]], x["sub_axis"])) for b, v in out.items()}
