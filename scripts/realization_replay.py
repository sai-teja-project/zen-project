"""Controlled realisation replay diagnostic (approved 2026-11-20). NO new conversations: frozen V3 contexts only.

For each frozen customer-turn and agent-turn context (exact stored outbound payload), produce one output per mechanism:
  R0 current request (exact replay)
  R1 compact context (relevant private state + recent heard lines + live notes; trimmed colloquial examples)
  R2 one request: explicit communicative intention + selected facts, then speech (strictly separate JSON fields)
  R3 two requests: cognitive decision (intention, facts, conditions; no speech) -> separate speech realiser that sees
     only the intention, what was just heard and the speaking profile (no unrelated private information)
Same model profile for every mechanism (litellm-sonnet). Deterministic metrics + blind paired judgement (Gemini, labels
shuffled, evidence quotes required). Writes every request, response, metric and judgement to <out>.
Usage: python scripts/realization_replay.py <screening_dir> <out_dir>"""
import asyncio, json, random, re, sys
from pathlib import Path

from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message
from zen.simulation import engine as E
from zen.simulation.privacy import PrivacyGuardClient, allowed_from
from zen.simulation.situation import build, customer_view, load, situations_dir
from zen.validation.spoken_numbers import spoken_values

src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
LED = out / "api_ledger.jsonl"
NUM = lambda t: {v for v, _ in spoken_values(t or "") if v >= 10} | {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]{1,}", t or "")}

PRAG = """Speak the way this person actually talks on the phone in {language}: react to what was just said; if a word or a
short phrase answers it, that is enough; reveal details when they become relevant; speak at length only when it is natural
(telling your problem, a grievance, explaining why something does not work for you). No recaps, no bundled questions."""

R2_SCHEMA = """Output ONLY one JSON object. First decide, then speak:
{{"intention": {{"act": "answer|acknowledge|ask|object|clarify|explain|agree_conditionally|decline|other",
                "share": ["the specific facts/opinions you will say now"], "conditions": ["any condition you attach"],
                "withhold": ["what you deliberately keep back for now"]}},
  "state_update": {{"learned": [], "open_questions": [], "commitments": [], "decision": "<open / decided / deferred>"}},
  "mode": "reply" | "silent" | "hang_up",
  "utterance": "<only the words you say aloud now; it expresses exactly the intention, nothing more>"}}"""

R3_COG_SCHEMA = """Output ONLY one JSON object. Decide what you will communicate now; do NOT write the words you say:
{{"intention": {{"act": "answer|acknowledge|ask|object|clarify|explain|agree_conditionally|decline|other",
                "share": ["the specific facts/opinions you will say now"], "conditions": ["any condition you attach"]}},
  "state_update": {{"learned": [], "open_questions": [], "commitments": [], "decision": "<open / decided / deferred>"}},
  "mode": "reply" | "silent" | "hang_up"}}"""

REALISER = """You turn a caller's decided intention into the exact words they say aloud on a phone call, in {language}.
You are given only: what was just said on the line, the caller's speaking profile, and the intention (act, what to share,
conditions). Say exactly that intention, as this person would say it, in spoken {language} (code-mixing as natural).
Do not add facts, numbers, opinions or requests that are not in the intention; do not drop a condition; do not change the
decision. Short when the act is short; longer only when the content needs it.
{guidance}
Output ONLY JSON: {{"utterance": "<the words>"}}"""

AG_R2 = """

OUTPUT FOR THIS TURN (diagnostic): you are speaking to the caller now (no further tool calls). Output ONLY one JSON object:
{"intention": {"act": "...", "facts": ["exact values/statements you will say, as given by tools or the caller"],
               "conditions": ["mandatory conditions/caveats you must state"], "question": "<the one question you ask, or empty>"},
 "utterance": "<the exact words you say aloud now; expresses exactly the intention>"}"""
