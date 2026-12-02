"""Offer source check (owner 2026-11-30; no model calls, no changes). For every GOLD-T2 unprompted offer and back-to-back consent ask
(ref2-metrics/1 definitions), find whether OUR text invites it: the deployer part of the agent system prompt (workflow, policies), the
coaching part (after COACHING_MARKER), the tool descriptions, or a per-turn revision note (a gate rejection of that turn).

Classification per item:
  prompted (unconditional)  our text tells the agent to offer this kind of thing ("Offer a written quotation")
  prompted (conditional)    our text invites it under a condition ("if the customer is undecided, offer a callback"); whether the
                            condition held is listed, not judged
  prompted (revision note)  a gate rejection of this turn pushed it (e.g. the promise gate's "send it now")
  not prompted              no matching invitation in our text
Usage: offer_source_check.py <gold_t2_run_dir> <out.json>"""
import json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
TYPES = {"send": r"whatsapp|send_document|send_quotation|quotation|\bsms\b|\bsend\b|document|checklist|brochure|\blink\b|भेज|அனுப்ப",
         "callback": r"callback|call back|schedule_callback|कॉल बैक",
         "transfer": r"transfer|connect|\bhuman\b|manager|senior|advisor|transfer_to_human|ट्रांसफर|कनेक्ट|மேனேஜர்"}
INVITE = re.compile(r"\boffer\b|offer to|suggest|propose|you may|you can|can (?:also )?send|always|proactive", re.I)
COND = re.compile(r"^\s*(?:\d+\.\s*)?(?:-\s*)?(?:P\d+:\s*)?(?:if|when|whenever)\b", re.I)   # the sentence OPENS with its condition


def offer_type(q: str) -> str:
    for t in ("transfer", "callback", "send"):
        if re.search(TYPES[t], q, re.I): return t
    return "other"


def invitations(text: str, ty: str) -> list[dict]:
    out = []
    if ty not in TYPES: return out          # an action consent ask ("shall I reschedule?"), not an offer
    for s in re.split(r"(?<=[.!?\n])\s+", text or ""):
        if re.search(TYPES[ty], s, re.I) and INVITE.search(s):
            out.append({"sentence": " ".join(s.split())[:240], "conditional": bool(COND.search(s))})
    return out


def main(run: Path, dst: Path):
    from zen.engine.v2_gates import PROMISE, SEND_VERB
    from zen.evaluation.question_mix import ending_clause, kind
    from zen.evaluation.ref2_metrics import OFFER, OFFER_ASK
    from zen.simulation.engine import COACHING_MARKER
    rows = []
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text()); tr = d["trace"]; pid = d["plan"]["plan_id"]
        dep, _, coach = (tr.get("agent_system_prompt") or "").partition(COACHING_MARKER)
        tools = json.dumps(tr.get("tools") or [], ensure_ascii=False)
        notes = {}
        for a in (d.get("side") or {}).get("turn_attempts") or []:
            if a.get("role") == "agent" and a.get("gates"): notes.setdefault(a["turn"], []).append({g: (v or [""])[0][:160] for g, v in a["gates"].items()})
        turns = [("agent", e.get("raw_text") or "") if e["type"] == "agent_generated" else ("caller", e.get("text") or "")
                 for e in tr["events"] if e["type"] in ("agent_generated", "stt_final")]
        prev_kind = None; last_caller = ""; k = 0
        for r, t in turns:
            if r == "caller": last_caller = t; continue
            k += 1; kd = kind(t)
            if kd == "consent":
                q = ending_clause(t) or ""
                is_offer = bool((PROMISE["send"].search(q) and SEND_VERB.search(q)) or PROMISE["callback"].search(q) or OFFER.search(q))
                items = []
                if is_offer and not OFFER_ASK.search(last_caller): items.append("unprompted_offer")
                if prev_kind == "consent": items.append("back_to_back_consent")
                for it in items:
                    ty = offer_type(q)
                    inv = {"deployer": invitations(dep, ty), "coaching": invitations(coach, ty), "tools": invitations(tools, ty)}
                    note = notes.get(k)
                    if note: src = "prompted (revision note)"
                    elif any(not x["conditional"] for v in inv.values() for x in v): src = "prompted (unconditional)"
                    elif any(v for v in inv.values()): src = "prompted (conditional)"
                    else: src = "not prompted"
                    if it == "back_to_back_consent" and src == "not prompted" and re.search(r"confirm|explicit|clear|unless", dep, re.I):
                        pol = [s for s in re.split(r"(?<=[.!?\n])\s+", dep) if re.search(r"confirm|explicit consent|unclear|not clear", s, re.I)]
                        if pol: inv["deployer_confirmation_policy"] = [" ".join(s.split())[:240] for s in pol[:3]]
                    rows.append({"call": pid, "agent_turn": k, "item": it, "offer_type": ty, "source": src, "invitations": inv,
                                 "revision_notes": note, "ending_clause": q[:200]})
            prev_kind = kd
    from collections import Counter
    summ = {it: dict(Counter(r["source"] for r in rows if r["item"] == it)) for it in ("unprompted_offer", "back_to_back_consent")}
    by_type = {it: dict(Counter(f"{r['offer_type']}: {r['source']}" for r in rows if r["item"] == it)) for it in summ}
    dst.write_text(json.dumps({"summary": summ, "by_type": by_type, "rows": rows}, ensure_ascii=False, indent=1))
    return summ, by_type, rows


if __name__ == "__main__":
    s, b, rows = main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]))
    print(json.dumps(s, indent=1)); print(json.dumps(b, indent=1, ensure_ascii=False))
    for r in rows:
        inv = [f"{k}:{'C' if x['conditional'] else 'U'}:{x['sentence'][:90]}" for k, v in r["invitations"].items() if k != "deployer_confirmation_policy" for x in v]
        print(r["call"][-3:], r["agent_turn"], r["item"][:12], r["offer_type"], "|", r["source"], "|", inv[:2], "| note:", r["revision_notes"])
