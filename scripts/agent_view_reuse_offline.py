"""Offline: share of qualification-time agent-view inputs identical to a stored generation-time self-check input.
Counts only; no requests, no text. Usage: agent_view_reuse_offline.py <run dir>"""
import json, sys
from pathlib import Path

from zen.schemas.trace import Trace
from zen.validation import agent_view as AV

hit = tot = syspm = 0
for f in sorted(Path(sys.argv[1]).glob("S*__C__a1.json")):
    r = json.loads(f.read_text()); t = Trace.model_validate(r["trace"])
    seen = {p["messages"][0]["content"] for p in r["payloads"] if p["stage"] == "agent_view_verification"}
    for i, e in enumerate(t.events):
        if e.type in ("agent_generated", "tool_call"):
            tot += 1; hit += AV.step_prompt(t.agent_system_prompt, t.events[:i], AV.describe(e)) in seen
            syspm += any(s.startswith(AV.step_prompt(t.agent_system_prompt, [], "").split("WHAT THE AGENT COULD SEE")[0]) for s in seen)
print(json.dumps({"gate_steps": tot, "identical_input_at_generation": hit, "share": round(hit / tot, 3), "same_system_prompt": syspm}))
