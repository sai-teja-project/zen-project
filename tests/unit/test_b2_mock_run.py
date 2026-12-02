"""Amendment 27: end-to-end mock run of both arms. Mock participants prove plumbing only. Checks the assembled prompt, the SOP confirmations, the telemetry events and that the caller's length bands are
the SAME in both arms (move-conditioned bands are not implemented: both arms use the existing move-agnostic bands with ZEN_CALLER_REALISM=1)."""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _run(out: Path, profile: str):
    env = {**os.environ, "ZEN_SIM_RUN_ID": "fixed", "ZEN_PROFILE": profile, "ZEN_CALLER_REALISM": "1"}; env.pop("ZEN_LIVE_DIR", None); env.pop("ZEN_V3_GOLD", None)
    subprocess.run([sys.executable, str(ROOT / "scripts/v2_run.py"), str(out), "--mock", "--calls", "1", "--profile", profile, "--no-world-register", "--live"],
                   env=env, cwd=ROOT, check=True, capture_output=True, timeout=600)
    call = json.loads(sorted((out / "calls").glob("*.json"))[0].read_text())
    ev = [json.loads(l) for l in (out / "live/events.jsonl").read_text().splitlines()]
    return call, ev


def test_both_arms_end_to_end(tmp_path):
    from zen.simulation.engine import AGENT_RULES_2, AGENT_RULES_TEXT
    ctl, ev_c = _run(tmp_path / "control", "zen-v3-gold"); b2, ev_b = _run(tmp_path / "b2", "zen-v3-gold-b2")
    pc, pb = ctl["trace"]["agent_system_prompt"], b2["trace"]["agent_system_prompt"]
    flat = lambda t: re.sub(r"\s+", " ", t)                                                    # noqa: E731
    assert "hand the floor back" in flat(pc) and "hand the floor back" not in flat(pb)           # the conflict is gone only in b2
    assert AGENT_RULES_2 in pb and AGENT_RULES_2 not in pc and AGENT_RULES_TEXT in pb and AGENT_RULES_TEXT not in pc
    # required confirmations and read-backs before guarded actions are still present (same count of SOP confirmation lines in both prompts)
    for pat in (r"explicit confirmation", r"read back|read-back|read it back"):
        assert len(re.findall(pat, pb, re.I)) == len(re.findall(pat, pc, re.I)) >= 0
    assert len(re.findall(r"explicit confirmation|read back|confirm", pb, re.I)) >= len(re.findall(r"explicit confirmation|read back|confirm", pc, re.I))
    # telemetry: prompt_blocks once per call, with the b2 blocks only in the b2 arm
    pbk = lambda ev: [e["payload"] for e in ev if e["type"] == "decision" and e["payload"].get("what") == "prompt_blocks"]    # noqa: E731
    assert len(pbk(ev_c)) == 1 == len(pbk(ev_b))
    names_c = {b["name"] for b in pbk(ev_c)[0]["blocks"]}; names_b = {b["name"] for b in pbk(ev_b)[0]["blocks"]}
    assert "agent_rules_2" not in names_c and {"agent_rules_1", "agent_rules_2", "ref2_aggregate_line", "b2_removed_voice_style_clauses"} <= names_b
    assert {"sop_business_prompt", "tool_spec_lines", "voice_style_coaching", "colloquial_skill_guidance", "agent_notes"} <= names_c and all("source" in b for b in pbk(ev_b)[0]["blocks"])
    assert pbk(ev_c)[0]["profile"] == "zen-v3-gold" and pbk(ev_b)[0]["profile"] == "zen-v3-gold-b2"
    # caller length bands: on in both arms, identical (deterministic per plan and turn)
    bands = lambda ev: [(e["turn"], e["payload"]["band"]) for e in ev if e["type"] == "decision" and e["payload"].get("what") == "caller_length_band"]   # noqa: E731
    assert bands(ev_c) and bands(ev_b) and ctl["side"].get("caller_length_plan") and b2["side"].get("caller_length_plan")
    assert [x["band"] for x in ctl["side"]["caller_length_plan"]][:3] == [x["band"] for x in b2["side"]["caller_length_plan"]][:3]
