"""Automotive Metadata v2 integration (metadata-v2-adapter/1, 2026-11-22)."""
import hashlib
import json
import random
import subprocess
import sys
import types
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[1]
PKG = REPO / "metadata_proposals/automotive_v2"
FIX = Path(__file__).parent / "fixtures/integrity"
RZ = lambda: yaml.safe_load((REPO / "registries/domains/automotive/realization.yaml").read_text())


def test_package_is_intact_and_its_validator_passes():
    man = yaml.safe_load((PKG / "MANIFEST.yaml").read_text())
    for f, h in man["files_sha256"].items():
        assert hashlib.sha256((PKG / f).read_bytes()).hexdigest() == h, f
    out = subprocess.run([sys.executable, "validation/validate.py"], cwd=PKG, capture_output=True, text=True)
    assert out.returncode == 0 and "PASS" in out.stdout


def test_active_rule_set_is_pinned_and_pending_rules_stay_inactive():
    rz = RZ()
    assert sorted(rz["scenarios"]) == sorted(["AUT-01-S1", "AUT-01-S10", "AUT-01-S11", "AUT-01-S3", "AUT-01-S7", "AUT-01-S9", "AUT-02-S1",
                                              "AUT-04-S10", "AUT-04-S12", "AUT-04-S13", "AUT-04-S2", "AUT-04-S5", "AUT-05-S1", "AUT-05-S2",
                                              "AUT-05-S7", "AUT-06-S1", "AUT-06-S4"])
    assert set(rz["pending_approval"]) == {"AUT-01-S15", "AUT-04-S8", "AUT-04-S11", "AUT-05-S5", "AUT-05-S4"}
    assert set(rz["evidence_strength"]["lookup_only"]) <= set(rz["scenarios"])


def test_generic_lookups_never_count_as_completed_business_events():
    from zen.evaluation.composition_ledger import ledger
    from zen.simulation.situation import load, situations_dir
    rec = json.loads((FIX / "verify5_SYN-7410BE3A.json").read_text())
    L = ledger(rec, load(situations_dir() / f"{rec['situation_id']}.yaml"))
    s5 = L["scenarios"]["AUT-04-S5"]
    assert s5["evidence_strength"] == "lookup_only" and not s5["completed"]
    assert L["scenarios"]["AUT-04-S2"]["completed"]                      # the committed reschedule is a proven event


def test_metadata_alone_cannot_make_a_scenario_runnable():
    sys.path.insert(0, str(REPO / "scripts"))
    import metadata_v2_reconcile as M
    M.main()
    d = json.loads(M.OUT.read_text())
    s = d["scenarios"]
    assert s["AUT-04-S1"]["class"] == "missing_capability"               # designed in v2, no live tool/rule
    assert s["AUT-04-S8"]["class"] == "pending_approval"                 # bound capability, but its rule is not approved
    assert s["AUT-04-S5"]["class"] == "runnable_lookup_only"             # runs, event not provable (no confirmation write)
    assert d["compositions"]["AUT-C41"]["class"] == "linked_session"
    assert d["compositions"]["AUT-C05"]["class"] == "runnable_event"
    assert d["summary"]["transitions"]["new_hypothesis"] == ["AUT-T117"]


def test_option_a_branches_agree_with_the_v2_c38_paths():
    from zen.registries.domain import load_scenarios
    v2 = {c["id"]: c for c in yaml.safe_load((PKG / "catalog/compositions.yaml").read_text())["active_compositions"]}["AUT-C38"]
    assert v2["execution_contract"]["mutually_exclusive_branches"]
    v2_branches = {tuple(sorted(set(p["scenario_ids"]) - {"AUT-05-S7"})) for p in v2["paths"]}
    sd = load_scenarios("automotive")["AUT-ARCH-RSA-EXPIRED"]
    live = {tuple(b) for b in sd.composition["alternatives"]}
    assert v2_branches == live == {("AUT-05-S1",), ("AUT-05-S2",)}