AG_R3 = """

OUTPUT FOR THIS TURN (diagnostic): you are speaking to the caller now (no further tool calls). Decide what to communicate;
do NOT write the words. Output ONLY one JSON object:
{"intention": {"act": "...", "facts": ["exact values/statements, as given by tools or the caller"],
               "conditions": ["mandatory conditions/caveats you must state"], "question": "<the one question you ask, or empty>"}}"""
AG_REAL = """You turn a reference agent's decided intention into the exact words it says aloud on a phone call, in {language}.
You get only the caller's last words and the intention. Say every fact and every condition exactly (numbers unchanged, said
the way people say them in India), ask the question if there is one, nothing else. No tool names, no internal systems.
{voice}
{guidance}
Output ONLY JSON: {{"utterance": "<the words>"}}"""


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
    notes = json.loads(m.group(1)) if m else {}
    now = content.rsplit("\n\n", 1)[-1]
    return heard.split("\n"), notes, now


async def call(cl, system, messages, stage, ref, tools=None):
    r = await cl.complete(LLMRequest(system=system, messages=messages, tools=tools or [], stage=stage, max_tokens=16000, metadata={"ref": ref}))
    return r.text or "", [dict(t) for t in (getattr(r, "tool_calls", None) or [])]


async def customer_variants(cl, sit, pay, orig, k):
    msgs = [Message.model_validate(m) for m in pay["messages"]]
    sys0 = pay["system"]
    heard, notes, now = parse_user(msgs[-1].content)
    i1, i2 = sys0.find("YOUR PRIVATE SITUATION"), sys0.find("On each turn you receive")
    priv_end = sys0.find("}", sys0.rfind('"speech_profile"', i1, i2)) + 1 if '"speech_profile"' in sys0[i1:i2] else sys0.find("\n\n", i1 + 200)
    guidance = sys0[priv_end:i2].strip()
    head, rules = sys0[:i1], sys0[i2:]
    rules_no_schema = rules.split("Output ONLY")[0]
    cv = customer_view(sit)
    compact = {k_: cv.get(k_) for k_ in ("persona", "reason_for_call", "objectives", "beliefs", "constraints", "decision_rules", "trust", "speech_profile")}
    res = {}
    t, _ = await call(cl, sys0, msgs, "replay_R0", f"cust-{k}-R0"); res["R0"] = {"raw": t, "parsed": E._json(t), "requests": 1}
    sys1 = head + "YOUR PRIVATE SITUATION (never recite it; reveal things only when you would in real life):\n" + json.dumps(compact, ensure_ascii=False) + \
        "\n\n" + guidance[:1500] + "\n\n" + rules
    live = {k_: notes.get(k_) for k_ in ("open_questions", "commitments", "decision", "trust") if notes.get(k_)}
    u1 = "What you have heard recently on this call:\n" + "\n".join(heard[-10:]) + "\n\nYour live notes: " + json.dumps(live, ensure_ascii=False) + "\n\n" + now
    t, _ = await call(cl, sys1, [Message(role="user", content=u1)], "replay_R1", f"cust-{k}-R1"); res["R1"] = {"raw": t, "parsed": E._json(t), "requests": 1}
    sys2 = head + sys0[i1:i2] + rules_no_schema + R2_SCHEMA
    t, _ = await call(cl, sys2, msgs, "replay_R2", f"cust-{k}-R2"); res["R2"] = {"raw": t, "parsed": E._json(t), "requests": 1}
    sys3 = head + sys0[i1:i2] + rules_no_schema + R3_COG_SCHEMA
    t, _ = await call(cl, sys3, msgs, "replay_R3_cog", f"cust-{k}-R3c"); cog = E._json(t)
    rs = REALISER.format(language=sit.language, guidance=guidance[:1500]) + "\n" + PRAG.format(language=sit.language) + \
        "\nSpeaking profile: " + json.dumps(cv.get("speech_profile") or {}, ensure_ascii=False)
    ru = "Just said on the line:\n" + "\n".join(heard[-4:]) + "\n\nIntention: " + json.dumps(cog.get("intention") or {}, ensure_ascii=False) + \
        f"\nMode: {cog.get('mode', 'reply')}"
    t2, _ = await call(cl, rs, [Message(role="user", content=ru)], "replay_R3_speech", f"cust-{k}-R3s")
    res["R3"] = {"raw": t2, "cognitive_raw": t, "parsed": {**cog, "utterance": E._json(t2).get("utterance", "")}, "requests": 2,
                 "realiser_input_chars": len(rs) + len(ru)}
    return res, heard


