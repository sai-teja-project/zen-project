"""GOLD-T1 (owner 2026-11-29): drift fix, tightener trigger + fact lock, one disruptive plant per plan, export gates."""
import json, subprocess, sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
REF = REPO / "registries/linguistic/agent_turn_function_reference_v1.json"
needs_ref = pytest.mark.skipif(not REF.exists(), reason="agent_turn_function_reference_v1 is private (~/zen_private_prod/repo_local)")


def test_drift_own_car_and_agent_ids_allowed():
    from zen.engine import v3_turn_gates as PT
    view = PT.caller_view_for_drift('{"concern": "service"}', {"vehicle": {"model": "Nexon"}}, ["आपका booking BK-2231 है"])
    assert PT.caller_drift("मेरी Nexon है", view, ["Nexon", "Creta"]) == []
    assert PT.caller_drift("BK-2231 वाला", view, ["Nexon"]) == []
    assert PT.caller_drift("मेरी Creta है", view, ["Nexon", "Creta"])          # a car that is not the caller's still fails
    assert PT.caller_drift("ID AB-9999", view, [])                               # an invented id still fails


def test_fact_lock():
    from zen.engine.v3_turn_gates import facts
    assert facts("BK-2231, 12 तारीख 4:30 बजे") == facts("12 तारीख, 4:30 बजे BK 2231")
    assert facts("₹12,500") != facts("₹12,000")


@needs_ref
def test_tighten_trigger():
    from zen.engine.v3_turn_gates import tighten_reason
    long = " ".join(["शब्द"] * 60) + "।"
    assert tighten_reason(long, [], False, False).startswith("length")
    prior = ["ठीक है?", "हो गया?", "और कुछ?"]
    assert tighten_reason("आपकी गाड़ी तैयार है, कब आएंगे?", prior, False, False) is None   # amendment 6: no question tightening
    assert tighten_reason("आपका booking number बताइए?", prior, False, False) is None   # waiting for a missing value
    assert tighten_reason("जी, गाड़ी तैयार है।", prior, False, False) is None


def test_one_disruptive_per_plan():
    sys.path.insert(0, str(REPO / "scripts"))
    import importlib
    vr = importlib.import_module("v2_run")
    from zen.engine.exposure import build
    archs = sorted(build()["archetypes"])[:8]
    plans = [{"plan_id": f"P-{i}", "archetype": a, "mode": "naturalistic",
              "conditions": [{"condition": "caller_act:gives_key", "sub_axis": "A01.S01", "caller_turn": 2},
                             {"condition": "call_event:no_input", "sub_axis": "A06.S01", "caller_turn": 3},
                             {"condition": "call_event:barge_in", "sub_axis": "A06.S02", "caller_turn": 4}]} for i, a in enumerate(archs)]
    vr.enforce_one_disruptive(plans)
    kinds = []
    for p in plans:
        d = [c for c in p["conditions"] if c["condition"].startswith(vr.DISRUPTIVE)]
        assert len(d) == 1 and len(p["conditions"]) <= 2 and p["mode"] == "diagnostic"
        kinds.append(next(k for k in vr.DISRUPTIVE if d[0]["condition"].startswith(k)))
    assert set(kinds) == set(vr.DISRUPTIVE)


def test_secret_scan_blocks_keys_env_and_sa(tmp_path):
    (tmp_path / "keys").mkdir(); (tmp_path / "keys/a.pem").write_text("x"); (tmp_path / ".litellm.env").write_text("x")
    (tmp_path / "x.json").write_text('{"type": "' + "service" + '_account"}'); (tmp_path / ".env.example").write_text("A=")
    r = subprocess.run([sys.executable, str(REPO / "scripts/secret_scan.py"), str(tmp_path)], capture_output=True, text=True)
    assert r.returncode == 1 and "keys/a.pem: forbidden_path" in r.stdout and ".litellm.env: forbidden_path" in r.stdout
    assert "gcp_service_account" in r.stdout and ".env.example" not in r.stdout


def test_overlap_check_flags_and_passes(tmp_path, monkeypatch):
    prod = tmp_path / "home/zen_private_prod"; prod.mkdir(parents=True)
    (prod / "calls.jsonl").write_text(json.dumps({"chat_history": [{"role": "system", "content": "system words one two three four five six"},
                                                                   {"role": "user", "content": "alpha beta gamma delta epsilon zeta eta"}]}) + "\n")
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    exp = tmp_path / "exp"; exp.mkdir(); (exp / "ok.md").write_text("system words one two three four five six")   # prompt text is excluded
    run = lambda: subprocess.run([sys.executable, str(REPO / "scripts/prod_overlap_check.py"), str(exp)], capture_output=True, text=True,
                                 env={"HOME": str(tmp_path / "home"), "PATH": "/usr/bin:/bin"})
    assert run().returncode == 0
    (exp / "bad.json").write_text('"beta gamma delta epsilon zeta eta"')
    r = run(); assert r.returncode == 1 and "bad.json" in r.stdout and "epsilon" not in r.stdout


def test_allowlist_never_ships_private_paths():
    a = (REPO / "configs/export_allowlist.txt").read_text()
    assert "data/**" not in a and "tests/fixtures/" + "integrity" in a     # named only in the never-list comment
    s = (REPO / "scripts/sync_github.sh").read_text()
    assert "prod_overlap_check.py" in s and "secret_scan.py" in s and "GH_PUSH_ENABLED" in s and "gh-clean" in s
