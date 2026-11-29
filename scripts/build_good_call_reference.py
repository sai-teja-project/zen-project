"""GOOD-call realism reference across domains and languages (realism-reference/good-calls-1, 2026-11-22).

User direction (2026-11-22): domain-keyword samples (e.g. "automotive" agents) are not representative of GOOD calls; learn
the nature of good calls, across domains, not all calls.
Two gates, both required:
  1. deterministic: >=4 customer turns; 10 s..15 min; no agent error text, no repeated agent turn (loop), no agent turn
     > 60 words; customer never shows breakdown (>=2 repair requests, frustration/abuse, 'hello' x3); customer does not
     end on a repair/frustration turn.
  2. blind quality grade (Gemini, scrubbed text): smooth (no confusion the agent failed to repair), purposeful (the call's
     purpose was advanced or properly closed), natural turn-taking; 'good' only if all three hold.
Sources (private, raw): agent_sample.jsonl + auto_sample.jsonl (chat_history), multilingual/multilingual_calls.jsonl (turns).
Outputs: <private>/good_calls/good_calls.jsonl (mode 600); repo JSON with agent-balanced aggregates only (overall, per
language, per source) and gate statistics.
Usage: python scripts/build_good_call_reference.py <repo_out.json>"""
import asyncio, collections, hashlib, json, os, re, statistics as st, sys
from pathlib import Path

from zen.generation.generator import extract_json
from zen.providers.base import LLMRequest, make_client
from zen.schemas.checkpoint import Message

