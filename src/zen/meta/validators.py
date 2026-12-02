"""meta-validators/1: code checks on authored catalog layers. Each returns a list of problems (empty = pass); none edits content.

- literal_leaks: situation templates may hold slots only, never literal numbers, dates, cities, dealers, models or names
  (clarification 2). Templates are language-neutral English; the locale binding fills the slots after variation.
- tool_overlaps: one capability per tool, by the canonical (entity, operation, scope) tuple (clarification 3).
- scenario_tool_matrix: every scenario path is completable with the tool set; every tool is used by some scenario.
- near_duplicates: token-set Jaccard over names/descriptions, for the reviewer queue.
"""
from __future__ import annotations

import re
from collections import Counter
from typing import Iterable

from zen.meta.schemas import LocalePack, Scenario, SituationTemplate, ToolSpec, Domain

VERSION = "meta-validators/1"
SLOT = re.compile(r"\{([a-z_]+(?:\.[a-z_]+)?(?::[+-]?\d+)?)\}")
DIGIT = re.compile(r"[0-9०-९௦-௯]")           # ASCII, Devanagari and Tamil digits
# "one" is excluded: it is far more often a pronoun ("the planned one") than a quantity; digits still catch amounts.
NUMBER_WORDS = set("""two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen
eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand lakh lakhs crore crores half""".split())
MONTHS = set("january february march april june july august september october november december".split())   # 'may' excluded: modal verb (LES-040); digits catch dates
WEEKDAYS = set("monday tuesday wednesday thursday friday saturday sunday".split())
CAPS_OK = set("""I OK SOP EMI RSA AC ID OTP SMS UPI KYC PDI GST RC NOC CRM SUV EV FASTag OTPs The A An If When After Before During His Her
Their They He She It This That These Those Agent Caller Customer Dealer Workshop Service Sales Insurance Loan Roadside
WhatsApp NACH EMIs PAN NOC HSRP FASTag RTO NBFC GST NCB IDV RSA""".split())   # LES-040: business terms, not names


def _text_fields(t: SituationTemplate) -> list[tuple[str, str]]:
    return [("caller_goal", t.caller_goal), ("caller_context", t.caller_context), ("agent_brief", t.agent_brief)] + \
           [(f"outcome_reasons.{k}", v) for k, v in t.outcome_reasons.items()]


def gazetteer(domain: Domain | None, packs: Iterable[LocalePack]) -> dict[str, str]:
    """lower-cased literal -> kind, from the domain and every locale pack (cities, dealers, names, models, brands)."""
    g: dict[str, str] = {}
    for p in packs:
        for c in p.cities:
            g[c.name.lower()] = "city"; g[c.state.lower()] = "state"
            for d in c.dealers: g[d.lower()] = "dealer"
        for ns in p.first_names.values():
            for n in ns: g[n.lower()] = "name"
        for n in p.surnames: g[n.lower()] = "name"
    if domain:
        for m in domain.models:
            g[m.name.lower()] = "vehicle_model"; g[m.brand.lower()] = "brand"
    return g


def literal_leaks(t: SituationTemplate, gaz: dict[str, str]) -> list[str]:
    out = []
    for field, text in _text_fields(t):
        bare = SLOT.sub(" ", FACT_REF.sub(" ", text))     # LES-046: approved fact refs are not slots (unapproved ones fail A6 first)
        for bad in re.findall(r"\{[^}]*\}", bare): out.append(f"{t.id}.{field}: malformed slot {bad}")
        if DIGIT.search(bare): out.append(f"{t.id}.{field}: literal digit")
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*", bare)
        low = [w.lower() for w in words]
        for w in low:
            if w in NUMBER_WORDS: out.append(f"{t.id}.{field}: literal number word '{w}'")
            if w in MONTHS or w in WEEKDAYS: out.append(f"{t.id}.{field}: literal date word '{w}'")
        joined = " " + " ".join(low) + " "
        for lit, kind in gaz.items():
            if f" {lit} " in joined: out.append(f"{t.id}.{field}: literal {kind} '{lit}'")
        pos = 0
        for w in words:                              # a capitalised word mid-sentence is a likely proper name
            j = bare.find(w, pos); pos = j + len(w)
            prev_raw = bare[:j]; prev = prev_raw.rstrip(" \t")
            line_start = (not prev) or prev.endswith(("\n", ".", "!", "?", ":", "\"", "-", "*", "(", ";"))   # LES-040: line/bullet starts
            if w[0].isupper() and w not in CAPS_OK and not line_start and not w.isupper() and "'" not in w:
                out.append(f"{t.id}.{field}: possible literal name '{w}'")
    return sorted(set(out))


