---
name: zen-colloquial
description: Look up how native speakers actually phrase things in Hindi, Tamil, Telugu, Kannada, Malayalam, Marathi (plus Gujarati, Bengali) when writing or reviewing agent speech for ZenVoice-Bench calls. Use when authoring or repairing a call, judging whether an agent line sounds bookish or translated, or reviewing code-mixing. Backed by 15,326 native-annotator corrections across 9 service domains.
---
# zen-colloquial

The resource: `registries/linguistic/colloquial_register.jsonl`. Native annotators ran role-play calls with an LLM
agent in 9 domains (banking, loans, insurance, telecom, travel, real estate, healthcare, home services, e-commerce)
and recorded, for agent sentences that sounded formal, bookish or odd: the phrase, its meaning, what people actually
say, an optional code-mixed form, the reason and a confidence. Annotator names were removed at ingest. Ingest report:
`registries/linguistic/colloquial_register_ingest_report.json`.

## Two layers (they complement each other)
1. **Extracted skills** — evidence-verified principles of spoken agent register per language
   (`registries/linguistic/skills/<lang>.yaml`): morphology/contractions, sentence construction, code-mixing and
   light verbs, register and honorifics, domain terms, communicative functions (holding, confirming, asking,
   closing), written-vs-spoken differences. Each skill cites >= 2 corpus entries, counts, a real formal→spoken pair,
   and a counterexample or limit. Mined counts: `registries/linguistic/mined_patterns.json`.
2. **Example retrieval** — individual corrections relevant to the current call (below).

| language | skills | areas |
|---|---|---|
| hi-IN | 12 | code_mixing, domain_variation, function, morphology, register, sentence, terminology, transition, written_vs_spoken |
| ta-IN | 16 | code_mixing, domain_variation, function, morphology, pragmatics, register, sentence, terminology, written_vs_spoken |
| te-IN | 14 | code_mixing, domain_variation, function, morphology, pragmatics, register, sentence, terminology, transition, written_vs_spoken |
| kn-IN | 12 | code_mixing, domain_variation, function, morphology, pragmatics, register, sentence, terminology |
| ml-IN | 18 | code_mixing, domain_variation, function, morphology, pragmatics, register, terminology, transition, written_vs_spoken |
| mr-IN | 14 | code_mixing, domain_variation, function, morphology, register, sentence, terminology, transition, written_vs_spoken |

```bash
.venv/bin/zen colloquial-skills --language kn-IN          # compact principles + one real example each
.venv/bin/zen colloquial-skills --language kn-IN --full   # with evidence rows, limits, what the data cannot teach
```

## Use it
```bash
.venv/bin/zen colloquial --language ta-IN --scenario AUT-ARCH-RESCHEDULE --k 8
.venv/bin/zen colloquial --language hi-IN --function closing
.venv/bin/zen colloquial --language kn-IN --query confirm
```
The generator retrieves the same way automatically (prompt v3+: `{{register_examples}}`), conditioned on language,
scenario and communicative function, preferring high-confidence, short, issue-free entries and spreading domains.

## How to apply it
- Use an entry only when the same kind of phrase comes up. Never insert examples for their own sake.
- It is evidence about **register** (bookish → everyday), not a vocabulary list: do not substitute words mechanically
  and do not make every speaker use the same expressions.
- Keep meaning exact: an everyday phrasing that changes the amount, scope or commitment is wrong.
- English loanwords: the annotators' choice of script differs by language (Tamil often writes them in Tamil script,
  Kannada/Telugu in Latin). For STT text follow `registries/linguistic/script_policies.yaml`, not the examples.

## Limits (state them; do not hide them)
- Agent speech only: there are **no customer turns and no multi-turn exchanges**. It cannot teach how customers talk.
- No automotive domain; one annotator per entry, no adjudication; uneven coverage (ml 7,418 entries, ta 279, mr 536,
  hi 572). 72% of entries bundle several phrases in one row (flag `multi_phrase_row`); 14 have shifted columns.
- Not native-reviewed for this benchmark.
