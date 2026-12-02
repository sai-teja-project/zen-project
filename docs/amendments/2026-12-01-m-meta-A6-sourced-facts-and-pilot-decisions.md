# M-META amendment A6: sourced facts, domain schema, and the owner's pilot decisions (2026-12-01)

## 1. Regulatory, tax and policy-limit facts are never LLM-authored

**What prompted this:** in the pilot, both authors and both reviewer families made errors on regulatory facts.
- **GST:** the owner verified the domain GST rejection was correct.
- **Insurance:** the insurance rejection was wrong.
  - The long-term third-party cover (3 years for cars, 5 years for two-wheelers) is still mandatory for new vehicles.
  - Only long-term own-damage cover was withdrawn, on 1 Aug 2020.

Lesson LES-044 records this.

**The registry:** `registries/meta/sourced_facts.jsonl`, schema `SourcedFact`.
- **Each fact carries:**
  - value and unit;
  - scope: vehicle category, fuel, engine cc range, length range;
  - source URL and title;
  - as-of date and re-check date;
  - evidence: fetch date, sha256, whether the value was found in the source, which keywords were found.
- **Approval:** a fact can be **approved** only by the owner, and only when its value was located in the fetched source.

**How it is filled:** `scripts/source_facts.py` uses web search and fetch over HTTP only. It never calls an LLM or a paid API.
- It writes **candidates** to `sourced_facts_candidates.jsonl`.
- The owner moves approved facts into the registry.

**Seed requests:** `registries/meta/fact_requests.yaml` holds the owner's stated facts as candidates only:

| Fact | Rate / term |
|---|---|
| Small cars (≤4 m; petrol ≤1200 cc / diesel ≤1500 cc), GST 2.0 from 22 Sep 2025 | 18% |
| Two-wheelers ≤350 cc | 18% |
| Larger cars/SUVs and bikes >350 cc | 40% |
| EVs | 5% |
| Compensation cess | abolished |
| Third-party cover for new cars / two-wheelers | 3 years / 5 years |
| Long-term own-damage cover | withdrawn 1 Aug 2020 |

**Code check:** `validators.regulatory_fact_problems` runs on every authored layer.
- Any literal regulatory or tax claim (a number near GST, cess, IRDAI, third-party, RBI, road tax and similar) fails.
- So does any `{fact:ID}` or `regulatory_limits` id that is not an **approved** sourced fact.

**Reviewers:**
- A new verdict, `needs_source`, which must list the claims.
- Reviewers use it instead of accepting or rejecting regulatory claims from memory.
- `needs_source` is neither an accept nor a reject. The item gets status `needs_source`, and it never counts in the rejection alarm.

**Sourcing run (2026-12-01): $0, 0 candidates.**
- Free search endpoints from this host fail: DuckDuckGo serves a captcha page, and Bing returns unrelated pages. 14 HTTP requests, about 0.6 MB.
- Lesson LES-045 records this.
- **Owner to choose:** supply official source URLs per fact (the script then fetches and verifies at $0), or approve a paid search API.

## 2. Domain schema (meta-schemas, amendment A6)

- **Per variant:** `Variant` carries price, `price_basis` (ex_showroom | on_road), `price_as_of`, `fuel`, `engine_cc` (required unless electric) and `length_mm`. These drive the GST slab.
- **Price tolerance:** `price_tolerance` is now ≤ 0.03 (proposal).
  - Rationale: list prices are published per variant, and ±3% covers dealer rounding and small offers without inventing prices.
  - Raising it needs an amendment.
- **Regulatory limits:** `Domain.regulatory_limits` maps field → sourced-fact id, never a literal value.

## 3. Owner decisions on the pilot report

1. **Privacy hit LES-042:** not classified blind. Its properties:
   - 12-word, 66-character maximal match (the guard's minimal hit is 8 words, 39 characters);
   - no digits; Latin script; 2 capitalised tokens; no brand or model word;
   - found in 4 production records, 0 other authored items, 0 registries.

   Item `prompts-003` is **discarded**. It was never reviewed or registered. It is regenerated in the re-pilot.
2. **Fixes approved (LES-038 to LES-041), each with a KAT:**
   - LES-038: the tool operation enum appears in the schema shown to authors.
   - LES-039: every code-enforced rule is stated in the prompt (`LAYER_RULES`, template version @2).
   - LES-040: the literal-leak validator allows the modal verb "may", business acronyms, line-initial words and contractions. Real leaks still fail: digits, gazetteer names, weekday and month names, number words.
   - LES-041: transition refs carry scenario names.

   **Re-pilot:** the affected layers (tools, scenarios, situation templates, transitions), locale phrasing, and the regenerated prompts item, within the remaining $5.92.
3. **Authors per layer (revisit after the re-pilot):**
   - **Opus:** use cases (with SOPs and policies), prompts, deployments.
   - **Sonnet:** situation templates, locale phrasing, transitions, tools, scenarios.
4. **Reviewers:**
   - The A5 both-accept rule stays.
   - Gemini accepted almost everything an Anthropic reviewer rejected (+1 realism bias), so it adds little independent checking.
   - **Proposed, not added:** a third, non-Google, non-Anthropic reviewer family. See `docs/m_meta/THIRD_REVIEWER_PROPOSAL.md`.
5. **Scope:** passenger cars only. Two-wheelers become the second domain pack later.
