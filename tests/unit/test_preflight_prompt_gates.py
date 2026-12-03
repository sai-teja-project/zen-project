"""LES-089: the preflight must block on a gate that complains about the prompt itself."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(ROOT / "scripts"))


def test_prompt_gate_hits_detects_the_spec_rule_mismatch_and_ignores_content_gates():
    import screen_preflight as P
    bad = {"spec_rule_mismatch": ["A01.S01 spoken_format: rule not stated in the zen prompt: plain speech, no lists or markdown"]}
    assert P.prompt_gate_hits(bad) and "spec_rule_mismatch" in P.prompt_gate_hits(bad)[0]
    assert P.prompt_gate_hits({"x": ["max_words: rule not stated in the zen prompt: keep spoken turns short"]})
    assert P.prompt_gate_hits({"promise": ["E12: promises to send"], "audit": ["finding"]}) == []
    assert P.prompt_gate_hits({}) == []


def test_mock_gate_preflight_runs_one_call_per_arm_and_passes_on_the_current_prompts(tmp_path):
    import json, screen_stage1 as S, screen_preflight as P
    plans = json.loads((ROOT / "docs/experiments/correctness_1/plans.json").read_text())[:1]
    f = tmp_path / "plans.json"; f.write_text(json.dumps([dict(plans[0], arms=["c1", "c1-control"])]))
    jobs = S.jobs_for(3, ["c1-control", "c1"], f)
    rows = P.mock_gate_preflight(jobs, tmp_path, workers=2)
    assert {r["profile"] for r in rows} == {"zen-v3-gold", "zen-v3-gold-c1"} and all(r["rc"] == 0 and r["call"] for r in rows)
    assert all(r["prompt_gate_hits"] == [] for r in rows), rows
    assert len({r["agent_prompt_sha"] for r in rows}) == 2                     # the arms really assemble different agent prompts


def test_prompt_rule_issues_catches_a_prompt_that_dropped_the_spoken_format_rule():
    import screen_preflight as P
    from zen.simulation.engine import COACHING_MARKER
    ok = "You are an agent. Keep each reply short; speak plain and spoken, no lists or markdown. Write in Devanagari script." + COACHING_MARKER + " coaching"
    bad = "You are an agent. Be nice." + COACHING_MARKER + " Keep each turn short and spoken, no lists or markdown. Devanagari script."     # the rules sit AFTER the marker, as in the old c1 prompt
    rel = lambda t: [x for x in P.prompt_rule_issues({"agent_system_prompt": t, "tools": []}) if any(k in x for k in ("spoken_format", "max_words", "script_adherence"))]
    assert rel(ok) == [] and len(rel(bad)) == 3


def test_assembled_real_prompts_pass_for_both_arms_and_the_old_defect_is_caught_on_a_stored_trace(tmp_path):
    import json, screen_stage1 as S, screen_preflight as P
    plans = json.loads((ROOT / "docs/experiments/correctness_1/plans.json").read_text())[:2]
    f = tmp_path / "plans.json"; f.write_text(json.dumps([dict(x, arms=["c1", "c1-control"]) for x in plans]))
    rows = [P.assemble_prompts(j) for j in S.jobs_for(3, ["c1-control", "c1"], f)]
    assert len(rows) == 4 and all(not r.get("error") and r["prompt_rule_issues"] == [] for r in rows), [r.get("prompt_rule_issues") for r in rows]
    by = {r["job"].split("__")[0]: r for r in rows}
    assert by["c1"]["agent_prompt_sha"] != by["c1-control"]["agent_prompt_sha"] and by["c1"]["caller_prompt_sha"] != by["c1-control"]["caller_prompt_sha"]
    assert "one point per turn" in next(r for r in rows if r["profile"] == "zen-v3-gold-c1")["agent_prompt"]


def test_the_real_attempt1_c1_prompt_that_failed_the_first_paid_call_is_flagged():
    """fixture: the (synthetic) agent system prompt of the first paid c1 call, which failed spec-rule agreement (spec_rule_mismatch A01.S01)."""
    import screen_preflight as P
    pr = (ROOT / "tests/fixtures/c1_attempt1_defective_agent_prompt.txt").read_text()
    iss = P.prompt_rule_issues({"agent_system_prompt": pr, "tools": []})
    assert any("spoken_format" in x for x in iss)          # exactly the gate message the real call produced
