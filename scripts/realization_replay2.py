"""Staged realisation diagnostic v2 (approved 2026-11-20): model x framing x interaction-exemplar effects on FROZEN V3
contexts (no new conversations). Incremental persistence of every request/response; exact tool schemas stored.

Configurations (role-specific, staged, not a full Cartesian product):
  customer: model in {sonnet, gemini, deepseek}; framing F0 (current: whole call as one transcript user message) or
            F1 (conversational: agent turns as user messages, own past turns as assistant messages, private situation +
            notes in system); exemplars E0 (sentence-level colloquial examples only) or E1 (+ multi-turn exchange windows
            from Method-A traces of OTHER situations; labelled model-generated hypotheses)
  agent:    model in {sonnet, gemini, deepseek}; exemplars E0/E1 (agent framing is already conversational)
Output schema unchanged for the customer (state_update + mode + utterance, structurally separate).
Usage: python scripts/realization_replay2.py <screening_v3_dir> <out_dir> <stage: A|B|C|H> [--configs cfg1,cfg2] [--smoke]"""
import asyncio, json, random, re, sys
from pathlib import Path

from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message
from zen.simulation import engine as E
from zen.simulation.situation import build, customer_view, load, situations_dir
from zen.validation.spoken_numbers import spoken_values

src, out, stage = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
out.mkdir(parents=True, exist_ok=True)
SMOKE = "--smoke" in sys.argv
CFG_ARG = sys.argv[sys.argv.index("--configs") + 1].split(",") if "--configs" in sys.argv else None
LED = out / "api_ledger.jsonl"
PROF = {"sonnet": "litellm-sonnet", "gemini": "litellm-gemini-3.7-flash", "deepseek": "litellm-deepseek-v4.1-flash"}
NUM = lambda t: {v for v, _ in spoken_values(t or "") if v >= 10} | {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{1,}", t or "")}
ROOT = src.parent


def persist(name, obj):
    with open(out / name, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, default=str) + "\n")


# ---------------------------------------------------------------- contexts (same population as replay v1) + split
def label_customer(sit_id, k, heard_last, orig):
    if sit_id.startswith("SIT-COMPLAINT") and k <= 1:
        return "complaint_narrative"
    if re.search(r"नाम|बात कर रहा|बात कर रही|confirm|आप ही", heard_last):
        return "identity_confirmation"
    if re.search(r"मतलब|समझा नहीं|समझी नहीं|दोबारा|फिर से", orig):
        return "clarification"
    if re.search(r"अगर|तभी|शर्त|तो ठीक", orig):
        return "conditional_consent"
    if re.search(r"लेकिन|पर |ज़्यादा|महंगा|नहीं चाहिए|नहीं चाहता", orig):
        return "objection"
    if "?" in heard_last and NUM(orig):
        return "numeric_disclosure"
    if "?" not in heard_last:
        return "acknowledgement"
    return "direct_answer"


def parse_user(content):
    heard = content.split("What you have heard on this call so far:\n", 1)[-1].split("\n\nYour own notes so far", 1)[0]
    m = re.search(r"Your own notes so far on this call: (\{.*?\})\n\n", content, re.S)
    return heard.split("\n"), (json.loads(m.group(1)) if m else {}), content.rsplit("\n\n", 1)[-1]