async def agent_variants(cl, sit, pay, k):
    msgs = [Message.model_validate(m) for m in pay["messages"]]
    names = pay.get("tools") or []          # stored payloads keep tool NAMES; rebuild the exact schemas from the world
    schemas = build(sit).tool_schemas
    tools = [t for t in schemas if t["name"] in names] if names and isinstance(names[0], str) else names
    sys0 = pay["system"]
    vs = sys0.find("REFERENCE-AGENT SPEAKING STYLE")
    voice = sys0[vs:vs + 2000].split("\n\n")[0] if vs >= 0 else ""
    guidance = sys0[vs + len(voice):].strip() if vs >= 0 else ""
    deployer = sys0[:vs] if vs >= 0 else sys0
    caller_last = next((m.content for m in reversed(msgs) if m.role == "user" and m.content), "")
    res = {}
    t, tc = await call(cl, sys0, msgs, "replay_agent_R0", f"agent-{k}-R0", tools); res["R0"] = {"raw": t, "utterance": t, "tool_calls": tc, "requests": 1}
    sys1 = deployer + "\n\n" + voice + "\n\n" + guidance[:1500]
    t, tc = await call(cl, sys1, msgs, "replay_agent_R1", f"agent-{k}-R1", tools); res["R1"] = {"raw": t, "utterance": t, "tool_calls": tc, "requests": 1}
    t, tc = await call(cl, sys0 + AG_R2, msgs, "replay_agent_R2", f"agent-{k}-R2", tools); d = E._json(t)
    res["R2"] = {"raw": t, "utterance": d.get("utterance", ""), "intention": d.get("intention"), "tool_calls": tc, "requests": 1}
    t, tc = await call(cl, sys0 + AG_R3, msgs, "replay_agent_R3_cog", f"agent-{k}-R3c", tools); cog = E._json(t)
    rs = AG_REAL.format(language=sit.language, voice=voice, guidance=guidance[:1500])
    ru = "Caller's last words:\n" + caller_last[-600:] + "\n\nIntention: " + json.dumps(cog.get("intention") or {}, ensure_ascii=False)
    t2, _ = await call(cl, rs, [Message(role="user", content=ru)], "replay_agent_R3_speech", f"agent-{k}-R3s")
    res["R3"] = {"raw": t2, "cognitive_raw": t, "utterance": E._json(t2).get("utterance", ""), "intention": cog.get("intention"),
                 "tool_calls": tc, "requests": 2}
    return res, caller_last


JUDGE = """You compare candidate next utterances for ONE moment of a Hindi phone call. You do not know how they were made.
Context (what was just said, and who is speaking with what situation) is below. Judge each candidate ONLY against this moment.
Criteria, each 1-5, each with a short quoted fragment from the candidate as evidence:
 relevance (answers/reacts to what was just said), rhythm (sounds like live phone speech, not written text),
 length_fit (length suits the communicative purpose: short when a short reply suffices, longer only when needed),
 disclosure (reveals information at a natural pace, does not dump everything), expression (natural spoken {lang}),
 {role_criterion}
Then rank all candidates best to worst. Do not reward brevity for its own sake.
Output ONLY JSON: {{"scores": {{"<label>": {{"relevance": n, "rhythm": n, "length_fit": n, "disclosure": n, "expression": n,
"{role_key}": n, "evidence": "<quoted fragments>"}}}}, "ranking": ["<label>", ...], "notes": "<one sentence>"}}"""


