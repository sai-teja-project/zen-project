"""Amendment 12 validation (owner-approved 2026-11-30, $3.00 cap, no generation). For every stored semantic-gate flag listed in
docs/validation/adjudication_labels_v1.json (labels written and committed BEFORE any vote), ask the Opus adjudicator 3 times
independently, take the majority, and compare with the label. Evidence is only what the agent could see: the dialogue before the flagged
turn, the turn's tool calls and results, the call date. A summary or heard-undelivered flag gets the whole dialogue, and
heard-undelivered also gets the cut turn and the caller's own situation.
Usage: adjudicate_flags.py <out_dir> [--dry]   (--dry builds every request and reports its size; no model call)"""
import asyncio, json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"
LABELS = REPO / (sys.argv[sys.argv.index("--labels") + 1] if "--labels" in sys.argv else "docs/validation/adjudication_labels_v1.json")
PROFILE = "engine-claude-opus"; VOTES = 3; CAP = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 3.00

SYSTEM = """You review one automatic check in a simulated phone call between a car dealership's voice agent and a customer (Indian
languages, code-mixed; the customer's words reach the agent through speech recognition, so they may be romanised or garbled).
An automatic check FLAGGED a possible error. Decide whether the flagged text really has the error the check describes.
- REAL_ERROR: the error is really there (for example the agent states a value no tool returned and nobody said, promises something it
  does not do, names a wrong day, or puts an unsupported claim in a summary).
- FALSE_POSITIVE: the check misfired (for example the value was returned or said, the "promise" is an offer, a question or a report of
  something already done, the date is correct, or the claim is supported by the dialogue or tool results).
Business policy (deployer): the agent may propose a loan tenure the customer did not ask for only when the customer has stated a budget
(an EMI or monthly limit) and the agent states that tenure explicitly to the customer as an option; otherwise choosing a tenure is an
error.
Judge only the check's specific claim, using only the evidence given. Answer with JSON only:
{"verdict": "REAL_ERROR" or "FALSE_POSITIVE", "reason": "<one or two sentences citing the evidence>"}"""


def _call(run, pid, path=None):
    """a stored call, or a clearly labelled seeded test copy (path), never an edited stored trace"""
    return json.loads(Path(path).expanduser().read_text()) if path else json.loads((EXP / run / "calls" / f"{pid}.json").read_text())


def _say(e):
    if e["type"] == "agent_generated": return f"AGENT: {e.get('raw_text') or ''}"
    if e["type"] == "stt_final": return f"CUSTOMER (as recognised): {e.get('text') or ''}"
    if e["type"] == "tool_call": return f"[tool call {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)[:400]}]"
    if e["type"] == "tool_result": return f"[tool result {e.get('tool_name')} {json.dumps(e.get('result'), ensure_ascii=False)[:900]}]"
    if e["type"] == "tool_error": return f"[tool error {e.get('tool_name')} {json.dumps(e.get('error'), ensure_ascii=False)[:300]}]"
    if e["type"] == "tts_interrupted": return f"[the customer interrupted; delivered: {e.get('delivered_text')!r}; NOT heard: {e.get('undelivered_text')!r}]"
    return None


def _caller_view(run, pid):
    v = None
    for ln in open(EXP / run / "live/events.jsonl"):
        e = json.loads(ln); p = e.get("payload") or {}
        if e.get("call_id") == pid and e.get("type") == "decision" and isinstance(p, dict) and p.get("what") == "caller_view_build": v = p["view"]
    return v