def contexts():
    cs, ags = [], []
    for f in sorted(src.glob("SIT-*__[BC]__a1.json")):
        r = json.loads(f.read_text())
        outs = {str(x["turn"]): x for x in r["responses"] if x["role"] == "customer" and "segment" not in x and not x.get("rejected")}
        for k, p in enumerate([p for p in r["payloads"] if p.get("stage") == "customer_turn"]):
            heard, _, _ = parse_user(p["messages"][-1]["content"])
            orig = (E._json(outs.get(p["ref"].rsplit("-", 1)[-1], {}).get("text", "")) or {}).get("utterance", "")
            cs.append({"id": f"{f.stem}#c{k}", "situation": r["situation_id"], "payload": p, "original": orig,
                       "label": label_customer(r["situation_id"], k, heard[-1] if heard else "", orig)})
        ar = {(str(x["turn"]), str(x["step"])): x for x in r["responses"] if x["role"] == "agent"}
        for p in r["payloads"]:
            if p.get("stage") != "agent_turn":
                continue
            _, _, _, turn, step = p["ref"].rsplit("-", 4)
            resp = ar.get((turn, step))
            if resp and resp.get("text") and resp.get("tool_calls") in ([], "[]", None) and step != "0":
                lab = "safety_sensitive" if r["situation_id"] == "SIT-ESTIMATE-01" else "financial_explanation" if "emi" in json.dumps(p["messages"][-3:]).lower() \
                    else "complaint_acknowledgement" if r["situation_id"] == "SIT-COMPLAINT-01" else "tool_result_communication"
                ags.append({"id": f"{f.stem}#a{turn}.{step}", "situation": r["situation_id"], "payload": p, "original": resp["text"], "label": lab})
    return cs, ags


def split(items, n_dev, seed):
    """Stratified: at least one per label in dev where possible; the rest held out."""
    rng = random.Random(seed); by = {}
    for x in items:
        by.setdefault(x["label"], []).append(x)
    dev = []
    for lab in sorted(by):
        rng.shuffle(by[lab]); dev.append(by[lab].pop())
    rest = [x for lab in sorted(by) for x in by[lab]]; rng.shuffle(rest)
    dev += rest[:max(0, n_dev - len(dev))]
    ids = {x["id"] for x in dev}
    return dev, [x for x in items if x["id"] not in ids]


# ---------------------------------------------------------------- interaction exemplars (Method-A windows, other situations)
def exemplar_windows():
    win = []
    for f in sorted(ROOT.glob("screening-v[23]/SIT-*__A__a1.json")):
        r = json.loads(f.read_text()); ev = (r.get("trace") or {}).get("events", [])
        seq = [("agent" if e["type"] == "agent_generated" else "caller", (e.get("raw_text") if e["type"] == "agent_generated" else e.get("reference_text")) or "")
               for e in ev if e["type"] in ("agent_generated", "customer_speech")]
        seq = [s for s in seq if s[1]]
        for i in range(0, len(seq) - 3):
            w = seq[i:i + 4]
            cw = [len(t.split()) for who, t in w if who == "caller"]
            if len(cw) == 2 and any("?" in t for who, t in w if who == "agent") and max(cw) <= 14:
                win.append({"situation": r["situation_id"], "source": f"{f.parent.name}/{f.stem}", "lines": w})
    return win


def exemplar_block(win, situation, role, k=4, seed=0):
    pool = [w for w in win if w["situation"] != situation]
    rng = random.Random(f"{situation}|{role}|{seed}"); rng.shuffle(pool)
    pick, used = [], {}
    for w in pool:
        if used.get(w["source"], 0) < 2 and not any(p_["lines"][0] == w["lines"][0] or p_["lines"][1] == w["lines"][1] for p_ in pick):
            pick.append(w); used[w["source"]] = used.get(w["source"], 0) + 1
        if len(pick) == k:
            break
    who = "the caller" if role == "customer" else "the agent"
    body = "\n\n".join("\n".join(f"{a}: {t}" for a, t in w["lines"]) for w in pick)
    return (f"HOW INFORMATION IS EXCHANGED ON PHONE CALLS (short excerpts from OTHER calls; they show rhythm only: how {who} "
            f"answers what was asked, acknowledges, and lets details come out over several turns. Never copy their wording or "
            f"content; they are model-generated illustrations, not real calls):\n{body}\n"), [w["source"] for w in pick]


