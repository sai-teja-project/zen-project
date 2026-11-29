"""Production-derived conversational skill library (skill-library/1, 2026-11-22).

A SKILL is a recurring conversational move observed in real calls, keyed by the situation that triggers it:
  customer skills: (agent_act -> customer_act), e.g. "affirm after a yes/no question", "defer after an offer";
  agent skills:    agent_act moves from locally-good production windows (no repair/frustration next, <=35 words, <=1 question).
Each skill records: definition, trigger, conditional probability P(customer_act | agent_act) (agent-balanced: each agent
weighted equally), turn-length distribution, information units, unsolicited share, support (pairs, agents), limitations.
Provenance: Gemini-annotated production pairs (act_annotation + act_annotation_auto), CONDITIONING agents only; validation
agents are held out and reported separately as the reference. Production-agent mistakes are not imitated: agent skills come
only from locally successful windows, and customer skills describe how CUSTOMERS behave (not what agents should do).
Outputs:
  registries/behaviour/skill_library_v1.json          aggregates only (no conversation text)  -> repo
  ~/zen_private_prod/skill_examples_v1.json           scrubbed example lines per skill (mode 600) -> private
Usage: python scripts/build_skill_library.py"""
import collections, json, os, re, statistics as st
from pathlib import Path

P = Path.home() / "zen_private_prod"
REPO = Path(__file__).resolve().parents[1]
DEF = {"answer_slot": "give exactly the value that was asked", "affirm": "say yes / agree", "deny": "say no",
       "acknowledge": "just acknowledge what was heard", "ask_question": "ask one question back",
       "give_unsolicited_info": "volunteer something not asked", "object_or_negotiate": "object or bargain",
       "conditional_accept": "agree with a condition", "defer_or_hesitate": "hesitate, put it off, or say they must check",
       "request_repeat": "ask the agent to repeat", "complain_or_narrate": "describe one's problem or grievance",
       "close": "close the call"}
_PII = [(re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "<email>"), (re.compile(r"(?:\+?91[\s-]?)?\b\d[\d\s-]{8,}\d\b"), "<number>"),
        (re.compile(r"\b[A-Z]{2}\s?\d{1,2}\s?[A-Z]{1,3}\s?\d{3,4}\b"), "<vehicle-no>"), (re.compile(r"\d{6,}"), "<number>")]


def scrub(t):
    for rx, rep in _PII:
        t = rx.sub(rep, t or "")
    return t


import hashlib
TEXT = {}
for samp in ("agent_sample.jsonl", "auto_sample.jsonl"):
    f = P / samp
    if not f.exists():
        continue
    for l in f.read_text().splitlines():
        c = json.loads(l)
        sp = [(m["role"], m["content"].strip()) for m in c.get("chat_history") or [] if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) and m["content"].strip()]
        for i in range(1, len(sp)):
            if sp[i][0] == "user" and sp[i - 1][0] == "assistant":
                TEXT[hashlib.sha256(f"{c.get('call_id')}|{i}".encode()).hexdigest()[:12]] = (scrub(sp[i - 1][1])[:300], scrub(sp[i][1])[:300])
rows = []
for d in ("act_annotation", "act_annotation_auto"):
    f = P / d / "act_labels.jsonl"
    if f.exists():
        for l in f.read_text().splitlines():
            x = json.loads(l)
            if x.get("customer_act") and x["customer_act"] != "off_topic" and x.get("agent_act"):
                x["source_set"] = "automotive" if d.endswith("auto") else "mixed"
                rows.append(x)


def balanced(rs, key):
    """agent-balanced distribution of key."""
    by = collections.defaultdict(list)
    for r in rs:
        by[r["agent_id"]].append(r[key])
    dist = collections.Counter()
    for a, v in by.items():
        c = collections.Counter(v)
        for k, n in c.items():
            dist[k] += n / len(v) / len(by)
    return {k: round(v, 3) for k, v in dist.most_common()}


def stats(rs):
    w = [r["cust_words"] for r in rs if isinstance(r.get("cust_words"), int)]
    return {"pairs": len(rs), "agents": len({r["agent_id"] for r in rs}),
            "median_words": st.median(w) if w else None, "p75_words": sorted(w)[3 * len(w) // 4] if w else None,
            "share_le3_words": round(sum(x <= 3 for x in w) / len(w), 3) if w else None,
            "mean_info_units": round(sum(r.get("info_units") or 0 for r in rs) / len(rs), 2),
            "unsolicited_share": round(sum(bool(r.get("unsolicited")) for r in rs) / len(rs), 3),
            "mean_extra_acts": round(sum(len(r.get("extra_acts") or []) for r in rs) / len(rs), 2)}


lib = {"version": "skill-library/1", "built": "2026-11-22",
       "provenance": "Gemini-annotated production call pairs (STT text), agent-balanced; conditioning agents only",
       "customer_skills": [], "agent_moves": {}, "validation_reference": {}, "limitations": [
           "labels from one annotator model (not human); deterministic classifier agrees with it on 46% of agent turns",
           "customer text is STT output; production sample mostly real estate + an automotive subset",
           "skills describe frequency in production, not correctness; they bound realism, never benchmark scoring"]}
examples = {}
cond = [r for r in rows if r["split"] == "conditioning"]
val = [r for r in rows if r["split"] == "validation"]
for aa in sorted({r["agent_act"] for r in cond}):
    sub = [r for r in cond if r["agent_act"] == aa]
    p = balanced(sub, "customer_act")
    lib["agent_moves"][aa] = {"support": stats(sub)["pairs"], "agents": stats(sub)["agents"], "p_customer_act": p}
    for ca, pr in p.items():
        rs = [r for r in sub if r["customer_act"] == ca]
        if len(rs) < 3 or len({r["agent_id"] for r in rs}) < 2:
            continue
        sid = f"C.{aa}.{ca}"
        lib["customer_skills"].append({"id": sid, "trigger": {"agent_act": aa}, "customer_act": ca,
                                       "definition": DEF.get(ca, ca), "p_given_trigger": pr, **stats(rs),
                                       "by_source": {s: len([r for r in rs if r["source_set"] == s]) for s in ("mixed", "automotive")}})
        ex = sorted(rs, key=lambda r: (r["source_set"] != "automotive", abs((r.get("cust_words") or 0) - (stats(rs)["median_words"] or 0))))
        seen, keep = collections.Counter(), []
        for r in ex:
            if seen[r["agent_id"]] < 2 and r["id"] in TEXT:
                keep.append({"agent": TEXT[r["id"]][0], "customer": TEXT[r["id"]][1]}); seen[r["agent_id"]] += 1
            if len(keep) >= 6:
                break
        examples[sid] = keep
for aa in sorted({r["agent_act"] for r in val}):
    sub = [r for r in val if r["agent_act"] == aa]
    lib["validation_reference"][aa] = {**stats(sub), "p_customer_act": balanced(sub, "customer_act")}
lib["overall"] = {"conditioning": stats(cond), "validation": stats(val)}
(REPO / "registries/behaviour/skill_library_v1.json").write_text(json.dumps(lib, indent=1, ensure_ascii=False))
o = P / "skill_examples_v1.json"; o.write_text(json.dumps({"provenance_label": "real production customer lines (scrubbed)", "examples": examples}, ensure_ascii=False)); os.chmod(o, 0o600)
print(len(lib["customer_skills"]), "skills;", json.dumps(lib["overall"]))