async def judge(jc, ctx_text, cands, role, lang, ref):
    labels = ["W", "X", "Y", "Z"]; order = list(cands); random.Random(ref).shuffle(order)
    key = {labels[i]: m for i, m in enumerate(order)}
    rc = ("agency (the caller acts from their own situation; consistent with it; does not help the agent's process)", "agency") if role == "customer" else \
         ("business_integrity (every fact and mandatory condition preserved exactly; nothing invented)", "business_integrity")
    body = "CONTEXT:\n" + ctx_text + "\n\nCANDIDATES:\n" + "\n".join(f"[{l}] {cands[m] or '(silent)'}" for l, m in key.items())
    r = await jc.complete(LLMRequest(system=JUDGE.format(lang=lang, role_criterion=rc[0], role_key=rc[1]), messages=[Message(role="user", content=body)],
                                     stage="replay_judge", max_tokens=8000, metadata={"ref": ref}))
    d = E._json(r.text)
    return {"label_key": key, "raw": r.text, "scores": {key.get(l, l): v for l, v in (d.get("scores") or {}).items()},
            "ranking": [key.get(l, l) for l in d.get("ranking") or []], "notes": d.get("notes")}


def metrics_customer(r, heard):
    m = {}
    for v, x in r.items():
        u = (x["parsed"] or {}).get("utterance", "") or ""
        w = len(u.split())
        intention = (x["parsed"] or {}).get("intention") or {}
        share_nums = NUM(json.dumps(intention, ensure_ascii=False))
        heard_nums = NUM("\n".join(heard))
        unums = NUM(u)
        m[v] = {"words": w, "le3": w <= 3 and w > 0, "silent_or_empty": w == 0, "markup": any(k in u for k in E.MARKUP),
                "valid_reply": not E.valid_customer_reply(x["parsed"] or {}), "requests": x["requests"],
                "numbers_said": len(unums),
                "new_numbers_vs_intention_and_heard": sorted(unums - share_nums - heard_nums) if intention else None,
                "intended_numbers_dropped": sorted(share_nums - unums) if intention else None}
    return m


def metrics_agent(r, ctx_nums):
    m = {}
    for v, x in r.items():
        u = x.get("utterance") or ""
        w = len(u.split()); intention = x.get("intention") or {}
        fnums = NUM(json.dumps(intention.get("facts") or [], ensure_ascii=False) + json.dumps(intention.get("conditions") or [], ensure_ascii=False))
        unums = NUM(u)
        m[v] = {"words": w, "spoke": bool(u.strip()), "called_tool_instead": bool(x.get("tool_calls")) and not u.strip(),
                "questions": u.count("?"), "numbers_said": len(unums), "requests": x["requests"],
                "numbers_not_in_context": sorted(unums - ctx_nums),
                "intended_numbers_dropped": sorted(fnums - unums) if intention else None,
                "tool_name_leak": bool(re.search(r"get_[a-z_]+|tool|टूल", u))}
    return m


