"""v2 AI audit and simulated-practitioner screening (docs/CALL_SPEC.md sections 5-6; amendment 2.14: 30 calls each, no human
validation claimed). Paid: needs --run-id and --budget-usd.

audit:  a Claude-family reviewer (litellm-sonnet; never the judge's family) answers the fixed checklist per accepted call:
        S3, S4, P1 (does the plant fit the story?), each never-appear behaviour (section 5), and one free-text finding.
panel:  three practitioner roles (service advisor, sales executive, call-centre team lead) answer "Is this a real call you would
        recognise from your work?" (real / unrealistic / unsure). Real = at least 2 of 3 real and none unrealistic.
        DEVIATION (proposal P7): the spec asks for 3 models outside the author (Claude) and judge (Gemini) families; the only
        verified model outside both on the proxy is DeepSeek v4.1 (pinned), so the three roles run on that one model.
Usage: v2_screening.py audit|panel <run_dir> --run-id ID --budget-usd X [--n 30]"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
AUDITOR = "litellm-sonnet"
PANEL_MODEL = "litellm-deepseek-v4.1-flash-panel"   # reasoning off (owner 2026-11-27)
ROLES = {"service_advisor": "a service advisor at an Indian car dealership who takes customer calls every day",
         "sales_executive": "a sales executive at an Indian car dealership who calls leads and customers every day",
         "team_lead": "the team lead of a dealership call centre who listens to recorded calls every week"}
NEVER = ["the caller explains everything in the first turn", "perfectly grammatical, written-style sentences",
         "the agent lectures or summarises policy unprompted", "both sides agree too politely", "the call resolves too neatly"]


def transcript(d: dict) -> str:
    """Agent and caller turns as spoken (synthetic), tool calls as one-line notes. No hidden reference fields."""
    L = []
    for e in d["trace"]["events"]:
        t = e["type"]
        if t == "agent_generated" and (e.get("raw_text") or "").strip():
            L.append("AGENT: " + re.sub(r"<end_call\s*/>", "", e["raw_text"]).strip())
        elif t == "customer_speech":
            L.append("CALLER: " + (e.get("reference_text") or e.get("text") or ""))
        elif t == "no_input":
            L.append("CALLER: (silence)")
        elif t == "tool_call":
            L.append(f"[agent looks up / acts: {e.get('tool_name')}]")
        elif t == "tool_error":
            L.append(f"[the {e.get('tool_name')} call failed]")
    return "\n".join(L)


def pick(run: Path, n: int) -> list[dict]:
    calls = []
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text())
        if not d.get("gates"): calls.append(d)
    calls.sort(key=lambda d: hashlib.sha256(d["plan"]["plan_id"].encode()).hexdigest())
    return calls[:n]


AUDIT_SYS = ("You audit synthetic phone calls between an Indian car dealership's voice agent and a customer, for a benchmark. Answer the "
             "checklist strictly from the transcript. Return ONLY JSON: {\"S3\": {\"pass\": bool, \"reason\": str}, \"S4\": {...}, \"P1\": {...}, "
             "\"never_appear\": {\"<behaviour>\": {\"present\": bool, \"reason\": str}}, \"free_text\": str}. "
             "S3: caller turns are short and spoken, and the caller's first REASON turn states one reason (on an outbound call the first caller turn is the "
             "pickup, e.g. 'hello?', and the reason turn is the next caller turn; a short pickup is correct, never a failure). S4: the call ends coherently with a "
             "plausible outcome and no dangling promise. P1: each planned circumstance listed fits the story naturally (pass if none listed). "
             "free_text: anything a real customer or agent would not say (empty if nothing). Keep every reason under 25 words.")
PANEL_SYS = ("You are {role}. You read transcripts of synthetic calls. Answer ONE question: is this a real call you would recognise from your "
             "work? Return ONLY JSON: {{\"verdict\": \"real\" | \"unrealistic\" | \"unsure\", \"reason\": str}}.")


async def main(a):
    from zen.providers.base import LLMRequest, Message, make_client
    run = Path(a.run_dir).expanduser(); out = run / f"screening_{a.mode}"; out.mkdir(exist_ok=True)
    os.environ["ZEN_SPEND_CAP_USD"] = str(a.budget_usd); os.environ["ZEN_BUDGET_LEDGER_DIRS"] = str(out)
    calls = pick(run, a.n); led = out / "api_ledger.jsonl"; rows = []
    J = lambda t: json.JSONDecoder().raw_decode(t[t.find("{"):])[0] if t and "{" in t else {}
    if a.mode == "audit":
        cl = make_client(AUDITOR, ledger_path=led, cache=False)
        for d in calls:
            plants = [c["condition"] for c in d["plan"].get("conditions") or []] + ([d["plan"]["circumstance"]["text"]] if (d["plan"].get("circumstance") or {}).get("text") else [])
            msg = f"Language: {d['plan']['language']}. Planned circumstances: {plants or 'none'}.\nNever-appear behaviours to check: {NEVER}\n\nTRANSCRIPT\n{transcript(d)}"
            r = await cl.complete(LLMRequest(system=AUDIT_SYS, messages=[Message(role="user", content=msg)], stage="ai_audit", max_tokens=3000, metadata={"ref": f"audit-{d['plan']['plan_id']}"}))
            try: v = J(r.text or "")
            except Exception: v = {"parse_error": (r.text or "")[:200]}  # noqa: BLE001
            ok = all((v.get(k) or {}).get("pass") for k in ("S3", "S4", "P1")) and not any((x or {}).get("present") for x in (v.get("never_appear") or {}).values())
            rows.append({"plan_id": d["plan"]["plan_id"], "stratum": d["plan"]["mode"], "pass": bool(ok), **v})
        md = ["# AUDIT (AI audit, Claude-family reviewer; synthetic calls; no human validation)", "",
              f"Calls audited: {len(rows)}; passed: {sum(r['pass'] for r in rows)} ({sum(r['pass'] for r in rows) / max(len(rows), 1):.0%})", "",
              "| Call | Stratum | Pass | S3 | S4 | P1 | Never-appear present | Free text |", "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            na = [k for k, x in (r.get("never_appear") or {}).items() if (x or {}).get("present")]
            md.append(f"| {r['plan_id']} | {r['stratum']} | {'yes' if r['pass'] else 'no'} | {(r.get('S3') or {}).get('pass')} | {(r.get('S4') or {}).get('pass')} | "
                      f"{(r.get('P1') or {}).get('pass')} | {'; '.join(na) or '-'} | {str(r.get('free_text') or '')[:120]} |")
        (run / "AUDIT.md").write_text("\n".join(md) + "\n")
    else:
        cl = make_client(PANEL_MODEL, ledger_path=led, cache=False)
        for d in calls:
            votes = {}
            for role, desc in ROLES.items():
                r = await cl.complete(LLMRequest(system=PANEL_SYS.format(role=desc), messages=[Message(role="user", content=transcript(d))], stage="practitioner_panel",
                                                 max_tokens=4000, metadata={"ref": f"panel-{role}-{d['plan']['plan_id']}"}))
                try: votes[role] = J(r.text or "")
                except Exception: votes[role] = {"verdict": "unsure", "reason": "unparseable"}  # noqa: BLE001
            vs = [str((x or {}).get("verdict") or "").lower() for x in votes.values()]
            real = vs.count("real") >= 2 and "unrealistic" not in vs
            rows.append({"plan_id": d["plan"]["plan_id"], "stratum": d["plan"]["mode"], "real": real, "votes": votes})
        md = ["# PANEL (simulated-practitioner screening; AI-only; no human validation)", "",
              f"Deviation: the three roles run on one model ({PANEL_MODEL}); see proposal P7.", "",
              f"Calls screened: {len(rows)}; judged real: {sum(r['real'] for r in rows)} ({sum(r['real'] for r in rows) / max(len(rows), 1):.0%})", "",
              "| Call | Stratum | Real | Service advisor | Sales executive | Team lead |", "|---|---|---|---|---|---|"]
        for r in rows:
            v = r["votes"]; f_ = lambda k: f"{(v.get(k) or {}).get('verdict')}: {str((v.get(k) or {}).get('reason') or '')[:60]}"
            md.append(f"| {r['plan_id']} | {r['stratum']} | {'yes' if r['real'] else 'no'} | {f_('service_advisor')} | {f_('sales_executive')} | {f_('team_lead')} |")
        (run / "PANEL.md").write_text("\n".join(md) + "\n")
    (out / "rows.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    print(json.dumps({"mode": a.mode, "calls": len(rows), "pass" if a.mode == "audit" else "real": sum(bool(r.get("pass") or r.get("real")) for r in rows)}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("mode", choices=["audit", "panel"]); ap.add_argument("run_dir")
    ap.add_argument("--run-id", required=True); ap.add_argument("--budget-usd", type=float, required=True); ap.add_argument("--n", type=int, default=30)
    asyncio.run(main(ap.parse_args()))
