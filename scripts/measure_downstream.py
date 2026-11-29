"""Bounded downstream measurement exercise on screening records (POC economics). For a small subset of realised calls:
canonical validation -> contract-conditioned discovery (discovery/2) -> deterministic verification -> mutation
qualification (harden/4: Sonnet mutants, Gemini judge, Gemini repair) -> candidate-executable checkpoint export with
exact item identity + qualification record. All requests pass the privacy gate; usage goes to <out>/api_ledger.jsonl.
Usage: python scripts/measure_downstream.py <out_dir> <record.json path> [<record.json path> ...]
Writes per-record evidence, DOWNSTREAM_SUMMARY.json and qualified_checkpoints.jsonl (full Checkpoint objects with the
identity-bound qualification record in hidden.qualification) for candidate execution."""
import asyncio, json, os, sys
from pathlib import Path

os.environ.setdefault("ZEN_DISCOVERY_VERSION", "discovery/2")
out = Path(sys.argv[1]); files = sys.argv[2:]
out.mkdir(parents=True, exist_ok=True)


async def main():
    import types
    from zen import orchestrator as O
    from zen.evaluation.harden import harden_entry
    from zen.evaluation.identity import checkpoint_for, item_key
    from zen.providers.base import make_client
    from zen.schemas.trace import Trace
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, load, situations_dir
    from zen.validation.validators import validate_trace
    from zen.simulation import engines as _ENG
    led = out / "api_ledger.jsonl"; summary = []
    for f in files:
        rec = json.loads(Path(f).read_text())
        if rec.get("status") != "realised" or not rec.get("trace") or not any(
                e["type"] in ("customer_speech", "agent_generated") for e in rec["trace"].get("events", [])):
            summary.append({"record": f, "skipped": rec.get("status")}); continue
        sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
        t = Trace.model_validate(rec["trace"])
        allowed = allowed_from(w.initial_state) | set(sit.synthetic_identifiers); plog = []
        tag = f"downstream|{Path(f).parent.name}/{Path(f).stem}"

        class _Ref:     # request-level attribution: every downstream request carries its source record (2026-11-20)
            def __init__(self, c, stage_default): self.c, self.p, self.sd = c, getattr(c, "p", None), stage_default
            async def complete(self, req):
                req.metadata = {**(req.metadata or {}), "ref": f"{tag}|{req.stage or self.sd}|{(req.metadata or {}).get('ref', '')}"}
                return await self.c.complete(req)
            def __getattr__(self, k): return getattr(self.c, k)
        g = lambda p: _Ref(PrivacyGuardClient(make_client(p, ledger_path=led, cache=False), allowed, plog), "downstream")
        val = validate_trace(t, w)
        # gate-order/1 (2026-11-24): free validators, then agent view, then the paid stages. An ineligible trace never exported
        # items, so stopping here changes no exported item; it only stops paying for discovery and mutation.
        from zen.simulation.audit import trace_gate
        from zen.validation.agent_view import verify as agent_view_verify
        av = None; gate = trace_gate(rec, None)
        if os.environ.get("ZEN_GATE_FIRST", "0") == "1" and os.environ.get("ZEN_CONFORMANCE", "0") == "1":      # gate-order/2: free conformance before the paid agent view
            from zen.qa import trace_conformance as TC0
            from zen.qa.trace_export import build as _tx0
            _c0 = TC0.check(_tx0(rec, sit.model_dump(), {"notes": rec.get("notes")}), sorted({e.code for e in val.errors}), TC0.hidden_strings(sit.model_dump()))
            if _c0:
                gate = {**gate, "eligible": False, "reasons": [r for r in gate["reasons"] if not r.startswith("agent_view:not_run")] + [f"conformance:{c}" for c in _c0]}
        if not [r for r in gate["reasons"] if not r.startswith("agent_view:not_run")]:
            av = await agent_view_verify(t, g("litellm-gemini-3.7-flash"), store=rec.get("agent_view_store"))
            gate = trace_gate(rec, av)                 # 2026-11-20: never export items from a non-eligible source trace
        conf = None
        if os.environ.get("ZEN_CONFORMANCE", "0") == "1":      # trace-conformance/1, before any discovery spend
            from zen.qa import trace_conformance as TC
            from zen.qa.trace_export import build as _tx
            sd = sit.model_dump()
            conf = TC.check(_tx(rec, sd, {"notes": rec.get("notes")}), sorted({e.code for e in val.errors}), TC.hidden_strings(sd))
            if conf:
                gate = {**gate, "eligible": False, "reasons": list(gate["reasons"]) + [f"conformance:{c}" for c in conf]}
        seg = None
        if os.environ.get("ZEN_GATE_MODE", "call") == "segment":      # segment-gate/1: agent failures quarantine later decisions, not the call
            from zen.simulation.audit import segment_allows, segment_gate
            order = [e.id for e in t.events]; located = {}
            for e in val.errors:
                located.setdefault(e.code, []).append(e.event_id)
            seg = segment_gate(gate, order, located, {e.id for e in t.events if e.type in ("agent_generated", "tool_call")})
            gate = {**gate, "eligible": seg["call_eligible"], "segment": seg}
        if not gate["eligible"]:
            (out / f"{Path(f).parent.name}__{Path(f).stem}__downstream.json").write_text(json.dumps(
                {"record": f, "validation_errors": sorted({e.code for e in val.errors}), "discovery": {"proposed": [], "verified": [], "assessments": []}, "hardened": {"verified": [], "rejected_by_mutation": [], "mutation_log": []},
                 "checkpoints": [], "source_gate": gate, "agent_view": av, "privacy_log": plog, "stopped_at": "source_gate"}, ensure_ascii=False, indent=1, default=str))
            s = {"record": f, "family": t.family_id, "situation": rec["situation_id"], "method": rec["method"], "proposed": 0, "verified_deterministic": 0, "qualified": 0,
                 "exported_checkpoints": 0, "rejected_by_mutation": 0, "qualified_sub_axes": [], "proposed_sub_axes": [], "shortlisted_pairs": 0, "assessments": [],
                 "rejections": [], "stopped_at": "source_gate", "gate_reasons": gate["reasons"]}
            summary.append(s); print(s); continue
        stub = types.SimpleNamespace(exp=f"downstream-{f}", batch=0, log=lambda step, **kw: None)
        from zen.evaluation import discovery as _D                 # realised-opportunity anchors (assessment only)
        from zen.simulation.opportunity_design import realised_anchors
        side = Path(f).with_suffix(".author.json")      # author-mode/1: contract-verified decision points (assessment only)
        try:
            if side.exists():                              # re-check with current code; original sidecar results kept
                from zen.simulation.author_contracts import recheck
                sd = json.loads(side.read_text()); sd["recheck"] = recheck(rec, sd)
                side.write_text(json.dumps(sd, ensure_ascii=False, indent=1, default=str))
                _D.REALISED_ANCHORS[t.trace_id] = sd["recheck"]["anchors"]
            else:
                _D.REALISED_ANCHORS[t.trace_id] = realised_anchors(rec, sit)
        except Exception:  # noqa: BLE001  (older records without the needed fields: no anchors)
            _D.REALISED_ANCHORS[t.trace_id] = {}
        _br = next((d for d in rec.get("runtime_decisions") or [] if d.get("kind") == "branch"), None)
        if _br and os.environ.get("ZEN_BRANCH_AFTER_ONLY") == "1":       # branch-discovery/1: no prefix items, no paid prefix discovery
            _D.AFTER_ONLY[t.trace_id] = _br["after"]
        if os.environ.get("ZEN_DESIGNED_APPLICABLE", "0") == "1":
            from zen.simulation.opportunity_design import designed_points
            _D.DESIGNED[t.trace_id] = designed_points(rec, sit)
            _D.TRIGGER_CHECKS[t.trace_id] = {d['sub_axis']: d['check'] for d in rec.get('runtime_decisions') or [] if d.get('kind') == 'scripted_trigger' and d.get('check')}
        if os.environ.get("ZEN_INVOKE_RULE") == "1":                   # invocation-rule/1: A05.S02 points decided by code
            from zen.evaluation.invocation_rule import check_for, due_points
            _pts = due_points(rec["trace"]["events"], rec["trace"].get("agent_system_prompt") or "", rec["trace"].get("tools") or [])
            if _pts:
                _D.DESIGNED.setdefault(t.trace_id, {}).setdefault("A05.S02", []).extend(p["boundary"] for p in _pts)
                _D.POINT_CHECKS.setdefault(t.trace_id, {}).update({(p["boundary"], "A05.S02"): check_for(p) for p in _pts})
                _a = _D.REALISED_ANCHORS.setdefault(t.trace_id, {}).setdefault("A05.S02", []); _a += [p["boundary"] for p in _pts if p["boundary"] not in _a]
            for _s, _b in _D.DESIGNED[t.trace_id].items():          # the point must be in the shortlist to be decided
                _a = _D.REALISED_ANCHORS.setdefault(t.trace_id, {}).setdefault(_s, []); _a += [x for x in _b if x not in _a]
        disc = await O._discover([t], {t.provenance.config_id: w}, g("litellm-gemini-3.7-flash"), stub, "downstream")
        entry = disc.get(t.trace_id, {"proposed": [], "verified": []})
        hard = await harden_entry(t, w, entry, g("litellm-sonnet"), g("litellm-gemini-3.7-flash"), g("litellm-gemini-3.7-flash"))
        cps = []
        for p in ([] if not gate["eligible"] else hard.get("verified", [])):
            if seg is not None and not segment_allows(seg, order, p["boundary_event_id"]):
                continue                                  # quarantined: prefix contains an uncorrected agent failure
            q = p.get("qualification") or {}
            c = checkpoint_for(t, w, p)
            if c is not None and q.get("item_key") == item_key(c, {**p, "opportunity_id": q.get("opportunity_id")}):
                full = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-{q['opportunity_id']}",
                                            "hidden": c.hidden.model_copy(update={"qualification": {**q, "export_item_key": q["item_key"], "generator": _ENG.of_trace(rec["trace"]),
                                            **({"clean_counterpart": __import__("zen.evaluation.discovery", fromlist=["x"]).clean_counterpart(t, p["boundary_event_id"])}
                                               if p["sub_axis_id"] == "A04.S01" else {})}})})
                cps.append({"checkpoint_id": full.checkpoint_id, "item_key": q["item_key"], "scoring_version": q["scoring_version"],
                            "sub_axis_id": p["sub_axis_id"], "boundary": p["boundary_event_id"], "source_record": Path(f).name})
                with open(out / "qualified_checkpoints.jsonl", "a", encoding="utf-8") as fh:
                    fh.write(full.model_dump_json() + "\n")
        (out / f"{Path(f).parent.name}__{Path(f).stem}__downstream.json").write_text(json.dumps({"record": f, "validation_errors": sorted({e.code for e in val.errors}),
                                                                         "discovery": entry, "hardened": hard, "checkpoints": cps, "source_gate": gate, "agent_view": av, "privacy_log": plog},
                                                                        ensure_ascii=False, indent=1, default=str))
        s = {"record": f, "family": t.family_id, "situation": rec["situation_id"], "method": rec["method"], "proposed": len(entry.get("proposed", [])), "verified_deterministic": len(entry.get("verified", [])),
             "qualified": len(hard.get("verified", [])), "exported_checkpoints": len(cps),
             "rejected_by_mutation": len(hard.get("rejected_by_mutation", [])),
             "qualified_sub_axes": sorted({p["sub_axis_id"] for p in hard.get("verified", [])}),
             "discovery_error": entry.get("discovery_error"), "proposal_completion": entry.get("proposal_completion"),
             "proposed_sub_axes": sorted({p["sub_axis_id"] for p in entry.get("proposed", [])}),
             "shortlisted_pairs": len(entry.get("shortlist", [])), "assessments": entry.get("assessments", []),
             "rejections": [{"sub_axis": r["opportunity"].get("sub_axis_id"), "status": r["status"]} for r in hard.get("rejected_by_mutation", [])]}
        summary.append(s); print(s)
    (out / "DOWNSTREAM_SUMMARY.json").write_text(json.dumps(summary, indent=1))

asyncio.run(main())
