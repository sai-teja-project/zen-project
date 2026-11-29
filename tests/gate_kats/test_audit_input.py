"""audit-serializer/2 (GOLD-T1b 0b): the audit input carries full tool results. P2001-009 (GOLD-T1, unedited copy): the
transfer_to_human result's estimated_wait_minutes must reach the audit transcript intact."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))


def test_p2001_009_transfer_result_reaches_audit():
    from zen.engine.audit_gate import mark_tool_outcomes, transcript
    d = json.loads((Path(__file__).parent / "audit_input/P2001-009.json").read_text())
    res = next(e["result"] for e in d["trace"]["events"] if e["type"] == "tool_result" and e.get("tool_name") == "transfer_to_human")
    txt = transcript(mark_tool_outcomes(d["final_turns"], d["trace"]["events"]))
    assert "estimated_wait_minutes" in res
    assert json.dumps(res, ensure_ascii=False) in txt          # the whole payload, unchanged