def test_an_unbacked_record_claim_is_caught_before_speech_and_excluded_at_the_gate():
    from zen.schemas.trace import Trace
    from zen.simulation import self_check as SC
    from zen.simulation.audit import trace_gate
    rec = json.loads((FIX / "verify5_SYN-523513F7.json").read_text())
    assert "validator:unbacked_record_claim" in trace_gate(rec)["reasons"]
    t = Trace.model_validate(rec["trace"]); i = [e.id for e in t.events].index("E32")
    rt = types.SimpleNamespace(events=t.events[:i])
    f = SC.record_claims(rt, [{"type": "agent_generated", "raw_text": t.events[i].raw_text}])
    assert f and f[0]["code"] == "unbacked_record_claim"
    assert SC.record_claims(rt, [{"type": "agent_generated", "raw_text": "ठीक है, pads और discs नहीं करेंगे, total 18,500 ही रहेगा।"}]) == []


def test_new_recognition_events_carry_fault_provenance_and_script_is_not_an_error():
    import asyncio
    from zen.simulation.runtime import Runtime, same_content
    assert same_content("haan haan ek second", "हाँ हाँ, एक second।")
    rt = Runtime("hi-IN", {"line_quality": "poor", "noise": "persistent"}, 7)

    class R:
        async def realise(self, utt, lang, ctx, ch):
            return "kal das baje", "misheard"
    rt.realiser = R(); rt.stochastic = False
    asyncio.run(rt.customer_speech("kal gyarah baje", []))
    errs = [x for e in rt.events if e.type == "stt_final" for x in e.stt_errors]
    assert errs and errs[0]["provenance"] == "designed_synthetic" and errs[0]["real_audio"] is False


def test_preflight_enforces_v2_classes_and_owner_approval(tmp_path, monkeypatch):
    from zen.registries.domain import load_scenarios
    import zen.simulation.grounding_preflight as G
    arch = load_scenarios("automotive")
    codes = lambda a: {f["code"] for f in G._v2_gate(arch[a]) if f["severity"] == "error"}
    assert codes("AUT-ARCH-SALES-EMI") == set()                     # C02 approved by the owner (narrow, 2026-11-22)
    assert "v2_pending_approval" in codes("AUT-GRD-C16")
    assert codes("AUT-ARCH-BOOKING-CANCEL") == set() and codes("AUT-ARCH-ESTIMATE") == set()
    real = Path(G.__file__).resolve().parents[3] / "registries/domains/automotive/metadata_v2"
    fake = tmp_path / "registries/domains/automotive/metadata_v2"; fake.mkdir(parents=True)
    (fake / "RECONCILIATION.json").write_text((real / "RECONCILIATION.json").read_text())
    (fake / "approvals.yaml").write_text("approved_policy_gates: []\n")
    monkeypatch.setattr(G, "__file__", str(tmp_path / "src/zen/simulation/grounding_preflight.py"))
    assert {f["code"] for f in G._v2_gate(arch["AUT-ARCH-SALES-EMI"]) if f["severity"] == "error"} == {"v2_policy_gate"}   # without approval
    assert any("lender" in p.text for p in arch["AUT-ARCH-SALES-EMI"].policies if p.id == "P-FIN")


def test_v2_contracts_reach_the_situation_author_only():
    from zen.registries.domain import load_scenarios
    from zen.simulation.situation import build, load, situations_dir
    from zen.simulation.synthesis import catalog_provenance, v2_contract_block
    sd = load_scenarios("automotive")["AUT-ARCH-ESTIMATE"]
    blk = v2_contract_block(sd)
    assert "a spoken note is not a write" in blk and "AUT-04-S10" in blk
    rec = json.loads((FIX / "verify5_SYN-523513F7.json").read_text())
    assert "BUSINESS CONTRACT (domain metadata v2" not in build(load(situations_dir() / f"{rec['situation_id']}.yaml")).agent_system_prompt
    p = catalog_provenance(sd, {})
    assert p["metadata_version"] == "2.0.0" and p["session_scope"] == "same_session" and p["role_policy_version"] and p["path_variant"] == "default"