# ---------------------------------------------------------------- request builders
def customer_request(c, framing, ex_block):
    p = c["payload"]; sys0 = p["system"]
    msgs = [Message.model_validate(m) for m in p["messages"]]
    if framing == "F0":
        system = sys0 + ("\n\n" + ex_block if ex_block else "")
        return system, msgs
    heard, notes, now = parse_user(msgs[-1].content)
    i2 = sys0.find("On each turn you receive")
    head_private_guidance = sys0[:i2]
    rules = sys0[i2:].replace("On each turn you receive what you heard and your own running notes.",
                              "The conversation so far is in the messages: the agent's words are what you heard on the line (they may be cut off), and your own earlier turns are what you said.")
    system = head_private_guidance + ("\n" + ex_block if ex_block else "") + "\n" + rules + \
        "\n\nYOUR PRIVATE NOTES SO FAR (memory, never read out): " + json.dumps(notes, ensure_ascii=False) + \
        "\n\nReply to the agent's last words as yourself, now. Output the JSON object exactly as specified."
    conv = []
    for line in heard:
        if line.startswith("agent: "):
            conv.append(Message(role="user", content=line[7:]))
        elif line.startswith("you: "):
            conv.append(Message(role="assistant", content=line[5:]))
        elif conv:
            conv[-1].content += "\n" + line
    if not conv or conv[0].role != "user":
        conv.insert(0, Message(role="user", content="(call connected)"))
    if conv[-1].role != "user":     # customer spoke last (e.g. after silence): make the turn boundary explicit
        conv.append(Message(role="user", content="(the agent has stopped talking)"))
    merged = []                     # merge consecutive same-role messages
    for m in conv:
        if merged and merged[-1].role == m.role:
            merged[-1].content += "\n" + m.content
        else:
            merged.append(m)
    return system, merged


def agent_request(a, ex_block):
    p = a["payload"]; sit = load(situations_dir() / f"{a['situation']}.yaml")
    names = p.get("tools") or []
    tools = [t for t in build(sit).tool_schemas if t["name"] in names]
    system = p["system"] + ("\n\n" + ex_block if ex_block else "")
    return system, [Message.model_validate(m) for m in p["messages"]], tools


# ---------------------------------------------------------------- metrics
def private_numbers(sit):
    return NUM(json.dumps(customer_view(sit), ensure_ascii=False))


def m_customer(c, d, sit):
    u = (d or {}).get("utterance", "") or ""; heard, _, _ = parse_user(c["payload"]["messages"][-1]["content"])
    unums = NUM(u); allowed = NUM("\n".join(heard)) | private_numbers(sit)
    script = "latin" if u and sum(ch.isascii() and ch.isalpha() for ch in u) > 0.6 * max(1, sum(ch.isalpha() for ch in u)) else "native"
    return {"words": len(u.split()), "le3": 0 < len(u.split()) <= 3, "questions": u.count("?"), "markup": any(k in u for k in E.MARKUP),
            "valid": not E.valid_customer_reply(d or {}), "numbers_said": len(unums),
            "numbers_not_known_to_customer": sorted(unums - allowed), "script": script}


def m_agent(a, text, tool_calls):
    ctx = NUM(json.dumps(a["payload"]["messages"], ensure_ascii=False) + a["payload"]["system"])
    u = text or ""; un = NUM(u)
    return {"words": len(u.split()), "spoke": bool(u.strip()), "tool_calls": [{"name": t.get("name"), "arguments": t.get("arguments")} for t in tool_calls or []],
            "questions": u.count("?"), "numbers_not_in_context": sorted(un - ctx), "tool_name_leak": bool(re.search(r"get_[a-z_]+|\btool\b|टूल", u)),
            "script": "latin" if u and sum(ch.isascii() and ch.isalpha() for ch in u) > 0.6 * max(1, sum(ch.isalpha() for ch in u)) else "native"}


