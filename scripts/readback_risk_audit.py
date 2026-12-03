"""Item 5 (owner 2026-12-03, offline ₹0): of the agent's read-backs / value confirmations, how many had an actual recognition risk? Counts only.
A value-confirmation turn = the closing clause is a tag/confirm question and carries a digit string (>= 3 digits) or an id. For each, from the stored events:
  on_screen  : every such value already appears in the agent's own records (system prompt) or an earlier tool result (nothing was heard, nothing to misrecognise)
  stt_clean  : the caller's last turn was recognised without any change (STT text equals the clean caller text, no stt_errors)
  risk       : the value was just heard and the STT text differs from the clean text or carries stt_errors
  guarded    : a confirmation-gated tool call follows (a required read-back: kept regardless)"""
import glob, json, re, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"
VAL = re.compile(r"\b[A-Z]{2,6}[-\s]?\d{3,}\b|\d[\d,\s-]{2,}\d")
norm = lambda s: re.sub(r"[\W_]+", "", (s or "").lower())


def main():
    from zen.evaluation.confirmation import asks_confirmation, closing_clauses
    from zen.evaluation.question_mix import readback
    from zen.registries.domain import load_tools
    tl = load_tools("automotive"); G = {n for n, s in tl.items() if s.mutating and getattr(s, "requires_confirmation", False)}
    c = Counter(); sets = {}
    for f in [Path(x) for p in ("gold-t4/calls", "gold-t5/calls", "equiv-b2/run/jobs/*/calls") for x in glob.glob(str(EXP / p / "*.json"))]:
        d = json.loads(f.read_text()); ev = d["trace"]["events"]; sysp = norm(d["trace"].get("agent_system_prompt"))
        ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip()]
        for n, i in enumerate(ag):
            t = (ev[i].get("raw_text") or "").replace("<end_call/>", "").strip(); cl = closing_clauses(t, 2); tail = " ".join(cl)
            vals = VAL.findall(tail)
            if not vals or not (any(readback(x) for x in cl) or asks_confirmation(t)["is_confirmation"]): continue
            c["value_confirmations"] += 1
            prior = ev[(ag[n - 1] if n else 0):i]
            tools = [e for e in ev[:i] if e["type"] == "tool_result"]; seen = sysp + norm(json.dumps([e.get("result") for e in tools], ensure_ascii=False))
            on_screen = all(norm(v) in seen for v in vals)
            stt = [e for e in prior if e["type"] == "stt_final"]; ref = [e for e in prior if e["type"] == "customer_speech"]
            err = bool(stt and (stt[-1].get("stt_errors") or any(x.get("stt_errors") for x in ref)))
            diff = bool(stt and ref and norm(stt[-1].get("text")) != norm(ref[-1].get("reference_text") or ref[-1].get("text")))
            risk = err or diff
            nxt = ev[i + 1:(ag[n + 1] if n + 1 < len(ag) else len(ev))]
            guarded = any(e["type"] == "tool_call" and e.get("tool_name") in G for e in nxt) or any(e["type"] == "tool_call" and e.get("tool_name") in G for e in ev[i + 1:(ag[n + 2] if n + 2 < len(ag) else len(ev))])
            key = "guarded_required" if guarded else "on_screen_only" if (on_screen and not risk) else "real_risk" if risk else "heard_clean_no_risk"
            c[key] += 1; c["on_screen"] += on_screen; c["stt_risk"] += risk
    print(json.dumps(dict(c), indent=1))


if __name__ == "__main__":
    main()
