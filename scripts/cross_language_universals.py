"""Cross-language conversational properties of GOOD production calls (universals/1, 2026-11-22).

Input: the good-call set (quality gate + blind grade; private). For each language group, language-independent features are
measured agent-balanced (every agent weighted equally). A feature is called UNIVERSAL when its value is stable across the
language groups with enough support (coefficient of variation across languages <= 0.25, all groups within +-35% of the
pooled value); otherwise LANGUAGE-SPECIFIC. Universals become shared realism targets for every language; language-specific
features need a per-language target.
Features use only punctuation, word counts, digits and script (no language lexicons), so they are comparable.
Output: registries/linguistic/cross_language_universals_v1.json (aggregates only).
Usage: python scripts/cross_language_universals.py"""
import collections, json, re, statistics as st
from pathlib import Path

P = Path.home() / "zen_private_prod/good_calls/good_calls.jsonl"
REPO = Path(__file__).resolve().parents[1]
NATIVE = re.compile(r"[ऀ-ൿ]"); LATIN = re.compile(r"[A-Za-z]")


def feats(c):
    t = c["turns"]; u = [x for r, x in t if r == "customer"]; a = [x for r, x in t if r == "agent"]
    f = {}
    w = lambda x: len(x.split())
    f["cust_median_words"] = st.median(map(w, u)); f["agent_median_words"] = st.median(map(w, a))
    f["cust_share_le3"] = sum(w(x) <= 3 for x in u) / len(u)
    f["cust_share_ge15"] = sum(w(x) >= 15 for x in u) / len(u)
    f["agent_share_ge30"] = sum(w(x) >= 30 for x in a) / len(a)
    f["agent_turn_ends_with_question"] = sum(x.rstrip().endswith("?") for x in a) / len(a)
    f["agent_multi_question"] = sum(x.count("?") > 1 for x in a) / len(a)
    f["agent_numbers_per_turn"] = sum(len(re.findall(r"\d+", x)) for x in a) / len(a)
    f["cust_asks_question"] = sum("?" in x for x in u) / len(u)
    f["cust_digit_turns"] = sum(bool(re.search(r"\d", x)) for x in u) / len(u)
    f["customer_turns_per_call"] = len(u)
    f["agent_to_customer_word_ratio"] = st.median(map(w, a)) / max(1, st.median(map(w, u)))
    after_q, after_s = [], []
    for i in range(1, len(t)):
        if t[i][0] == "customer" and t[i - 1][0] == "agent":
            (after_q if "?" in t[i - 1][1] else after_s).append(w(t[i][1]))
    if after_q: f["cust_words_after_agent_question"] = st.median(after_q)
    if after_s: f["cust_words_after_agent_statement"] = st.median(after_s)
    adapt = []
    for i in range(1, len(t)):
        if t[i][0] == "agent" and t[i - 1][0] == "customer":
            adapt.append((w(t[i - 1][1]) <= 3, w(t[i][1])))
    s_ = [y for x, y in adapt if x]; l_ = [y for x, y in adapt if not x]
    if s_ and l_: f["agent_words_after_short_vs_long_customer"] = st.median(s_) / max(1, st.median(l_))
    f["cust_first_turn_words"] = w(u[0])
    f["call_ends_with_customer"] = float(t[-1][0] == "customer")
    nat = [x for x in u if NATIVE.search(x)]
    if nat:
        f["cust_codemix_latin_in_native"] = st.median([len(LATIN.findall(x)) / max(1, len(LATIN.findall(x)) + len(NATIVE.findall(x))) for x in nat])
    f["cust_latin_script_turns"] = sum(len(LATIN.findall(x)) > len(NATIVE.findall(x)) for x in u) / len(u)
    return f


calls = [json.loads(l) for l in P.read_text().splitlines() if l.strip()]
groups = collections.defaultdict(list)
for c in calls:
    if sum(r == "customer" for r, _ in c["turns"]) >= 3 and any(r == "agent" for r, _ in c["turns"]):
        groups[c["language"]].append(c)


def balanced(cs):
    by = collections.defaultdict(list)
    for c in cs:
        by[c["agent_id"]].append(feats(c))
    keys = sorted({k for v in by.values() for f in v for k in f})
    out = {}
    for k in keys:
        per = [st.mean([f[k] for f in v if k in f]) for v in by.values() if any(k in f for f in v)]
        if per:
            out[k] = round(st.median(per), 3)
    return out, len(by)


res = {"version": "cross-language-universals/1", "built": "2026-11-22", "source": "good-call reference (realism-reference/good-calls-1)",
       "groups": {}, "universal": {}, "language_specific": {}}
pooled, _ = balanced([c for v in groups.values() for c in v])
for L, cs in sorted(groups.items()):
    b, n_agents = balanced(cs)
    res["groups"][L] = {"calls": len(cs), "agents": n_agents, "features": b}
ok = [L for L, g in res["groups"].items() if g["calls"] >= 15 and g["agents"] >= 4]
res["groups_used_for_universality"] = ok
for k, pv in pooled.items():
    vals = [res["groups"][L]["features"].get(k) for L in ok if res["groups"][L]["features"].get(k) is not None]
    if len(vals) < 3:
        continue
    m = st.mean(vals); cv = (st.pstdev(vals) / m) if m else 0
    within = all(abs(v - pv) <= 0.35 * abs(pv) + 1e-9 for v in vals) if pv else all(abs(v) < 0.02 for v in vals)
    row = {"pooled": pv, "by_language": {L: res["groups"][L]["features"].get(k) for L in ok}, "cv": round(cv, 3)}
    (res["universal"] if (cv <= 0.25 and within) or (pv == 0 and within) else res["language_specific"])[k] = row
ARTIFACTS = {"cust_asks_question": "customer STT text carries no '?' in any language: customer questions are not measurable by punctuation",
             "cust_first_turn_words": "first 'user' message is often a system/context injection, not the customer's speech",
             "call_ends_with_customer": "chat_history ends with the agent's closing in every logged call (logging convention, not behaviour)"}
for k in ARTIFACTS:
    res["universal"].pop(k, None); res["language_specific"].pop(k, None)
res["measurement_artifacts"] = ARTIFACTS
res["limitations"] = ["good calls selected by deterministic gate + one model's grade", "non-automotive domains", "STT text",
                      "hi_or_mr mixes Hindi and Latin-script calls; ml excluded when support is too small",
                      "features are surface measures; pragmatic acts are measured separately (act annotation)"]
o = REPO / "registries/linguistic/cross_language_universals_v1.json"; o.write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("groups", {L: (g["calls"], g["agents"]) for L, g in res["groups"].items()}, "used", ok)
print("UNIVERSAL"); [print(" ", k, v["pooled"], v["by_language"], "cv", v["cv"]) for k, v in res["universal"].items()]
print("LANGUAGE-SPECIFIC"); [print(" ", k, v["pooled"], v["by_language"], "cv", v["cv"]) for k, v in res["language_specific"].items()]