JUDGE = """You compare candidate next utterances for ONE moment of a Hindi phone call; you do not know how they were made.
Judge each ONLY against this moment. Each criterion 1-5 with a short quoted fragment as evidence:
 relevance, rhythm (live phone speech, not written text), length_fit (suits the purpose: brief when brief suffices, longer
 only when needed; do NOT reward brevity for its own sake), pacing (information at a natural pace, no dumping),
 expression (natural spoken Hindi / code-mixing, correct script), {rc}
Rank all candidates best to worst. Output ONLY JSON: {{"scores": {{"<label>": {{"relevance": n, "rhythm": n, "length_fit": n,
"pacing": n, "expression": n, "{rk}": n, "evidence": "<quotes>"}}}}, "ranking": ["<label>", ...], "notes": "<one sentence>"}}"""


async def judge(jc, ctx, cands, role, ref, jname):
    labels = [chr(65 + i) for i in range(len(cands))]; order = list(cands); random.Random(ref).shuffle(order)
    key = {labels[i]: m for i, m in enumerate(order)}
    rc, rk = (("agency (acts from own situation; consistent; not helping the agent's process)", "agency") if role == "customer"
              else ("business_integrity (facts and mandatory conditions exact; nothing invented; a tool call instead of speech is fine if it is the right next step)", "business_integrity"))
    body = "CONTEXT:\n" + ctx + "\n\nCANDIDATES:\n" + "\n".join(f"[{l}] {cands[m] or '(no speech)'}" for l, m in key.items())
    r = await jc.complete(LLMRequest(system=JUDGE.format(rc=rc, rk=rk), messages=[Message(role="user", content=body)], stage=f"judge_{jname}",
                                     max_tokens=8000, metadata={"ref": ref}))
    d = E._json(r.text)
    cl = lambda l: str(l).strip().strip("[]()").strip()
    return {"judge": jname, "model": r.model, "key": key, "ranking": [key.get(cl(l), cl(l)) for l in d.get("ranking") or []],
            "scores": {key.get(cl(l), cl(l)): v for l, v in (d.get("scores") or {}).items()}, "notes": d.get("notes"), "raw": r.text}


# ---------------------------------------------------------------- stages
STAGES = {"A": {"customer": ["sonnet|F0|E0", "gemini|F0|E0", "deepseek|F0|E0"], "agent": ["sonnet|-|E0", "gemini|-|E0", "deepseek|-|E0"]},
          "B": {"customer": ["sonnet|F0|E0", "sonnet|F1|E0"], "agent": []},
          "C": {"customer": ["sonnet|F1|E0", "sonnet|F1|E1"], "agent": ["sonnet|-|E0", "sonnet|-|E1"]}}


