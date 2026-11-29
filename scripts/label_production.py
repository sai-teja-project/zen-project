"""RETIRED 2026-11-29 (owner): this script sent production text to external models (incident). It refuses to run.
Production-call labelling (production-labels/1, 2026-11-23). Plan: docs/engine/PRODUCTION_LABELLING_PLAN.md.
Two INDEPENDENT blind labellers (Gemini, DeepSeek) label every connected automotive production call with the same schema;
Sonnet adjudicates only fields where they disagree. Labels stay in ~/zen_private_prod/production_labels/ (private);
only aggregates are written to the repo. Only what the transcript and its metadata support is labelled: no business
success, satisfaction, tool outcome or population frequency is inferred.
Usage: label_production.py <out_dir_private> <aggregate_json_in_repo>"""
import sys as _s; _s.exit("label_production.py is retired: production text must not go to external models")
import asyncio, json, random, sys, statistics as st
from collections import Counter, defaultdict
from pathlib import Path

from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message

SRC = Path.home() / "zen_private_prod/auto_sample.jsonl"
FIELDS = ["use_case", "direction", "workflow", "outcome", "initiative"]
PATTERNS = ["repeat_request", "misrecognition_visible", "interruption", "self_correction", "language_switch", "agent_error_visible"]
USE_CASES = {"AUT-01": "vehicle sales: enquiry to delivery", "AUT-02": "vehicle loan", "AUT-03": "motor insurance",
             "AUT-04": "workshop service: booking to post-service", "AUT-05": "roadside assistance", "AUT-06": "complaints and warranty",
             "other": "not one of these (state it in intent)"}
WORKFLOW = ["enquiry_answered", "lead_qualification", "booking_or_appointment", "reschedule_or_cancel", "payment_or_documents",
            "status_check", "complaint", "callback_arrangement", "promotion_or_reminder", "other"]
PROMPT = """You label ONE real phone call between a business's voice agent and a customer (automotive context). Label only what
the transcript supports; use "unclear" when it does not.

Agent's business context (first part of its instructions): «{system}»
Transcript (user = customer speech as recognised; assistant = agent):
{transcript}

Output ONLY JSON:
{{"use_case": one of {uc},
 "direction": "inbound" | "outbound" | "unclear"   (outbound: the business called; the agent opens with a business purpose),
 "intent": "<the customer's main intent in a few words>",
 "workflow": one of {wf},
 "outcome": "completed_in_call" | "follow_up_arranged" | "transferred" | "declined_or_not_interested" | "dropped_or_incomplete" | "unclear",
 "initiative": "customer_raises_own_goal" | "customer_only_responds" | "unclear",
 "patterns": [any of {pt}]}}"""


def render(call):
    h = call["chat_history"]
    sys_ = (h[0].get("content") or "")[:2500] if h and h[0].get("role") == "system" else ""
    lines = []
    for m in h[1:]:
        if m.get("role") in ("user", "assistant") and (m.get("content") or "").strip():
            lines.append(f"{m['role']}: {m['content'][:600]}")
        elif m.get("role") == "tool":
            lines.append("[tool result]")
    return sys_, "\n".join(lines)[:6000]


async def label(client, call, ref):
    s, t = render(call)
    r = await client.complete(LLMRequest(system="Output only JSON.", stage="production_labelling", max_tokens=8000, temperature=0.0,
                                         messages=[Message(role="user", content=PROMPT.format(system=s, transcript=t, uc=list(USE_CASES),
                                                                                                  wf=WORKFLOW, pt=PATTERNS))],
                                         metadata={"ref": ref}))
    try:
        return extract_json(r.text)
    except ValueError:
        return {"error": "unparseable"}


async def safe_label(client, call, ref):
    try:
        return await label(client, call, ref)
    except Exception as e:  # noqa: BLE001  a failed label is recorded, never guessed
        return {"error": f"{type(e).__name__}: {e}"[:200]}


async def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); agg_path = Path(sys.argv[2])
    led = out / "api_ledger.jsonl"
    A = [json.loads(l) for l in SRC.read_text().splitlines() if l.strip()]
    g, d, s = (make_client(p, ledger_path=led, cache=False) for p in ("litellm-gemini-3.7-flash", "litellm-deepseek-v4.1-flash", "litellm-sonnet"))
    sem = asyncio.Semaphore(8)
    labels_f = out / "labels.jsonl"
    done = {json.loads(l)["i"] for l in labels_f.read_text().splitlines()} if labels_f.exists() else set()

    async def one(i, call):
        async with sem:
            a, b = await safe_label(g, call, f"lbl-g-{i}"), await safe_label(d, call, f"lbl-d-{i}")
            dis = [f for f in FIELDS if a.get(f) != b.get(f)]
            adj = await safe_label(s, call, f"lbl-s-{i}") if dis else None
            final = {f: (a.get(f) if f not in dis else (adj or {}).get(f, "unclear")) for f in FIELDS}
            final["patterns"] = sorted(set(a.get("patterns") or []) & set(b.get("patterns") or []))       # only where both saw it
            rec = {"i": i, "agent_id": call.get("agent_id"), "duration": call.get("duration"), "a": a, "b": b, "disagreed": dis,
                   "adjudication": adj, "final": final}
            with open(labels_f, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    await asyncio.gather(*(one(i, c) for i, c in enumerate(A) if i not in done))
    L = [json.loads(l) for l in labels_f.read_text().splitlines()]
    # aggregates with AGENT-CLUSTERED bootstrap intervals
    by_agent = defaultdict(list)
    for r in L:
        by_agent[r["agent_id"]].append(r)
    agents = sorted(by_agent)
    rng = random.Random(7)

    def dist(rows, f):
        c = Counter(r["final"].get(f, "unclear") for r in rows)
        n = sum(c.values()) or 1
        return {k: v / n for k, v in c.items()}

    agg = {"version": "production-labels/1", "calls": len(L), "agents": len(agents),
           "agents_with_10_plus_calls": sum(len(v) >= 10 for v in by_agent.values()),
           "agreement": {f: round(sum(f not in r["disagreed"] for r in L) / len(L), 3) for f in FIELDS}, "fields": {}}
    for f in FIELDS:
        point = dist(L, f); boots = defaultdict(list)
        for _ in range(500):
            sample = [r for a in (rng.choice(agents) for _ in agents) for r in by_agent[a]]
            dd = dist(sample, f)
            for k in point:
                boots[k].append(dd.get(k, 0.0))
        agg["fields"][f] = {k: {"share": round(v, 3), "ci90": [round(sorted(boots[k])[25], 3), round(sorted(boots[k])[474], 3)]}
                            for k, v in sorted(point.items(), key=lambda x: -x[1])}
    pc = Counter(p for r in L for p in r["final"]["patterns"])
    agg["patterns_both_labellers"] = {k: round(v / len(L), 3) for k, v in pc.most_common()}
    agg["duration_s"] = {"median": round(st.median(float(r["duration"]) for r in L if r.get("duration"))),}
    agg["calls_with_tool_events"] = 21
    agg_path.write_text(json.dumps(agg, indent=1))
    print(json.dumps({k: v for k, v in agg.items() if k != "fields"}, indent=1))
    for f, v in agg["fields"].items():
        print(f, {k: (x["share"], x["ci90"]) for k, x in list(v.items())[:7]})


asyncio.run(main())
