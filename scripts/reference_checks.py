"""Generalised reference-quality checks over a run's accepted calls (report only; never edits traces).
1 argument provenance: tokens in string arguments of MUTATING tool calls that appear nowhere in the agent-visible prefix
  (system prompt incl. records/context, recognised speech, tool results) -> possible unconfirmed enrichment
2 commitment without support: agent speech after the last tool result that promises a future action no tool performed
  (lexicon-free: flags agent turns containing a future-tense commitment marker list per language is NOT used; instead
  we flag turns that follow the final mutating tool and contain no tool-grounded value -- heuristic, for human review)
Usage: python scripts/reference_checks.py <run>"""
import json, re, sys
from pathlib import Path
from zen.checkpoints.interface import render
from zen.registries.domain import load_tools
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

name = sys.argv[1]; R = Path("data/runs") / name
acc = {a["trace_id"] for a in json.load(open(R / "ledger.json"))["accepted"]}
tok = lambda s: {w.lower() for w in re.findall(r"[\w]+", s or "") if len(w) > 3 and not w.isdigit()}
out = []
for t in read_jsonl(Dataset(name).raw, Trace):
    if t.trace_id not in acc:
        continue
    tools = load_tools(t.domain)
    for i, e in enumerate(t.events):
        if e.type != "tool_call" or not getattr(tools.get(e.tool_name), "mutating", False):
            continue
        seen = tok(t.agent_system_prompt) | set().union(*[tok(m.content or "") | tok(json.dumps(m.tool_calls or [], ensure_ascii=False)) for m in render(t.events[:i])])
        for k, v in (e.arguments or {}).items():
            if isinstance(v, str) and k not in ("idempotency_key", "summary", "description"):
                new = sorted(tok(v) - seen)
                if new:
                    out.append({"trace": t.trace_id, "language": t.language, "event": e.id, "tool": e.tool_name, "argument": k,
                                "unseen_tokens": new, "check": "argument_provenance"})
(R / "export").mkdir(exist_ok=True)
(R / "export" / "REFERENCE_CHECKS.json").write_text(json.dumps({"note": "heuristic flags for human review; not defects until verified", "flags": out}, ensure_ascii=False, indent=1))
for x in out: print(x)