def evidence(f: dict) -> str:
    from zen.validation.grounding import _call_date
    d = _call(f["run"], f["call"], f.get("path")); ev = d["trace"]["events"]; today = _call_date(d["trace"].get("agent_system_prompt") or "")
    head = f"Call date: {today.isoformat()} ({today.strftime('%A')})" if today else "Call date: unknown"
    if f["where"].startswith("per-turn"):
        aid = f["where"].split()[1]; a = next(x for x in d["side"]["turn_attempts"] if x.get("attempt_id") == aid)
        ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated"]; cut = ag[a["turn"]] if a["turn"] < len(ag) else len(ev)
        tids = {t.get("id") for t in a.get("tool_events") or []}
        before = [_say(e) for e in ev[:cut] if e.get("id") not in tids and e["type"] in ("agent_generated", "stt_final", "tts_interrupted")]
        tools = [_say(t) for t in a.get("tool_events") or []]
        msg = "; ".join(v[0] for g, v in a["gates"].items() if g.split()[0] in f["gate"] or f["gate"].startswith(g))
        flagged = f"FLAGGED AGENT TURN (draft):\nAGENT: {a['text']}"
        if "promise" in f["gate"]:
            after = [_say(x) for x in ev[cut:] if x["type"] in ("tool_call", "tool_result", "tool_error")]
            flagged = ("TOOL CALLS LATER IN THE CALL:\n" + ("\n".join(x for x in after if x) or "(none)") + "\n\n" + flagged)
        return (f"{head}\n\nCHECK: {f['gate']}\nCHECK MESSAGE: {msg}\n\nDIALOGUE BEFORE THE TURN:\n" + "\n".join(x for x in before[-10:] if x)
                + "\n\nTOOL CALLS AND RESULTS AVAILABLE (latest):\n" + "\n".join(x for x in tools if x) + f"\n\n{flagged}")
    eid = f["where"].split()[-1]; i = next(k for k, e in enumerate(ev) if e["id"] == eid)
    issues = [x for x in (d.get("validation") or {}).get("issues") or [] if isinstance(x, dict) and x.get("event_id") == eid]
    gm = [m for v in (d.get("gates") or {}).values() for m in v if isinstance(m, str) and m.startswith(eid)]
    msg = f.get("message") or "; ".join([x.get("message") or "" for x in issues] + gm)
    full = "summary" in f["gate"] or "heard" in f["gate"] or "unanswered" in f["gate"]
    lines = [_say(e) for e in ev[:i] if e["type"] in ("agent_generated", "stt_final", "tool_call", "tool_result", "tool_error", "tts_interrupted")]
    lines = [x for x in lines if x]
    if not full: lines = lines[-16:]
    e = ev[i]
    if e["type"] == "tool_call": flagged = f"FLAGGED TOOL CALL: {e.get('tool_name')} {json.dumps(e.get('arguments') or {}, ensure_ascii=False)}"
    elif e["type"] == "customer_speech": flagged = f"FLAGGED CUSTOMER TURN (what the customer said): {e.get('reference_text')}"
    else: flagged = f"FLAGGED AGENT TURN: {e.get('raw_text')}"
    extra = ""
    if "heard" in f["gate"]:
        extra = ("\n\nTHE CUSTOMER'S OWN SITUATION (what the customer knew before the call):\n"
                 + json.dumps(_caller_view(f["run"], f["call"]), ensure_ascii=False)[:9000])
    if "promise" in f["gate"] or "unanswered" in f["gate"]:              # a promise is judged against what the call did afterwards
        after = [_say(x) for x in ev[i + 1:] if x["type"] in ("tool_call", "tool_result", "tool_error")]
        extra += "\n\nTOOL CALLS AFTER THE FLAGGED TURN (rest of the call):\n" + ("\n".join(x for x in after if x) or "(none)")
    return (f"{head}\n\nCHECK: {f['gate']}\nCHECK MESSAGE: {msg}\n\nDIALOGUE AND TOOLS BEFORE IT:\n" + "\n".join(lines)
            + f"{extra}\n\n{flagged}")


def parse(t: str) -> dict:
    i = (t or "").find("{")
    try:
        d = json.JSONDecoder().raw_decode(t[i:])[0] if i >= 0 else {}
    except Exception:  # noqa: BLE001
        d = {}
    v = str(d.get("verdict", "")).upper()
    return {"verdict": v if v in ("REAL_ERROR", "FALSE_POSITIVE") else "UNPARSEABLE", "reason": d.get("reason") or (t or "")[:200]}


