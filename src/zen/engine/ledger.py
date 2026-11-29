"""Persistent run state: attempts, accepted calls, three separate coverage systems, yield statistics."""
from __future__ import annotations

import collections
import json
from pathlib import Path
from typing import Any


class RunLedger:
    def __init__(self, path: Path):
        self.path = path
        self.d: dict[str, Any] = json.loads(path.read_text()) if path.exists() else {"rounds": 0, "attempts": [], "accepted": [], "inflight": [], "status": "new"}

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.d, ensure_ascii=False, indent=1, default=str)); tmp.replace(self.path)

    # ---- coverage systems (computed from accepted calls only; one parent call counts once per sub-axis)
    def business(self) -> dict[str, Any]:
        calls = collections.Counter(a["scenario"] for a in self.d["accepted"])
        outs = collections.defaultdict(set); trans = collections.Counter()
        for a in self.d["accepted"]:
            outs[a["scenario"]].add(a["outcome"]); trans[a["tool_path"]] += 1
        # Allocation counts (archetype the call was planned for) are kept apart from REALISED catalogue coverage, which
        # comes only from executed, committed tool evidence (zen.evaluation.business_path).
        rs, rt, comp = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
        pend = esc = unk = 0
        for a in self.d["accepted"]:
            bp = a.get("business_path") or {}
            rs.update(bp.get("realised_scenarios", [])); rt.update(" -> ".join(x) for x in bp.get("realised_transitions", []))
            comp[a["scenario"]][bp.get("composition_realisation", "unknown")] += 1
            o = bp.get("outcomes") or {}
            pend += bool(o.get("pending")); esc += bool(o.get("escalations")); unk += bool(o.get("unknown_outcome_actions"))
        return {"calls_per_scenario": dict(calls), "outcomes_per_scenario": {k: sorted(v) for k, v in outs.items()},
                "distinct_tool_paths": len(trans),
                "realised": {"scenarios": dict(rs), "transitions": dict(rt), "composition_realisation": {k: dict(v) for k, v in comp.items()},
                             "calls_with_pending_followup": pend, "calls_with_escalation": esc, "calls_with_unknown_outcome_action": unk}}

    def population(self) -> dict[str, Any]:
        """How the accepted calls were selected. Coverage-conditioned calls are oversampled on purpose."""
        c = collections.Counter(a.get("selection", "natural_population") for a in self.d["accepted"])
        n = sum(c.values()) or 1
        return {"selection": dict(c), "coverage_conditioned_share": round((n - c.get("natural_population", 0) - c.get("exploration", 0)) / n, 3),
                "note": "not representative of production call frequencies when coverage_conditioned_share > 0"}

    def evaluation(self) -> dict[str, Any]:
        per = collections.defaultdict(set); per_lang = collections.defaultdict(lambda: collections.defaultdict(set)); fam = collections.defaultdict(set)
        for a in self.d["accepted"]:
            for s in set(a["verified_sub_axes"]):
                per[s].add(a["trace_id"]); per_lang[s][a["language"]].add(a["trace_id"]); fam[s].add(a["family"])
        return {"parents_per_sub_axis": {k: len(v) for k, v in per.items()},
                "parents_per_sub_axis_language": {k: {l: len(v) for l, v in d.items()} for k, d in per_lang.items()},
                "families_per_sub_axis": {k: len(v) for k, v in fam.items()}}

    def diversity(self) -> dict[str, Any]:
        acc = self.d["accepted"]
        return {"languages": dict(collections.Counter(a["language"] for a in acc)), "modes": dict(collections.Counter(a["mode"] for a in acc)),
                "outcomes": dict(collections.Counter(a["outcome"] for a in acc)), "directions": dict(collections.Counter(a["direction"] for a in acc)),
                "phenomena": dict(collections.Counter(p for a in acc for p in a.get("phenomena", [])))}

    # ---- yield statistics for the planner
    def yields(self) -> dict[str, Any]:
        att = collections.Counter(); acc = collections.Counter(); real = collections.Counter(); tok = []
        for a in self.d["attempts"]:
            att[a["scenario"]] += 1
            if a.get("accepted"):
                acc[a["scenario"]] += 1
        for a in self.d["accepted"]:
            for s in set(a["verified_sub_axes"]):
                real[(a["scenario"], s)] += 1
            tok.append(a.get("tokens", 0))
        return {"attempts": att, "accepted": acc, "realised": real, "tokens_per_accepted": (sum(tok) / len(tok)) if tok and sum(tok) else None}


