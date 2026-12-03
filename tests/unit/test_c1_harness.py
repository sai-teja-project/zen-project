"""correctness-1 harness: the two arms, the control subset, the profile mapping, failure labels and the early-stop arithmetic (no model call)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))


def test_arms_profiles_and_control_subset(tmp_path):
    import screen_stage1 as S
    plans = [{"plan_id": f"P2801-{i:03d}", "language": "hi-IN", "seed": 2801, "arms": (["c1", "c1-control"] if i < 2 else ["c1"])} for i in range(4)]
    f = tmp_path / "plans.json"; f.write_text(json.dumps(plans))
    jobs = S.jobs_for(3, ["c1-control", "c1"], f)
    assert sorted({j["setting"] for j in jobs}) == ["c1", "c1-control"]
    assert sum(j["setting"] == "c1" for j in jobs) == 4 and sum(j["setting"] == "c1-control" for j in jobs) == 2
    assert {j["profile"] for j in jobs if j["setting"] == "c1"} == {"zen-v3-gold-c1"} and {j["profile"] for j in jobs if j["setting"] == "c1-control"} == {"zen-v3-gold"}
    assert all(j["seed"] == 2801 for j in jobs)                                   # the plan's own seed survives phase 3


def test_labels_by_gate_and_world_mismatch():
    import c1_evaluate as C
    c = lambda gates, mm=None: {"plan": {"plan_id": "P2801-000"}, "gates": gates, "side": {"caller_view_sync": {"mismatches": mm or []}}}
    j = {"setting": "c1"}
    assert C.label_call(c({"promise": ["E12: promises to send"]}), j)["label"] == "agent"
    assert C.label_call(c({"caller_drift": ["x"]}), j)["label"] == "caller"
    assert C.label_call(c({"replay": ["x"]}), j)["label"] == "pipeline"
    assert C.label_call(c({"promise": ["E3: x"]}, ["figure 22500 in decision_rules"]), j)["label"] == "world"      # a world defect is upstream
    assert C.label_call(c({"some_new_gate": ["x"]}), j)["label"] == "unlabelled"
    assert "E12" in C.label_call(c({"promise": ["E12: promises to send"]}), j)["ids"]


def test_early_stop_threshold_is_the_mathematical_limit():
    import yaml
    y = yaml.safe_load((ROOT / "registries/evaluation/correctness_1.yaml").read_text())
    k = y["early_stop"]["stop_if_spotless_at_most"]; need = 27
    assert k + 20 < need <= (k + 1) + 20                                          # 6 of 10 cannot reach 27 of 30; 7 of 10 still can
    assert y["protocol"]["budget"].find("$19") >= 0 and y["early_stop"]["after_plans"] == 10