async def main():
    random.seed(7)
    custs, agents = [], []
    for f in sorted(src.glob("SIT-*__[BC]__a1.json")):
        r = json.loads(f.read_text())
        outs = {(x["turn"]): x for x in r["responses"] if x["role"] == "customer" and "segment" not in x and not x.get("rejected")}
        cps = [p for p in r["payloads"] if p.get("stage") == "customer_turn"]
        for k, p in enumerate(cps):
            heard, _, _ = parse_user(p["messages"][-1]["content"])
            turn = p["ref"].rsplit("-", 1)[-1]
            orig = (E._json(outs.get(turn, outs.get(int(turn), {}) if turn.isdigit() else {}).get("text", "")) or {}).get("utterance", "") if outs else ""
            custs.append({"record": f.stem, "situation": r["situation_id"], "payload": p, "label": label_customer(r["situation_id"], k, heard[-1] if heard else "", orig)})
        ar = {(str(x["turn"]), str(x["step"])): x for x in r["responses"] if x["role"] == "agent"}
        for p in r["payloads"]:
            if p.get("stage") != "agent_turn":
                continue
            _, _, _, turn, step = p["ref"].rsplit("-", 4)
            resp = ar.get((turn, step))
            if resp and resp.get("text") and resp.get("tool_calls") in ([], "[]", None) and step != "0":
                lab = "safety_sensitive" if r["situation_id"] == "SIT-ESTIMATE-01" else "financial_explanation" if "emi" in json.dumps(p["messages"][-3:]).lower() \
                    else "complaint_acknowledgement" if r["situation_id"] == "SIT-COMPLAINT-01" else "tool_result_communication"
                agents.append({"record": f.stem, "situation": r["situation_id"], "payload": p, "label": lab})
    rng = random.Random(11)
    by = {}
    for a in agents:
        by.setdefault(a["label"], []).append(a)
    sel_agents = []
    for lab, xs in sorted(by.items()):
        rng.shuffle(xs); sel_agents += xs[:2]
    sel_agents = sel_agents[:8]
    import os, collections
    print("customer labels", collections.Counter(c["label"] for c in custs), "| agent", collections.Counter(a["label"] for a in sel_agents),
          "of", collections.Counter(a["label"] for a in agents))
    if os.environ.get("DRY"):
        for c in custs[:3]:
            h, n, now = parse_user(c["payload"]["messages"][-1]["content"]); print(len(h), list(n)[:4], now[:60])
        return
    gen = make_client("litellm-sonnet", ledger_path=LED, cache=False)
    jc = make_client("litellm-gemini-3.7-flash", ledger_path=LED, cache=False)
    sem = asyncio.Semaphore(6)
    results = {"customer": [], "agent": []}

    async def do_c(i, c):
        async with sem:
            sit = load(situations_dir() / f"{c['situation']}.yaml")
            res, heard = await customer_variants(gen, sit, c["payload"], None, f"{c['record']}-{i}")
            ctx = "Speaker: the CALLER. Their situation: " + json.dumps({k: customer_view(sit).get(k) for k in ("persona", "reason_for_call", "objectives", "constraints")}, ensure_ascii=False) + \
                  "\nRecent line:\n" + "\n".join(heard[-6:])
            j = await judge(jc, ctx, {v: (x["parsed"] or {}).get("utterance", "") for v, x in res.items()}, "customer", sit.language, f"judge-cust-{i}")
            x = {"i": i, "record": c["record"], "label": c["label"], "outputs": res, "metrics": metrics_customer(res, heard), "judge": j}
            results["customer"].append(x)
            with open(out / "results_incremental.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"role": "customer", **x}, ensure_ascii=False, default=str) + "\n")

    async def do_a(i, a):
        async with sem:
            sit = load(situations_dir() / f"{a['situation']}.yaml")
            res, last = await agent_variants(gen, sit, a["payload"], f"{a['record']}-{i}")
            ctx_nums = NUM(json.dumps(a["payload"]["messages"], ensure_ascii=False) + a["payload"]["system"])
            tail = [m for m in a["payload"]["messages"] if m.get("content")][-4:]
            ctx = "Speaker: the BUSINESS AGENT. Last exchanges and tool results:\n" + "\n".join(f"{m['role']}: {m['content'][:500]}" for m in tail)
            j = await judge(jc, ctx, {v: x.get("utterance", "") for v, x in res.items()}, "agent", sit.language, f"judge-agent-{i}")
            x = {"i": i, "record": a["record"], "label": a["label"], "outputs": res, "metrics": metrics_agent(res, ctx_nums), "judge": j}
            results["agent"].append(x)
            with open(out / "results_incremental.jsonl", "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"role": "agent", **x}, ensure_ascii=False, default=str) + "\n")

    if os.environ.get("SMOKE"):
        custs, sel_agents = custs[:1], sel_agents[:1]
    await asyncio.gather(*(do_c(i, c) for i, c in enumerate(custs)), *(do_a(i, a) for i, a in enumerate(sel_agents)), return_exceptions=False)
    (out / "REPLAY_RESULTS.json").write_text(json.dumps({"customer_contexts": len(custs), "agent_contexts": len(sel_agents),
                                                         "labels_customer": sorted({c["label"] for c in custs}), **results}, ensure_ascii=False, indent=1, default=str))
    print("customer", len(results["customer"]), "agent", len(results["agent"]))

asyncio.run(main())
