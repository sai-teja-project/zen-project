"""Regenerate docs/linguistic/SKILLS_REPORT.md from registries/linguistic/skills/*.yaml."""
import yaml, collections, re, json
from zen.linguistics.colloquial import load
from zen.linguistics.skills import render, _norm, CORPUS
E={e.entry_id:e for e in load(CORPUS)}
CAT={"function":"Confirmations/clarifications/acknowledgements","terminology":"Domain & everyday vocabulary","domain_variation":"Context-dependent usage","transition":"Pragmatics","morphology":"Colloquial grammar & morphology","grammar":"Colloquial grammar & morphology","syntax":"Spoken sentence construction",
     "sentence":"Spoken sentence construction","code":"Natural code-mixing","register":"Register & politeness","polite":"Register & politeness",
     "pragmatic":"Pragmatics","discourse":"Pragmatics","confirm":"Confirmations/clarifications/acknowledgements","ack":"Confirmations/clarifications/acknowledgements",
     "lexic":"Domain & everyday vocabulary","vocab":"Domain & everyday vocabulary","number":"Numbers, dates, amounts","written":"Written vs spoken","drop":"Written vs spoken","script":"Written vs spoken"}
ALL=["Colloquial grammar & morphology","Spoken sentence construction","Natural code-mixing","Register & politeness","Pragmatics",
     "Confirmations/clarifications/acknowledgements","Domain & everyday vocabulary","Numbers, dates, amounts","Written vs spoken","Context-dependent usage"]
def cat(a): a=(a or "").lower(); return next((v for k,v in CAT.items() if k in a), "Other: "+a)
out=["# Extracted spoken-language skills — full contents and evidence (agent side only)\n",
"Source: `registries/linguistic/colloquial_register.jsonl` — 15,326 native-annotator corrections of LLM **agent** turns,",
"9 service domains, **no automotive, no customer speech**. Pipeline: deterministic mining (`linguistics/analysis.py`,",
"`mined_patterns.json`) → an analysis model drafted generalisations citing row ids → `skills.verify` kept a skill only",
"if ≥2 cited rows exist in that language and its example occurs in them. None of this is native-reviewed.\n",
"**Evidence grades used below.** *Empirical*: ≥5 supporting rows and the spoken example occurs verbatim in a cited row",
"(strict re-check done for this report). *Weakly empirical*: cited rows exist but support <5 or only partial token match",
"(the original verifier accepted partial token overlap, which is lenient). The **wording of every principle is a model",
"generalisation**; the counts and examples are the empirical part. Nothing here is general linguistic knowledge asserted",
"without data, except where a limitation says so.\n",
"**How skills reach the author:** prompt v5 `contract.md` section `{{spoken_skills}}` ← `skills.render(lang, max_skills=10)`",
"(principle's first sentence + one real formal→spoken pair, high confidence first). Independent switches:",
"`ZEN_SPOKEN_SKILLS=0` removes skills; `ZEN_REGISTER_EXAMPLES=0` removes retrieved examples. Retrieval CLI kept:",
"`zen colloquial --language ..`; skill CLI: `zen colloquial-skills`.\n"]
summary=[]
for l in ("hi-IN","ta-IN","te-IN","kn-IN","ml-IN","mr-IN"):
    d=yaml.safe_load(open(f"registries/linguistic/skills/{l}.yaml")); sk=d["skills"]
    cats=collections.Counter(cat(s.get("area")) for s in sk); grades=collections.Counter()
    out.append(f"\n## {l} — {len(sk)} skills\n\nCategory coverage: "+", ".join(f"{c} {cats.get(c,0)}" for c in ALL)+
               (f"; other {sum(v for k,v in cats.items() if k.startswith('Other'))}" if any(k.startswith('Other') for k in cats) else ""))
    missing=[c for c in ALL if not cats.get(c)]
    if missing: out.append(f"\n**Not extracted for this language:** {', '.join(missing)}.")
    for s in sk:
        ex=_norm(s.get("example_spoken","")); verb=any(ex and ex in _norm(E[i].colloquial+E[i].code_mixed) for i in s["evidence"] if i in E)
        g="Empirical" if (s.get("support_count") or 0)>=5 and verb else "Weakly empirical"; grades[g]+=1
        out.append(f"\n### {s['id']} · {cat(s.get('area'))} · {g} (support {s.get('support_count')}, model confidence {s.get('confidence')})")
        out.append(f"- **Principle:** {s['principle']}\n- **Use when:** {s.get('how_to_apply','')}")
        out.append(f"- **Example:** «{s.get('example_formal','')}» → «{s.get('example_spoken','')}»")
        for v in s.get("verified_evidence",[])[:3]: out.append(f"  - evidence {v['id']} ({v['domain']}): «{v['formal'][:90]}» → «{v['said'][:90]}»")
        out.append(f"- **Counterexample / limit:** {s.get('counterexample_or_limit') or 'none recorded'}")
    out.append("\n**This corpus cannot teach (" + l + "):** " + " · ".join(d.get("cannot_learn_from_this_corpus",[])))
    out.append(f"\n**Exactly what the author receives (rendered block):**\n```\n{render(l)}\n```")
    summary.append((l,len(sk),dict(grades),missing))
out.insert(14,"\n| language | skills | empirical | weakly empirical | categories with nothing extracted |\n|---|---|---|---|---|\n"+
           "\n".join(f"| {l} | {n} | {g.get('Empirical',0)} | {g.get('Weakly empirical',0)} | {', '.join(m) or '—'} |" for l,n,g,m in summary)+"\n")
open("docs/linguistic/SKILLS_REPORT.md","w").write("\n".join(out))
for x in summary: print(x)