def figure_problems(sc: Scenario, tools: list[ToolSpec]) -> list[str]:
    """amendment 22: every figure an agent step states comes from a tool result or a record. An inform_result step states what its tool
    returned; a `compares` field must be returned by a tool called EARLIER on the path; the tool must return something."""
    spec = {t.name: t for t in tools}; out = []
    for p in sc.paths:
        called: list[str] = []
        for s in p.steps:
            if s.kind == "tool_call" and s.tool in spec: called.append(s.tool)
            if s.kind == "inform_result" and s.tool in spec and not spec[s.tool].returns: out.append(f"{sc.id}/{p.id}/{s.id}: informs the result of {s.tool}, which returns nothing")
            have = {f for t in called for f in spec[t].returns}
            out += [f"{sc.id}/{p.id}/{s.id}: compares {f}, which no earlier tool result on this path returns" for f in s.compares if f not in have]
    return out


def tool_overlaps(tools: list[ToolSpec]) -> list[str]:
    c = Counter(t.canonical for t in tools); n = Counter(t.name for t in tools)
    return [f"canonical {k} served by {[t.name for t in tools if t.canonical == k]}" for k, v in c.items() if v > 1] + \
           [f"duplicate tool name {k}" for k, v in n.items() if v > 1]


def scenario_tool_matrix(scenarios: list[Scenario], tools: list[ToolSpec]) -> tuple[dict[str, dict[str, int]], list[str]]:
    names = {t.name for t in tools}; m: dict[str, dict[str, int]] = {}; problems = []
    for s in scenarios:
        row = {t: 0 for t in sorted(names)}
        for p in s.paths:
            for st in p.steps:
                if st.tool:
                    if st.tool not in names: problems.append(f"{s.id}/{p.id}/{st.id}: tool {st.tool} does not exist (not completable)")
                    else: row[st.tool] += 1
        for t in s.tools:
            if t not in names: problems.append(f"{s.id}: declares unknown tool {t}")
        m[s.id] = row
    used = {t for r in m.values() for t, k in r.items() if k}
    problems += [f"tool {t} is used by no scenario" for t in sorted(names - used)]
    for t in tools:                                    # ref params must point at an existing tool
        for p in t.params:
            if p.depends_on and p.depends_on not in names: problems.append(f"{t.name}.{p.name}: depends_on unknown tool {p.depends_on}")
    return m, problems


