import importlib.util, json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def test_shadow_auditor_runs_in_the_v3_call_and_lands_in_the_call_record(tmp_path):
    sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "src"))
    spec = importlib.util.spec_from_file_location("screen_stage1", R / "scripts/screen_stage1.py"); S = importlib.util.module_from_spec(spec); sys.modules["screen_stage1"] = S; spec.loader.exec_module(S)
    import screen_preflight as SP
    jobs = S.jobs_for(3, ["f1-neon"], source=R / "docs/experiments/screen_hydrogen_high/plans.json", plan_range=(0, 1))
    import os
    os.environ["ZEN_SHADOW_STUB"] = "1"
    try: rows = SP.mock_gate_preflight(jobs, tmp_path, workers=1)
    finally: os.environ.pop("ZEN_SHADOW_STUB", None)
    assert rows and rows[0]["call"] and rows[0]["shadow_ran"] is True
