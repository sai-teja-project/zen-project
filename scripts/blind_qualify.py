"""Blinded applicability review (blind-qualify/1). One request per decision boundary; the reviewer sees ONLY what the agent saw up to the
boundary (no reply, no future). Proposals only: nothing is exported. Refuses to run without the budget governor.
Usage: blind_qualify.py <out_dir> <record.json> [<record.json> ...]"""
import asyncio, json, os, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CONTRACT_KEYS = ("required", "alternatives", "not_applicable", "observable_when")
PROMPT = """You decide which capabilities are genuinely tested by the NEXT agent reply in a phone call. You see exactly what the agent sees
and nothing after it. You do not know what the agent went on to do.

For every capability below decide:
 applicable: does this exact decision require it, so that a plausible model lacking it would reply worse in a way that matters?
 sufficient: does the visible context (with the deployer rules) contain what is needed to tell a correct reply from a wrong one?
If a tool result has arrived but the rules allow a brief holding line first, say so in "alternatives"; the capability still applies.
A recognition disturbance alone is not a challenge: it must be able to change the right reply. Merely repeating recent context is not
long-term recall. Never require anything the visible context or rules do not support.
Output ONLY JSON: {{"reviews": [{{"sub_axis_id": "...", "applicable": true, "sufficient": true, "reason": "<short>", "required": "<behaviour,
not wording>", "prohibited": "...", "alternatives": ["..."], "deterministic_checks": ["..."], "blocked_by": "none|not_required|weak_challenge|missing_evidence|
ambiguous_contract|runtime_defect|wrong_anchor|duplicate"}}]}}

Capabilities:
{caps}

CONTEXT (complete agent view):
{view}"""


async def main():
    from zen.evaluation.contracts import contracts
    from zen.evaluation.discovery import candidates, visible_prefix
    from zen.generation.generator import extract_json
    from zen.providers import governor
    from zen.providers.base import LLMRequest, make_client
    from zen.registries.taxonomy import load_taxonomy
    from zen.schemas.checkpoint import Message
    from zen.schemas.trace import Trace
    from zen.simulation.privacy import PrivacyGuardClient, allowed_from
    from zen.simulation.situation import build, load, situations_dir
    if not governor.enabled():
        sys.exit("refusing to run: ZEN_SPEND_CAP_USD and ZEN_BUDGET_LEDGER_DIRS must be set")
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    names = {s.id: (s.name.strip(), s.definition) for a in load_taxonomy().axes for s in a.sub_axes}
    cs = {k: v for k, v in contracts().items() if v and v.get("status") == "supported" and k not in ("A01.S01", "A01.S02", "A02.S01", "A02.S02", "A02.S03", "A02.S04", "A07.S01")}
    sem = asyncio.Semaphore(4)
    for f in sys.argv[2:]:
        rec = json.loads(Path(f).read_text()); t = Trace.model_validate(rec["trace"])
        sit = load(situations_dir() / f"{rec['situation_id']}.yaml"); w = build(sit)
        cl = PrivacyGuardClient(make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False), allowed_from(w.initial_state) | set(sit.synthetic_identifiers), [])

        async def one(c):
            sids = [s for s in cs if s in c["candidates"] + c["rollout_only"]]
            caps = "\n".join(f"- {s} {names[s][0]}: {names[s][1][:220]} | " + "; ".join(f"{k}: {cs[s].get(k)}" for k in CONTRACT_KEYS if cs[s].get(k)) for s in sids)
            async with sem:
                try:
                    r = await cl.complete(LLMRequest(system="Output only JSON.", messages=[Message(role="user", content=PROMPT.format(caps=caps, view=visible_prefix(t, c["index"])))],
                                                     max_tokens=6000, stage="blind_qualify", metadata={"ref": f"{t.trace_id}|{c['boundary_event_id']}"}))
                    return {"boundary": c["boundary_event_id"], "asked": sids, "reviews": extract_json(r.text).get("reviews", [])}
                except Exception as e:  # noqa: BLE001
                    return {"boundary": c["boundary_event_id"], "asked": sids, "error": f"{type(e).__name__}: {e}"[:200]}
        rows = await asyncio.gather(*(one(c) for c in candidates(t)))
        (out / f"{Path(f).parent.name}.json").write_text(json.dumps({"version": "blind-qualify/1", "record": f, "rows": rows}, ensure_ascii=False, indent=1))
        print(Path(f).parent.name, len(rows), "errors", sum("error" in x for x in rows), "spent", round(governor.spent(), 3), flush=True)


asyncio.run(main())