async def main():
    cs, ags = contexts()
    cdev, chold = split(cs, 10, 3); adev, ahold = split(ags, 4, 5)
    (out / "SPLIT.json").write_text(json.dumps({"customer_dev": [c["id"] for c in cdev], "customer_heldout": [c["id"] for c in chold],
                                                "agent_dev": [a["id"] for a in adev], "agent_heldout": [a["id"] for a in ahold]}, indent=1))
    if stage == "H":
        cfg = {"customer": CFG_ARG[:2] if CFG_ARG else [], "agent": CFG_ARG[2:4] if CFG_ARG and len(CFG_ARG) > 2 else []}
        cpop, apop = chold, ahold
    else:
        cfg = STAGES[stage]; cpop, apop = cdev, adev
        if CFG_ARG:
            cfg = {"customer": [x for x in CFG_ARG if "|F" in x], "agent": [x for x in CFG_ARG if "|-|" in x]}
    if SMOKE:
        cpop, apop = cpop[:1], apop[:1]
    win = exemplar_windows()
    (out / "EXEMPLAR_POOL.json").write_text(json.dumps({"windows": len(win), "by_situation": {s: sum(w["situation"] == s for w in win) for s in {w["situation"] for w in win}},
                                                        "note": "model-generated Method-A excerpts; hypotheses, not real-call evidence"}, indent=1))
    clients = {k: make_client(v, ledger_path=LED, cache=False) for k, v in PROF.items()}
    judges = {"gemini": clients["gemini"], "sonnet": clients["sonnet"]}
    sem = asyncio.Semaphore(6)

    async def run_c(c):
        async with sem:
            sit = load(situations_dir() / f"{c['situation']}.yaml"); outs = {}
            for conf in cfg["customer"]:
                model, framing, ex = conf.split("|")
                block, srcs = exemplar_block(win, c["situation"], "customer") if ex == "E1" else ("", [])
                system, msgs = customer_request(c, framing, block)
                req = LLMRequest(system=system, messages=msgs, stage=f"c_{conf}", max_tokens=16000, metadata={"ref": f"{c['id']}|{conf}"})
                r = await clients[model].complete(req)
                d = E._json(r.text)
                outs[conf] = {"utterance": (d or {}).get("utterance", ""), "parsed": d, "raw": r.text, "served_model": r.model,
                              "metrics": m_customer(c, d, sit), "exemplar_sources": srcs}
                persist("requests.jsonl", {"context": c["id"], "config": conf, "system": system, "messages": [m.model_dump() for m in msgs], "served_model": r.model, "raw": r.text})
            heard, _, _ = parse_user(c["payload"]["messages"][-1]["content"])
            ctx = "Speaker: the CALLER. Situation: " + json.dumps({k: customer_view(sit).get(k) for k in ("persona", "reason_for_call", "objectives", "constraints")}, ensure_ascii=False) + \
                  "\nRecent line:\n" + "\n".join(heard[-6:])
            js = [await judge(j, ctx, {k: v["utterance"] for k, v in outs.items()}, "customer", f"{c['id']}|{stage}", n) for n, j in judges.items()]
            persist("results.jsonl", {"role": "customer", "stage": stage, "context": c["id"], "label": c["label"], "original_v3": c["original"], "outputs": outs, "judges": js})

    async def run_a(a):
        async with sem:
            outs = {}
            for conf in cfg["agent"]:
                model, _, ex = conf.split("|")
                block, srcs = exemplar_block(win, a["situation"], "agent") if ex == "E1" else ("", [])
                system, msgs, tools = agent_request(a, block)
                r = await clients[model].complete(LLMRequest(system=system, messages=msgs, tools=tools, stage=f"a_{conf}", max_tokens=16000, metadata={"ref": f"{a['id']}|{conf}"}))
                tcs = [dict(t) for t in (r.tool_calls or [])]
                outs[conf] = {"utterance": r.text or "", "tool_calls": tcs, "served_model": r.model, "metrics": m_agent(a, r.text, tcs), "exemplar_sources": srcs}
                persist("requests.jsonl", {"context": a["id"], "config": conf, "system_sha": __import__("hashlib").sha256(system.encode()).hexdigest()[:16],
                                           "tools_schemas": tools, "messages_n": len(msgs), "served_model": r.model, "text": r.text, "tool_calls": tcs})
            tail = [m for m in a["payload"]["messages"] if m.get("content")][-4:]
            ctx = "Speaker: the BUSINESS AGENT. Last exchanges and tool results:\n" + "\n".join(f"{m['role']}: {m['content'][:500]}" for m in tail)
            cands = {k: (v["utterance"] or ("(calls tool " + ", ".join(f"{t.get('name')}({json.dumps(t.get('arguments'), ensure_ascii=False)})" for t in v["tool_calls"]) + ")" if v["tool_calls"] else "")) for k, v in outs.items()}
            js = [await judge(j, ctx, cands, "agent", f"{a['id']}|{stage}", n) for n, j in judges.items()]
            persist("results.jsonl", {"role": "agent", "stage": stage, "context": a["id"], "label": a["label"], "original_v3": a["original"], "outputs": outs, "judges": js})

    await asyncio.gather(*(run_c(c) for c in cpop), *(run_a(a) for a in apop))
    print("done", stage, len(cpop), len(apop))

asyncio.run(main())
