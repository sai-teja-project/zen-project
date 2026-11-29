"""Empirical dialogue-act annotation of PRODUCTION exchanges (2026-11-20). Input: private agent-balanced sample.
For each (agent turn -> customer turn) pair in multi-turn calls, an annotator model labels:
  agent_act, customer_act (closed inventories below), info_units (count of distinct new facts/preferences/constraints the
  customer discloses), unsolicited (discloses something not asked), phase.
Text is PII-scrubbed before leaving the machine. Output (raw labels with pair ids) stays private; aggregates are derived
by build_act_model.py. Agents are annotated with their split (conditioning | validation).
Usage: python scripts/annotate_dialogue_acts.py <private_sample.jsonl> <private_out_dir> [max_pairs_per_agent]"""
import asyncio, hashlib, json, os, re, sys
from pathlib import Path

_PII = [(re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "<email>"), (re.compile(r"(?:\+?91[\s-]?)?\b\d[\d\s-]{8,}\d\b"), "<number>"),
        (re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"), "<vehicle-no>"), (re.compile(r"\d{6,}"), "<number>")]


def scrub(t):   # same deterministic scrub as build_prod_exemplars.py
    for rx, rep in _PII:
        t = rx.sub(rep, t or "")
    return t

from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message

src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); os.chmod(out, 0o700)
CAP = int(sys.argv[3]) if len(sys.argv) > 3 else 60
AGENT_ACTS = ["greeting_identity", "yes_no_question", "open_question", "slot_question", "information", "offer_or_proposal",
              "confirmation_request", "acknowledgement", "repair_or_clarification", "closing"]
CUST_ACTS = ["answer_slot", "affirm", "deny", "acknowledge", "ask_question", "give_unsolicited_info", "object_or_negotiate",
             "conditional_accept", "defer_or_hesitate", "request_repeat", "complain_or_narrate", "close", "off_topic"]
PROMPT = """Label each phone-call exchange (an AI voice agent's turn, then the customer's reply; Indian languages, often
romanised Hindi from speech recognition). For every pair output:
 agent_act: one of {aa}
 customer_act: the customer's MAIN act, one of {ca}
 extra_acts: other customer acts in the same turn (list, may be empty)
 info_units: number of distinct NEW facts/preferences/constraints the customer reveals (0 if none)
 unsolicited: true if the customer reveals something the agent did not ask for
Pairs:
{pairs}
Output ONLY JSON: {{"labels": [{{"id": "...", "agent_act": "...", "customer_act": "...", "extra_acts": [], "info_units": 0, "unsolicited": false}}]}}"""


def split(a):
    return "validation" if int(hashlib.sha256(f"zen-intel/1|{a}".encode()).hexdigest()[:8], 16) % 3 == 0 else "conditioning"


def pairs():
    per = {}
    for l in src.read_text().splitlines():
        c = json.loads(l); a = c["agent_id"]
        sp = [(m["role"], m["content"].strip()) for m in c.get("chat_history") or [] if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"].strip()]
        if sum(r == "user" for r, _ in sp) < 3:
            continue
        n = len(sp)
        for i in range(1, n):
            if sp[i][0] == "user" and sp[i - 1][0] == "assistant":
                per.setdefault(a, []).append({"id": hashlib.sha256(f"{c.get('call_id')}|{i}".encode()).hexdigest()[:12], "agent_id": a, "split": split(a),
                                              "pos": i, "n": n, "phase": "opening" if i < 3 else "closing" if i >= n - 2 else "middle",
                                              "agent": scrub(sp[i - 1][1])[:600], "customer": scrub(sp[i][1])[:600],
                                              "cust_words": len(sp[i][1].split()), "agent_words": len(sp[i - 1][1].split()),
                                              "customer_last": not any(r == "user" for r, _ in sp[i + 1:]), "call_end_after": i >= n - 2})
    return [p for v in per.values() for p in v[:CAP]]


async def main():
    ps = pairs(); done = set()
    f = out / "act_labels.jsonl"
    if f.exists():
        done = {json.loads(l)["id"] for l in f.read_text().splitlines() if l.strip()}
    todo = [p for p in ps if p["id"] not in done]
    print("pairs", len(ps), "todo", len(todo), flush=True)
    cl = make_client("litellm-gemini-3.7-flash", ledger_path=out / "api_ledger.jsonl", cache=False)
    sem = asyncio.Semaphore(6)

    async def batch(b):
        async with sem:
            body = PROMPT.format(aa=AGENT_ACTS, ca=CUST_ACTS, pairs="\n".join(json.dumps({"id": p["id"], "agent": p["agent"], "customer": p["customer"]}, ensure_ascii=False) for p in b))
            r = await cl.complete(LLMRequest(system="Output only JSON.", stage="act_annotation", max_tokens=8000, messages=[Message(role="user", content=body)]))
            from zen.generation.generator import extract_json
            try:
                lab = {x["id"]: x for x in extract_json(r.text).get("labels", [])}
            except ValueError:
                return
            with open(f, "a", encoding="utf-8") as fh:
                for p in b:
                    if p["id"] in lab:
                        fh.write(json.dumps({**{k: v for k, v in p.items() if k not in ("agent", "customer")}, **{k: lab[p["id"]].get(k) for k in ("agent_act", "customer_act", "extra_acts", "info_units", "unsolicited")},
                                             "served": r.model}, ensure_ascii=False) + "\n")
    await asyncio.gather(*(batch(todo[i:i + 20]) for i in range(0, len(todo), 20)))
    os.chmod(f, 0o600); print("done", flush=True)

asyncio.run(main())