P = Path.home() / "zen_private_prod"; OUT = P / "good_calls"; OUT.mkdir(exist_ok=True); os.chmod(OUT, 0o700)
REPAIR = re.compile(r"^(hello|हेलो|हैलो|haan\?|हाँ\?|kya\??|क्या\??|ji\?|जी\?)[\s?.!]*$|samajh nahi|समझ नहीं|फिर से|dobara|दोबारा|sunai nahi|सुनाई नहीं|kya bola|क्या बोला", re.I)
FRUST = re.compile(r"robot|रोबोट|बकवास|pagal|पागल|human se|इंसान से|insaan se|bewakoof|faltu|फालतू|chup|शट अप|shut up", re.I)
ERR = re.compile(r"error|exception|traceback|undefined|\{\"|null|technical (issue|problem)", re.I)
_PII = [(re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "<email>"), (re.compile(r"(?:\+?91[\s-]?)?\b\d[\d\s-]{8,}\d\b"), "<number>"),
        (re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"), "<vehicle-no>"), (re.compile(r"\d{6,}"), "<number>")]
SCR = {"ta": "[஀-௿]", "te": "[ఀ-౿]", "kn": "[ಀ-೿]", "ml": "[ഀ-ൿ]"}
GRADE = """Below is a transcript of a real phone call between a business's AI voice agent and a customer (customer text is
speech recognition output; masked values like <number> are normal). Judge the CALL QUALITY only:
 smooth: no confusion or misunderstanding that the agent failed to repair; no talking past each other
 purposeful: the call's purpose was advanced, resolved, or properly closed (a polite 'not interested' handled well counts)
 natural: turn-taking reads like a normal phone conversation (agent not robotic or repetitive; customer engaged)
TRANSCRIPT:
{t}
Output ONLY JSON: {{"smooth": true|false, "purposeful": true|false, "natural": true|false, "domain": "<one or two words>",
"why": "<one sentence>"}}"""


def scrub(t):
    for rx, rep in _PII:
        t = rx.sub(rep, t or "")
    return t


def lang_of(text):
    s = {k: len(re.findall(v, text)) for k, v in SCR.items()}
    b = max(s, key=s.get)
    return b if s[b] >= 30 else "hi_or_mr"


def load():
    calls = []
    for f in ("agent_sample.jsonl", "auto_sample.jsonl"):
        for l in (P / f).read_text().splitlines():
            c = json.loads(l)
            t = [("agent" if m["role"] == "assistant" else "customer", m["content"].strip()) for m in c.get("chat_history") or []
                 if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"].strip()]
            calls.append({"call_id": c.get("call_id"), "agent_id": c["agent_id"], "duration": c.get("duration"), "source": f.split("_")[0], "turns": t})
    mf = P / "multilingual/multilingual_calls.jsonl"
    if mf.exists():
        for l in mf.read_text().splitlines():
            c = json.loads(l)
            calls.append({"call_id": c["call_id"], "agent_id": c["agent_id"], "duration": c.get("duration"), "source": "multilingual",
                          "language": c["language"], "turns": [("agent" if r == "assistant" else "customer", x) for r, x in c["turns"]]})
    seen, out = set(), []
    for c in calls:
        if not c.get("call_id"):          # auto_sample rows carry no call_id: key by content hash (was collapsing them all)
            c["call_id"] = "h" + hashlib.sha256(json.dumps(c["turns"], ensure_ascii=False).encode()).hexdigest()[:16]
        if c["call_id"] in seen:
            continue
        seen.add(c["call_id"]); c.setdefault("language", lang_of(" ".join(x for _, x in c["turns"]))); out.append(c)
    return out


def gate(c):
    u = [x for r, x in c["turns"] if r == "customer"]; a = [x for r, x in c["turns"] if r == "agent"]
    why = []
    if len(u) < 4: why.append("too_short")
    if not (10 <= (c.get("duration") or 0) <= 900): why.append("duration")   # seconds; turn count is the main length gate
    if any(ERR.search(x) for x in a): why.append("agent_error_text")
    if len(set(a)) < len(a): why.append("agent_loop")
    if any(len(x.split()) > 60 for x in a): why.append("agent_monologue")
    if sum(bool(REPAIR.search(x)) for x in u) >= 2 or any(FRUST.search(x) for x in u) or \
            sum(bool(re.fullmatch(r"(hello|हेलो|हैलो)[\s?.!]*", x, re.I)) for x in u) >= 3: why.append("customer_breakdown")
    if u and (REPAIR.search(u[-1]) or FRUST.search(u[-1])): why.append("ends_in_trouble")
    return why


async def grade_all(cands):
    cl = make_client("litellm-gemini-3.7-flash", ledger_path=OUT / "api_ledger.jsonl", cache=False)
    gf = OUT / "grades.jsonl"
    done = {json.loads(l)["call_id"]: json.loads(l) for l in gf.read_text().splitlines()} if gf.exists() else {}
    sem = asyncio.Semaphore(8)

    async def one(c):
        if c["call_id"] in done:
            return
        t = "\n".join(f"{r}: {scrub(x)[:400]}" for r, x in c["turns"][:40])
        async with sem:
            r = await cl.complete(LLMRequest(system="Output only JSON.", stage="good_call_grade", max_tokens=2000,
                                             messages=[Message(role="user", content=GRADE.format(t=t))], metadata={"ref": str(c["call_id"])[:40]}))
        try:
            d = extract_json(r.text)
        except ValueError:
            d = {"unparseable": True}
        row = {"call_id": c["call_id"], **{k: d.get(k) for k in ("smooth", "purposeful", "natural", "domain")}}
        done[c["call_id"]] = row
        with open(gf, "a") as fh:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    await asyncio.gather(*(one(c) for c in cands))
    os.chmod(gf, 0o600)
    return done


def agg(cs):
    by = collections.defaultdict(lambda: {"u": [], "a": [], "q": [], "ut": []})
    for c in cs:
        b = by[c["agent_id"]]; b["ut"].append(sum(r == "customer" for r, _ in c["turns"]))
        for r, x in c["turns"]:
            (b["u"] if r == "customer" else b["a"]).append(len(x.split()))
            if r == "agent": b["q"].append(x.count("?") > 1)
    ag = [b for b in by.values() if b["u"] and b["a"]]
    if not ag:
        return {"calls": len(cs), "agents": 0}
    m = lambda f: round(st.median([f(b) for b in ag]), 3)
    return {"calls": len(cs), "agents": len(ag), "cust_median_words": m(lambda b: st.median(b["u"])),
            "cust_share_le3": m(lambda b: sum(w <= 3 for w in b["u"]) / len(b["u"])),
            "agent_median_words": m(lambda b: st.median(b["a"])), "agent_p90_words": m(lambda b: sorted(b["a"])[int(.9 * (len(b["a"]) - 1))]),
            "agent_multi_question_rate": m(lambda b: sum(b["q"]) / len(b["q"])), "customer_turns_per_call": m(lambda b: st.median(b["ut"]))}


def main():
    calls = load()
    gates = collections.Counter(); passed = []
    for c in calls:
        w = gate(c); gates.update(w or ["pass"])
        if not w:
            passed.append(c)
    grades = asyncio.run(grade_all(passed))
    good = [c for c in passed if all((grades.get(c["call_id"]) or {}).get(k) is True for k in ("smooth", "purposeful", "natural"))]
    with open(OUT / "good_calls.jsonl", "w", encoding="utf-8") as fh:
        for c in good:
            fh.write(json.dumps({**c, "domain": grades[c["call_id"]].get("domain")}, ensure_ascii=False) + "\n")
    os.chmod(OUT / "good_calls.jsonl", 0o600)
    doms = collections.Counter((grades[c["call_id"]].get("domain") or "?").lower() for c in good)
    ref = {"version": "realism-reference/good-calls-1", "built": "2026-11-22",
           "selection": "deterministic quality gate + blind Gemini grade (smooth AND purposeful AND natural); across domains and languages",
           "population": {"calls_considered": len(calls), "gate": dict(gates), "graded": len(passed), "good": len(good),
                          "grade_pass_rate": round(len(good) / len(passed), 3) if passed else None},
           "overall": agg(good), "all_calls_for_contrast": agg(calls),
           "by_language": {L: agg([c for c in good if c["language"] == L]) for L in sorted({c["language"] for c in good})},
           "automotive_matched": agg([c for c in good if c["source"] == "auto"]),
           "domains_top": doms.most_common(12),
           "use": "realism TARGET for evaluation and comparison (validation); not used as generation exemplars in this version",
           "limitations": ["quality grade by one model (Gemini), not human", "STT text, AI agents (not human agents)",
                           "hi_or_mr groups Hindi and Marathi Devanagari calls with Latin-script calls",
                           "good-call selection may favour shorter, simpler calls"]}
    Path(sys.argv[1]).write_text(json.dumps(ref, indent=1, ensure_ascii=False))
    print(json.dumps({k: ref[k] for k in ("population", "overall", "all_calls_for_contrast", "by_language", "domains_top")}, indent=1))


main()