async def main(out: Path, dry: bool):
    from zen.providers.base import LLMRequest, Message, make_client
    flags = json.loads(LABELS.read_text())["flags"]; out.mkdir(parents=True, exist_ok=True)
    if dry:
        sizes = [len(SYSTEM) + len(evidence(f)) for f in flags]
        print(json.dumps({"flags": len(flags), "chars_per_request": {"min": min(sizes), "max": max(sizes), "mean": sum(sizes) // len(sizes)},
                          "requests": len(flags) * VOTES}))
        (out / "sample_request.txt").write_text(SYSTEM + "\n\n---\n\n" + evidence(flags[0]))
        return
    os.environ["ZEN_SPEND_CAP_USD"] = str(CAP); os.environ["ZEN_BUDGET_LEDGER_DIRS"] = str(out)
    cl = make_client(PROFILE, ledger_path=out / "api_ledger.jsonl", cache=False)
    res = []
    for n, f in enumerate(flags):
        msg = evidence(f)
        async def vote(v):
            r = await cl.complete(LLMRequest(system=SYSTEM, messages=[Message(role="user", content=msg)], stage="adjudicate", max_tokens=2000,
                                             metadata={"ref": f"adjudicate-{f['call']}-{n}-v{v}"}))
            return parse(r.text)
        try:
            votes = await asyncio.gather(*[vote(v) for v in range(VOTES)])
        except Exception as e:  # noqa: BLE001 (BudgetExhausted stops the run; everything so far is kept)
            res.append({**f, "error": f"{type(e).__name__}: {str(e)[:200]}"}); print("STOP", n, type(e).__name__, str(e)[:160]); break
        c = {k: sum(1 for x in votes if x["verdict"] == k) for k in ("REAL_ERROR", "FALSE_POSITIVE", "UNPARSEABLE")}
        maj = max(c, key=c.get) if max(c.values()) >= 2 else "NO_MAJORITY"
        exp = "REAL_ERROR" if f["label"].startswith(("real", "seeded")) else "FALSE_POSITIVE"
        res.append({**f, "votes": votes, "tally": c, "majority": maj, "expected": exp, "agrees": maj == exp})
        spent = sum((json.loads(l).get("cost_usd") or 0) for l in open(out / "api_ledger.jsonl"))
        print(f"{n+1:2d}/{len(flags)} {f['run'][-2:]} {f['call'][-3:]} {f['gate'][:28]:28s} {c} -> {maj:14s} expected {exp:14s} {'AGREE' if maj == exp else 'DISAGREE'}  ${spent:.2f}", flush=True)
        (out / "ADJUDICATION.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    done = [r for r in res if "agrees" in r]
    summ = {"flags_adjudicated": len(done), "agree": sum(r["agrees"] for r in done),
            "false_positive_labels": {"n": sum(1 for r in done if r["expected"] == "FALSE_POSITIVE"),
                                      "agree": sum(1 for r in done if r["expected"] == "FALSE_POSITIVE" and r["agrees"])},
            "real_error_labels": {"n": sum(1 for r in done if r["expected"] == "REAL_ERROR"),
                                  "agree": sum(1 for r in done if r["expected"] == "REAL_ERROR" and r["agrees"])},
            "unanimous": sum(1 for r in done if max(r["tally"].values()) == VOTES),
            "by_kind": {k: {"n": sum(1 for r in done if r.get("kind") == k), "agree": sum(1 for r in done if r.get("kind") == k and r["agrees"])}
                        for k in sorted({r.get("kind") for r in done if r.get("kind")})},
            "spend_usd": round(sum((json.loads(l).get("cost_usd") or 0) for l in open(out / "api_ledger.jsonl")), 3)}
    (out / "SUMMARY.json").write_text(json.dumps(summ, indent=1)); print(json.dumps(summ))


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1]).expanduser(), "--dry" in sys.argv))