# ---- v2 coverage ledger (FINAL PLAN A4): accepted v2 calls and their designed items, per sub-axis and language
class V2Ledger:
    """{"calls": [{trace_id, language, archetype, plan_id, outcome_planned, outcome, items: [{sub_axis, boundary}], cost_usd,
    stage_costs}], "rejected": [{plan_id, gate, reasons}]}. Coverage counts at most max_items_per_call items per call and sub-axis."""

    def __init__(self, path: Path):
        self.path = path
        self.d: dict[str, Any] = json.loads(path.read_text()) if path.exists() else {"version": "v2-ledger/1", "calls": [], "rejected": [], "batches": 0}

    def save(self) -> None:
        tmp = self.path.with_suffix(".tmp"); tmp.write_text(json.dumps(self.d, ensure_ascii=False, indent=1, default=str)); tmp.replace(self.path)

    def add(self, call: dict[str, Any]) -> None:
        self.d["calls"].append(call)

    def record_conflicts(self, trace_id: str, state: dict) -> list[str]:
        """record-ids/1 across calls: an id already used by another call must carry the same facts (same record)."""
        import hashlib
        reg = self.d.setdefault("record_ids", {}); out = []
        def walk(x, parent=None):
            if isinstance(x, dict):
                for k, v in x.items():
                    if isinstance(k, str) and any(c.isdigit() for c in k) and any(c.isalpha() for c in k) and isinstance(v, dict):
                        fp = hashlib.sha256(json.dumps(v, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
                        prev = reg.get(k)
                        if prev and prev["fp"] != fp and prev["trace_id"] != trace_id:
                            out.append(f"record id {k} reused with different facts (first in {prev['trace_id']})")
                        reg.setdefault(k, {"fp": fp, "trace_id": trace_id})
                    walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
        walk(state)
        return out

    def reject(self, plan_id: str, gate: str, reasons: list[str]) -> None:
        self.d["rejected"].append({"plan_id": plan_id, "gate": gate, "reasons": reasons})

    def coverage(self, max_per_call: int = 2) -> dict[str, Any]:
        items = collections.defaultdict(lambda: collections.Counter()); calls = collections.defaultdict(set)
        for c in self.d["calls"]:
            per = collections.Counter(i["sub_axis"] for i in c.get("items", []))
            for s, n in per.items():
                items[s][c["language"]] += min(n, max_per_call); calls[s].add(c["trace_id"])
        return {"items": {s: dict(v) for s, v in items.items()}, "calls": {s: len(v) for s, v in calls.items()}}

    def outcomes(self) -> dict[str, int]:
        return dict(collections.Counter(c.get("outcome") or "unknown" for c in self.d["calls"]))

    def units_done(self) -> dict[str, int]:
        return dict(collections.Counter((c.get("frame_unit") or {}).get("unit") for c in self.d["calls"] if c.get("frame_unit")))

    def pairs(self) -> dict[str, int]:
        """L3 cells: '<sub_axis>|use_case|<uc>', '|direction|', '|language|' -> items."""
        out = collections.Counter()
        for c in self.d["calls"]:
            for i in c.get("items", []):
                out[f"{i['sub_axis']}|language|{c['language']}"] += 1
                if c.get("direction"): out[f"{i['sub_axis']}|direction|{c['direction']}"] += 1
                if (c.get("frame_unit") or {}).get("use_case"): out[f"{i['sub_axis']}|use_case|{c['frame_unit']['use_case']}"] += 1
        return dict(out)

    def clean_share(self) -> float | None:
        """Share of items whose boundary is not the assigned boundary of a planted condition (L2 target 30% +/- 5)."""
        n = clean = 0
        for c in self.d["calls"]:
            planted = {b for b in (c.get("assigned_boundaries") or {}).values() if b}
            for i in c.get("items", []):
                n += 1; clean += i["boundary"] not in planted
        return clean / n if n else None

    def gate_rejections(self) -> dict[str, int]:
        return dict(collections.Counter(r["gate"] for r in self.d["rejected"]))
