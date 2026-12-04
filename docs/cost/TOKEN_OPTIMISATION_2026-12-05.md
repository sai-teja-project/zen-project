# Token optimisation: measurement and plan (₹0, 2026-12-05; stored correctness-1 final ledgers, c1 arm, 10 calls, true prices, INR 96/USD)

## 1. Where the money goes (per call: $0.476 = ₹45.7, caller uncached)
| role | requests/call | fresh input tok | cached input tok | output tok (reasoning) | $/call | share |
|---|---|---|---|---|---|---|
| agent (Neon HIGH) | 16.5 | 40,138 | 43,180 | 6,376 (5,497) | 0.2225 | 46.7% |
| caller (Opus, uncached) | 11.0 | 37,546 | 0 | 1,349 | 0.1772 | 37.2% |
| adjudicator (Opus) | 4.8 | 6,795 | 0 | 902 | 0.0452 | 9.5% |
| audit (Opus) | 1.0 | 3,629 | 0 | 434 | 0.0232 | 4.9% |
| tightener (Neon LOW) | 0.2 | 43 | 0 | 311 | 0.0048 | 1.0% |
| planner (Sonnet) | 1.0 | 583 | 0 | 241 | 0.0036 | 0.8% |
Top 80% = agent + caller (84%). Inside them: agent output is 43% of agent cost (thinking is 86% of agent output: 5,497 of 6,376 tokens), agent fresh input 54%; caller fresh input 85% of caller cost.
Agent input by component (chars): system 65% (of which the deployer coaching block, colloquial register + style + call handling, is 58%; persona, records, policies and spec lines 42%), tool schemas 9%, history and tool results 26%. Caller input: system 89%, history 11%.
Regenerations: 2 of 165 agent requests (1.2%) are gate retries; tightener rewrites 0.2 requests per call: negligible. Agent thinking per request: p50 253, p90 634, p99 1,549 tokens.
Cross-call static prefix: audit and adjudicator system prompts are identical across calls (1 distinct each); agent and caller systems share no prefix across calls (persona/records come first).

## 2-4. Levers
| # | lever | saving per call | quality risk | validation |
|---|---|---|---|---|
| 1 | caller on the cached Opus route (done, explicit per run) | ₹10.2 (-60% caller) | none (identical bodies except cache_control; canary 75% read share) | done |
| 2 | adjudicator cached | ₹0.9 | none (drift check passed) | done |
| 3 | explicit Gemini context cache for agent system + tools (cache share now 52%, system+tools are 74% of input) | ~₹5 | none on output if the body is unchanged; storage fee and cache-create call to be priced | verify request bodies byte-equal apart from the cache field; one paired replay |
| 4 | audit rubric cached across calls (static system, 34% of audit input; hits only when calls overlap within 5 min) | ~₹0.5 | none | measure hit rate in the screen ledger |
| 5 | Batch (Opus -50%) / Flex (Gemini -50%) for OFFLINE judges, fact-checks, escape checks; not the blocking in-run audit | ~₹3.8 per evaluated call (offline spend only) | none (same model, same input; latency) | one 5-call batch vs live comparison |
| 6 | thinking cap at observed p99 (1,549) | ₹0.07 | none | not worth it: p99 cap removes 49 tokens per call |
| 7 | ~~order gates -> DeepSeek shadow -> Opus audit only if both pass~~ DROPPED by owner rule 2026-12-05: the Opus audit runs on every call | ~₹0.7 gross, about 0 net after the shadow's cost | audit not run on already-failed calls: diagnostics lost (diagnostic runs keep the full audit) | replay on stored calls: 30-40% of calls would skip the audit |
| 8 | early abort after an unrecoverable hard failure (production only) | about ₹0: all 15 stored failures are end-of-call (audit 11, validator 4); none is detectable mid-call | none | nothing to validate on stored data |
| 9 | thinking HIGH -> MEDIUM (Neon) | ~₹3.2 (-40% of thinking spend; Hydrogen halves anyway) | HIGHER: agent errors are the main failure class (25-35% base rate) | turn replay of the 11 failing turns + gate check ($0.5), then a paired screen arm |
| 10 | colloquial/coaching trim or corpus swap (58% of agent system) | ~₹1 (cached after turn 1) | register realism, language fidelity | gates + shadow on a replay; native-speaker review is not available |
| 11 | scenario-only tool schemas (9% of agent input) | ~₹1 | agent loses tools it may legitimately call | tool-call replay on stored turns |
| 12 | compact tool-result history | ~₹0.6 | agent loses facts it must quote | gates (grounding) on replay |
| 13 | remove duplicate prompt rules | <₹0.5 | rule interactions | prompt diff + preflight |
Reference: the agent swap Neon HIGH -> Hydrogen HIGH (screen running) is worth about ₹10.7 per call, more than 3-13 together.

## Proposed adoption order
1. Done: cached caller and adjudicator (₹11).  2. Lever 5 now for all offline evaluation (no run impact).  3. Lever 3 (explicit Gemini cache): the next real saving, engineering plus a body-equality test.  4. Lever 4 (free, measure first).  5. Screen result decides the agent; then lever 9 on the winning agent via replay then a screen arm.  6. Levers 10-13 only if (7 is dropped; the owner rule is that no cost lever may reduce quality) a measured saving justifies the risk (each under ₹1).  Lever 6 and 8: skip.
Projected per call with levers 1-4 and Hydrogen HIGH if the screen supports it: about ₹19 (from ₹45.7).
