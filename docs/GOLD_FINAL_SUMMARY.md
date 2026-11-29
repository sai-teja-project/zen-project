# GOLD line: final summary (GOLD-T1, GOLD-T1b; closed 2026-11-29)

**Verdict: FAIL.** GOLD-T1 had 0 of 12 spotless. GOLD-T1b had:
- (a) 1 of 12 as generated;
- (b) 3 of 12 after amendment 4;
- (c) 5 of 12 after amendment 5, which the verdict uses.

All fixes in (b) and (c) were post-hoc. The question rate over the spotless calls in (c) is 0.415, above the 0.35 limit. There was
no discrimination probe. This is the last run in this line of work. Details: docs/GOLD_T1.md,
docs/GOLD_T1B.md. Call log: https://claude.ai/artifact/WhzACw9ejdkw1RVji3zkDs.

## What was built
- **zen-v3 GOLD:** a live two-model call simulation.
  - Agent: Gemini 4 Neon (HIGH thinking) on real tool calls against a signed sandbox.
  - Style tightener: Neon.
  - Caller: Claude Opus 5.5, seeing only its own synced records and the current storyline beat.
  - Hard per-turn gates (up to 3 retries per turn): promise, authority, unreturned outcome, repeated line, caller drift, early close.
  - Then end-of-call gates, a blocking Opus audit and a blind pairwise check.
- **Infrastructure:**
  - a Vertex adapter (string enums, grouped parallel function responses, transport retry);
  - caller-view sync with a pre-flight check that blocks before spend;
  - the full tool payload passed to the audit;
  - a model check (canary) with a tool probe;
  - an all-in spend governor, a cost projection and resume from saved plans;
  - a code-only re-score.
- **Known-answer tests** for every gate fix, on unedited trace copies. The suite reached 1,238 passed.

## Defect classes found, and where they came from
| Defect class | Example | Source |
|---|---|---|
| Vertex function-calling: non-string enums, ungrouped parallel responses | GOLD-T1: 4 calls lost | **our code** (adapter) |
| Caller view built before ID remap and record variation | GOLD-T1: 10 of 12 calls mismatched (stale plate in 007/011) | **our code** |
| Audit saw only "TOOL OK", not the tool payload | GOLD-T1 009 | **our code** |
| Gate false positives: negations, Tamil paraphrases, plurals, "not found" read as authority, a noun read as a send promise, offers read as promises, a planted self-correction read as drift, romanised Tamil hour words, a paraphrased complaint | GOLD-T1 003, 005, 007, 011; GOLD-T1b 000, 001, 005, 008 | **our code** (gates) |
| S2 turn length ran as a per-call kill, against the approved batch-only criteria | GOLD-T1b 002, 004, 006, 007 | **our code** |
| Retry counter counted failures as retries; projection divided prior spend into the per-call rate | GOLD-T1b stop after 2 calls | **our code** |
| Audit given no scenario policies; identity check applied where not required; blind loss counted as rejection; callback offer read as a promise | GOLD-T1b 003, 005, 007, 008 | **our code** (measurement, amendment 5) |
| Caller re-asks what it already knew (P1) | GOLD-T1b 008 (c) | **model** (caller) |
| Repeated lines (S3) | GOLD-T1b 004, 011 | **model** (agent) |
| Disclosure before identity confirmation (BI) | GOLD-T1b 005, 007 | **model** (agent) |
| Promise without action, or an outcome no tool returned (A1) | GOLD-T1b 007, 009 | **model** (agent) |
| Caller uses the wrong gender form for the agent | GOLD-T1b 000 | **model** (caller) |

Most of the call losses came from our own code, not from the models.

## Integrity incidents
1. **The proxy served Gemini 3.6 Flash for both DeepSeek aliases** (2026-11-29, from 14:17). The model check refused it, and no earlier
   result was affected: all 2,545 earlier DeepSeek rows were routed to OpenRouter. DeepSeek is on hold for every role.
2. **Single-family auditing:** Opus 5.5 was the only auditor and blind judge. No OpenAI model was configured, and DeepSeek was on hold.
3. **Post-hoc measurement fixes moved the count from 1 to 3 to 5 spotless.** All three counts are reported. A fresh audit per
   re-score also changed findings that the fixes did not touch.
4. **Vertex prices are assumed** (no cost is returned). Neon's $2.06 of the $6.22 GOLD-T1b total uses an assumed price.

## What the evidence supports, and what it doesn't
- **Supports:**
  - The engine runs live calls end to end within budget: GOLD-T1b cost $6.22 in total, or $1.24 per spotless call on count (c).
  - Caller view and sandbox agree.
  - The agent's turn length is within the reference (p90 31 words). The question rate is not (0.415).
  - Opus preferred 3 of the 4 calls that passed the gates over earlier group1-b2 calls, stably in both orders.
- **Does not support:**
  - Any benchmark, ranking or discrimination claim (no probe ran).
  - Any claim about the Neon agent's general quality.
  - Any reliability estimate (n = 12, single-family judging).
  - Native-speaker or human validation (none happened).
  - That the gates are now free of false positives. 008 shows a further class (a callback offer) that was reported and not fixed.