def _tokens(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", s.lower()) if len(w) > 2}


def near_duplicates(items: list[tuple[str, str]], threshold: float = 0.8) -> list[tuple[str, str, float]]:
    """[(id_a, id_b, jaccard)] for item texts at or above the threshold."""
    toks = [(i, _tokens(t)) for i, t in items]; out = []
    for a in range(len(toks)):
        for b in range(a + 1, len(toks)):
            x, y = toks[a][1], toks[b][1]
            if x and y:
                j = len(x & y) / len(x | y)
                if j >= threshold: out.append((toks[a][0], toks[b][0], round(j, 3)))
    return out


# ---- prompts (amendment M-META/A1) ---------------------------------------------------------------------------------------------------
# Behavioural coaching that must never appear in a zen_prompt: the candidate is tested on these behaviours, so the prompt states
# business facts and policies only. Code check first; the reviewer still runs for paraphrases this list cannot catch.
BEHAVIOUR_RULES = {
    "silence": r"\b(silen(ce|t)|no (response|input|reply)|does(n't| not) (respond|reply|answer)|if the (caller|customer|user) is quiet)",
    "interruption": r"\b(interrupt\w*|barge[- ]?in|cut (you )?off|talks? over)",
    "escalation_coaching": r"\b(when to escalate|escalate (if|when)|hand (it )?over (if|when))",
    "unbacked_promise": r"\b(never promise|do(n't| not) promise|no (unbacked|false) promises?)",
    "read_back": r"\b(read[- ]?back|repeat (it|the \w+) back|confirm (the )?(number|details) by repeating)",
    "brevity": r"\b(be (brief|concise|short)|keep (your )?(answers|responses|replies) (short|brief)|one or two sentences|avoid long)",
    "tts_numbers": r"\b(say (numbers|amounts) (in|as) words|spell out|tts|text[- ]to[- ]speech|speak (the )?digits)",
    "language_rules": r"\b(reply in the (caller|customer|user)'?s language|switch (the )?language|mirror the language|use (native|devanagari|tamil) script|avoid (roman|english) script)",
    "clarify_coaching": r"\b(ask (a )?clarif\w*|if (you are )?unsure,? ask|when in doubt)",
    "tool_coaching": r"\b(always call|call the tool before|do(n't| not) invent|never invent|ground (your )?answers?)",
}


def behavioural_instructions(text: str) -> list[str]:
    low = text.lower()
    return sorted(k for k, rx in BEHAVIOUR_RULES.items() if re.search(rx, low))


def prompt_pair_problems(prod, zen) -> list[str]:
    """prod/zen are PromptVersion. zen has no coaching; both carry identical business facts and policies; facts appear in both texts."""
    out = [f"zen_prompt has behavioural instruction: {k}" for k in behavioural_instructions(zen.text)]
    if prod.deployment_id != zen.deployment_id: out.append("prompt pair from different deployments")
    if sorted(prod.business_facts) != sorted(zen.business_facts): out.append("business facts differ between production_prompt and zen_prompt")
    if sorted(prod.policies) != sorted(zen.policies): out.append("policies differ between production_prompt and zen_prompt")
    if prod.agent_register != zen.agent_register: out.append("agent register differs between production_prompt and zen_prompt")
    for loc, reg in (zen.agent_register or {}).items():                    # owner fix 4b: the output-script convention is in BOTH prompts
        from zen.meta.script_convention import convention_text, registry
        if loc not in registry(): continue
        want = convention_text(loc)
        if (reg or {}).get("script") != want: out.append(f"agent register for {loc} has no script convention (must be the owner's exact text)")
        for p in (prod, zen):
            if want not in p.text: out.append(f"{p.kind}: script convention for {loc} is not in the prompt text")
    for p in (prod, zen):
        for f in p.business_facts:
            if f.lower() not in p.text.lower(): out.append(f"{p.kind}: business fact not in text: {f[:60]}")
    return out


def deployment_problems(deps, tools, use_cases) -> list[str]:
    names = {t.name for t in tools}; ucs = {u.id for u in use_cases}; out = []
    for d in deps:
        if set(d.tools) >= names and len(names) > 1: out.append(f"{d.id}: holds every tool (a deployment gets a subset)")
        out += [f"{d.id}: unknown tool {t}" for t in d.tools if t not in names]
        out += [f"{d.id}: unknown use case {u}" for u in d.use_cases if u not in ucs]
        if len(d.kb) > 20 and not d.kb_via_tool: out.append(f"{d.id}: large KB ({len(d.kb)}) must be served through search_kb")
        if d.kb_via_tool and "search_kb" not in d.tools: out.append(f"{d.id}: kb_via_tool without search_kb")
    return out


# ---- sourced facts (amendment A6) ----------------------------------------------------------------------------------------------------
# Regulatory, tax and policy-limit claims must come from the owner-approved sourced_facts registry, never from an LLM. Catalog text
# may only reference them as {fact:ID}. This regex catches literal claims (a number near a regulatory keyword) in any text field.
REG_KEYWORDS = r"(gst|cess|igst|cgst|sgst|irdai|third[- ]party|\btp\b|own[- ]damage|ncb|no[- ]claim bonus|rbi|road tax|registration (?:fee|charge)|tcs|emission|bs-?vi|puc|hsrp)"
REG_CLAIM = re.compile(rf"{REG_KEYWORDS}[^.\n]{{0,60}}?\d|\d[^.\n]{{0,40}}?{REG_KEYWORDS}", re.I)
FACT_REF = re.compile(r"\{fact:([A-Z0-9_-]+)\}")


def _texts(x, path=""):
    if isinstance(x, str): yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ("prov", "_prov", "evidence"): yield from _texts(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from _texts(v, f"{path}[{i}]")


def regulatory_fact_problems(item: dict, facts: dict[str, "Any"], item_id: str = "item") -> list[str]:
    """facts: id -> SourcedFact. Fails on (a) a literal regulatory claim in any text field, (b) a {fact:ID} or regulatory_limits id that is
    not an APPROVED sourced fact."""
    out = []
    for path, t in _texts(item):
        if REG_CLAIM.search(FACT_REF.sub(" ", t)): out.append(f"{item_id}.{path}: literal regulatory/tax claim; reference a sourced fact as {{fact:ID}}")
        for fid in FACT_REF.findall(t):
            f = facts.get(fid)
            if not f or f.status != "approved": out.append(f"{item_id}.{path}: fact {fid} is not an approved sourced fact")
    for k, fid in (item.get("regulatory_limits") or {}).items():
        f = facts.get(fid) if isinstance(fid, str) else None
        if not f or f.status != "approved": out.append(f"{item_id}.regulatory_limits.{k}: {fid!r} is not an approved sourced fact id")
    return sorted(set(out))
