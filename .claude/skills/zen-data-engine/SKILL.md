---
name: "zen-data-engine"
description: "Use when building, changing, running or auditing the ZenVoice-Bench data engine (synthetic Indic voice-agent call generation, gates, audits, M-META metadata, GOLD runs), and before every run or milestone (load the open lessons and the audit checklist)."
---

# ZenVoice-Bench data engine: how to build, run and audit it

**The goal** is a trustworthy benchmark of realistic, verified synthetic voice-agent calls in Indian languages, with eval items per sub-axis.

**Roles:** you (Claude Code) implement the engine. The owner and the owner's reviewer approve. You do not act as the engine, and your own classifications are proposals only.

**How you work:**
- Take scoped instructions from the owner.
- Run only what is approved.
- Report evidence, not assertions.
- Stop at every stop condition the owner sets.

(Adapted on 2026-12-01 from the owner's skill card for Claude Code as the builder; no rule weakened.)

## Standing rules (from the repo's CLAUDE.md; never relax them)
- **Spend:** no paid API call without an explicit numeric budget from the owner. Report spend from api_ledger.jsonl.
- **You are not the engine:** you build it. All generation, authoring, review and labelling runs as scripts calling providers.
- **Coverage:** never award coverage from intent.
  - Designed, realised, qualified and discriminative are separate stages.
  - Only verified, mutation-qualified items in a frozen manifest count.
- **Families:**
  - judge family ≠ agent family;
  - reviewer family ≠ author family;
  - catalog author's family ≠ agent-under-test's family.
- **Criteria:** fixed at milestone start. Changes are versioned amendments; never silently change frozen configs or tests.
- **Traces:** never edit generated traces by hand; keep every attempt.
- **Validation claims:** never claim native-speaker, human or real-audio validation that hasn't happened.
- **Production calls:** for learning the essentials, never for copying. Only aggregates enter the repo, and no production text goes to external APIs.
- **Canonical lists:** only the owner edits LISTS.yaml and approves canonical lists.

## The engine as it runs today (updated 2026-12-02)
- **Profile:** `zen-v3-gold` in `registries/engine_profiles.yaml` (replaces the old env `ZEN_V3_GOLD=1`). Never add engine switches outside the profile.
- **Roles:** planner/situation = Sonnet (low); caller = Opus 5.5; reference agent = Gemini 4 Neon (HIGH, live sandbox tools); tightener = Neon (LOW);
  blocking audit, 3-vote adjudication (adjudicate/2), blind judge, drift check = Opus (different family from the agent; no second judge family yet).
- **Pipeline:** plan (code) -> storyline beats -> caller/agent turns + STT channel (code) -> per-turn gates -> tightener -> end-of-call gates -> audit -> adjudication -> realism verdict.
  A beat is done only on evidence: event plants by events, an stt_confusion only when the channel applied the corruption (beat-verify/3).
- **Preflight before any run:** `scripts/screen_preflight.py` (list `baseline` plus the setting in `--settings`), drift check `scripts/adjudicate_drift_run.py`, committed-tree full suite.
- **Tracks:** Track A = M-META vertical slice (`feat/m-meta-slice`, not merged, at slice approval); Track B = engine/screening line (merged into `dev/api-engine` 2026-12-02).
- **Known open defects:** reference-agent over-asking (diagnosis in `docs/STATUS_2026-12-02.md`; one prompt fix proposed, not applied); M-META CallInfo not yet wired into GOLD generation.

## Architecture (M-META)
1. **Layers:**
   - domain;
   - use case;
   - scenario, whose outcomes each carry the caller's private reason;
   - canonical non-overlapping tools: an entity/operation/scope tuple plus a semantic review;
   - compositions: only approved transition edges with evidence tags, a single direction per call, and chain length matched to production;
   - world state: 3 synced views, a diversity signature over prices and amounts, and situation templates with slots and no literals;
   - locale pack.
2. **Deployments:** calls are grouped by real agent deployment (dealer service, sales, RSA, finance/collections, insurance, OEM care).
   - Each deployment has its own tool subset, KB, policies and sandbox.
   - Cross-use-case chains are allowed only within one deployment.
3. **Two static prompts per deployment,** frozen within the deployment:
   - **Production prompt:** the business info plus behavioural rules.
   - **Zen prompt:** the persona, business info and policies as business rules, with no behavioural coaching.
   - **Per call:** only a fixed runtime context block varies.
   - **Derivability:** every checkpoint must be derivable from zen prompt + runtime context + tool results.
4. **Sub-axis selection is code only:**
   - obligations are derived from call facts;
   - each becomes a checkpoint: trigger, expected behaviour, hidden ground truth, failure caught;
   - each CallInfo has 5–6 checkpoint sets of 4–5 sub-axes;
   - at most 2 plants, for sub-axes nothing forces;
   - the coverage ledger fills the emptiest cells.

   No always-on credit. General-norm checkpoints (brevity, silence, barge-in) are a separate group that accepts several correct behaviours.
5. **Difficulty** comes from measurable settings and is a hypothesis until calibrated by pass rates.
6. **Languages:** a language-neutral core plus a locale binding.
   - Language-specific obligations come from the locale pack and are never translated across.
   - Parallel items share a pair_id.
   - Difficulty is measured per language.

## Adding a language (te, kn, ml, mr, en-IN, ...)
For each new locale:
- **Locale pack:**
  - script and code-mix norms per use case;
  - honorifics and gender agreement;
  - number forms (lakh/crore, fractions);
  - date, daypart and relative-day words;
  - STT confusion pairs;
  - names, cities, dealers and registration states of that region;
  - colloquial slices;
  - one STT script mode per call.
- **Language-specific obligations:** find natural ambiguities (like Hindi परसों) and fraction and number forms for that language.
- **Number normaliser and STT tests** for that script.
- **Production evidence:** check the call count per language. If it's under 30 labelled calls, tag any weights as borrowed, never observed.
- **Register in the persona** for both prompts.
- **Assertions:** cross-locale leftovers (the Barabanki case) and native-script share.
- **Validation:** mark everything as not reviewed by a native speaker; plan a native review export.
- **Rollout:** dry-compile parallel pairs with an existing language before any generation.

## Run protocol
1. **Before a run:**
   - acceptance criteria are written and frozen;
   - the budget is approved;
   - the drift check on labelled flags runs at the start (stop if recall or specificity < 0.9);
   - the committed tree is certified by a clean full test run on exactly that tree (compare tree fingerprints and junit timestamps against the commit time);
   - a bundle is written;
   - **the open lessons and the audit checklist below are loaded** (lessons loop).
2. **During a run:** keep the live watch page and the full viewer published. Report per call: verdict, first failing check, flags kept/cleared, spend vs cap.
3. **After a run, audit every turn of every call marked spotless:**
   - every number the agent says against the tool results (recompute the arithmetic);
   - read-back before every guarded action;
   - commitments fulfilled or explicitly declined (callbacks, sends, dispatches, promised times backed by tools);
   - a goal action or a justified hand-off, and a proper closing (not a cap cut);
   - run invariants (commitments, workflow steps, production text, ledger mapping), which must not be ignored by the verdict;
   - world consistency (locale versus location, records versus situation, shared worlds across calls);
   - STT script consistency within the call, and number normalisation;
   - plan versus realised outcome;
   - repeated consent asks, over-offering, repeated confirmations, ignored complaints.
4. **Report honestly:**
   - the spotless count per call, per distinct world and per scenario type;
   - separate gate false positives from agent errors from caller and world errors.

## Known failure patterns (check for these first)
- **Agent:**
  - promises (callbacks, times, updates) not backed by tools;
  - repeated consent asks;
  - over-offering after a decline;
  - verbose re-confirmation.
- **Engine and data:**
  - shared price lists or amounts across calls;
  - records that contradict their situation text;
  - localisation leftovers;
  - planned outcomes that never reach the caller;
  - per-turn STT script draws;
  - the number normaliser garbling ranges and lakh;
  - caller turns hidden by barge-in display folding;
  - glyph boxes, which are a font issue if STT transliterates them cleanly.
- **Detectors:**
  - commitment and read-back false positives: apologies, conditionals, past tense, already-fulfilled promises, spoken date/time as read-back;
  - temporal validators matching the wrong clause.

  When widening a detector:
  - keep natural true positives as KATs (e.g. an accepted-but-undispatched help offer);
  - require caller turns for "chose another option";
  - report red→green counts before and after.
- **Process:**
  - committing before the certifying run finished;
  - overwritten files (diff conftest and .gitignore);
  - stray processes corrupting test results;
  - a review page that only flags test assertions, missing loosened code (add detector before/after tables);
  - scope creep inside a milestone;
  - owner pastes that never reached you: acknowledge each owner guardrail by number, and say plainly when content is missing.

## Owner instructions you receive
- **Shape:** expect one self-contained block with the scope, what is forbidden (spend, generation, gate changes mid-run), numbered steps, acceptance criteria and a stop condition. If any of these is missing or contradictory, ask before acting.
- **Mid-run:** never change gates or criteria; record fixes as post-run amendments.
- **Evidence:** give events, turns, codepoints and counts, never assertions.
- **Your classifications are proposals:** route reds to the adjudicator (3 votes, a different family), and sample greens to estimate misses.
- **Read-only:** "question only: don't build, run or change anything" means read-only. Change no files and make no calls.

## Monitoring pages
- **Sharing:** artifacts from another account show "Page not found" unless shared as "Anyone with the link". Tell the owner when a page is private.
- **Live viewer:** it resets its tab on every republish, so read a call quickly or wait until the run completes.
- **Watch page:** its finished-calls table gives each verdict and its first failing check.

## Lessons loop (owner 2026-12-01)

**Files:**
- **Ledger:** `docs/lessons/LESSONS.jsonl`. Each line holds:
  - `id`, `date`, `run` (run or milestone), `category` (agent|caller|world|detector|process);
  - `what_failed`;
  - `evidence`: run/call/turn/event ids and file refs, **never production text**;
  - `root_cause`;
  - `safeguard {kind: kat|assertion|gate_fix|protocol_step|audit_item, description}`;
  - `status` (open|proposed|approved|enforced);
  - `enforced_by`: test ids;
  - `recurrence_of`.
- **Report:** `scripts/lessons_report.py` gives counts by category and status, lessons with no enforcing test, and recurrences per run. Every change-review page shows this summary.
- **Backfill source:** `scripts/lessons_backfill.py` (GOLD-T1..T5, M-META Phase 0, incident log).

**Rules:**
1. **After every run or milestone,** append the lessons with evidence.
2. **Propose a safeguard for each lesson.**
   - KATs and audit items may be added directly, with tests.
   - Gate, criteria, prompt or interface changes are amendment proposals only, applied after owner approval.
3. **Closing a lesson:** it reaches `enforced` only when its safeguard exists AND a test in `enforced_by` fails on the original case.
4. **Before every run or milestone,** load the open lessons (`lessons_report.py`) and the audit checklist above.
5. **After every run,** report recurring failure patterns. A recurrence means the safeguard failed. Record it as a new lesson with `recurrence_of` set.

## Quality floor (owner rule 2026-12-02, permanent)
Quality must never drop below today's level, for cost or for anything else. "Today's level" is measured numbers in
`registries/evaluation/quality_floor.yaml` (spotless rate, hard-gate hits in accepted calls, planted-condition realisation, realism vs the production reference,
audit findings per call, KAT pass per validated sub-axis, blind preference), each with its source run ID. A change (cheaper model, caching, shorter prompts,
fail-fast, code-first checks) is adopted only if a pooled equivalence test on the same plans shows no metric worse than the floor beyond its stated tolerance.
Same models for the gold content until that test passes. Tolerances are proposed in `docs/STATUS_2026-12-02.md`; the owner approves them.

## Journey log (dated; newest last)
- **2026-11-26:** FINAL_PLAN dual engine (zen-v2 / zen-v3); tiers v2-tiers/4; coverage control.
- **2026-11-29:** v3-t1 and v3-t2 fail, v3 parked; privacy incident #3 (GitHub export), allowlist export; GOLD-T1 0/12, GOLD-T1b 1 → 3 → 5/12 after post-hoc fixes (FAIL). Opus caller + Gemini 4 Neon agent two-model "GOLD" engine built.
- **2026-11-30:** GOLD-T2 4/12, T3 5/12, adjudicate (3 Opus votes, drift check) adopted, T4 10/12 → 8/12 after call-ending rules, T5 7/12 FAIL ($5.86); incident #4 (false positive); REF-2 production reference.
- **2026-12-01:** M-META Phase 0 and pilots (difficulty spread, DeepSeek hold, third-family canary not passed); lessons loop (LES-xxx); fixes 4–7; slice runner.
- **2026-12-02:** Track A slice authored (24 items, 11 flagged, stopped for approval); screening re-run with fixes at the source (amendments 23–25: turn budget, caller guard, tightener LOW, derived date, realism verdict, preflight, cached-Opus candidate); drift check recall 0.944; baseline pair and wave 1 published (monitor `screen-s2-baseline`, `screen-s2-wave1`); status report with QUALITY_FLOOR/1; reviewer-confirmed corrections (REAL-3 unanimous, retries split into style rewrites vs regenerations, armed-but-unapplied stt_confusion).
- **Lessons that changed how I work:** affected tests first then the full suite on the committed tree (LES-061); worktree tests need `PYTHONPATH=src` (LES-071); tmux does not inherit credentials (LES-073); a beat marked done is not evidence that a corruption was applied; print counts and IDs, never reason strings or turn text.

### 2026-12-03 CORRECTNESS-1 milestone (replaces open-ended tuning; cost/realism work paused until it passes)
- Pre-registered `registries/evaluation/correctness_1.yaml` (spotless >= 0.90 on 30 fixed plans, 0 world contradictions, 0 void, 0 hard-gate hits, every non-spotless call labelled agent|caller|gate_false_positive|world|pipeline; QUALITY_FLOOR/1 holds).
- Step 1 world: `figure_check` (derived figures, blocking before spend, also in screen_preflight) + `caller_sync.derived_map`; planned situations with a record violation 10 -> 0.
- Step 2/3 prompts (profile `zen-v3-gold-c1`, `engine/correctness1.py`): one caller length source (move-conditioned production bands), intention-turn marker; one agent length rule, one question rule, scoped confirm rule, finish line. Review the assembled diff first (`docs/experiments/correctness_1/PROMPT_DIFF.md`).
- Step 4 gates: promise/7 (sentence-level offers), arg-agreement/2 (relative days, Roman/Tamil weekdays); `scripts/gate_fp_replay.py` before/after. Dev loop: `scripts/test.sh affected|fast|full`.
- **2026-12-03 (later): correctness-1 attempt 1 stopped after 3 calls** (first paid c1 call failed spec-rule agreement: the agent length/format rule sat after the deployer coaching marker, which `spec_rule_issues` does not read). LES-089: a prompt/gate/registry change is validated by the END-OF-CALL gate stack on the REAL assembled prompts before spend. `scripts/screen_preflight.py --mock-gates` (blocking, ₹0) assembles the real agent + caller prompts for every plan in every arm, runs spec-rule agreement with every rule type, one mock call per arm, and reuse-prompt equality. Option 2 rerun: c1 on 30 plans, control = 2 reused + 13 new, cap $19 counting attempt 1 ($2.25) (addendum 2).

- **2026-12-04: correctness-1 round 4 (repair, Option A)**. Attempt-2 failures traced to gate gaps (LES-090): the early-close retry note told the agent to repeat 'anything else?'; the clock reading passed as a returned time; caller repeat covered questions only. Fixes in profile zen-v3-gold-c1 only (closing_question gate, unreturned-outcome/2 clock rule, caller-checks/2 statement repeat, finish rule), KATs + offline replay on 910 stored calls + turn replay ($0.14), then addendum 5 and a 14-call validation round after owner approval.

- **2026-12-04: correctness-1 FINAL = FAIL (early stop at 10/30; c1 6/10 spotless; world/void/hard-gate 0; control 7/9 vs c1 5/9 on the same plans)**. LES-092: per-failure patching overfit the seen plans (round 4 9/10 seen, 6/10 fresh); agent model mistakes have a ~25-35% base rate under the current auditor. Owner decisions: c1's non-prompt fixes (checkers, world sync, plant feasibility, closing/sign-off gates) go into the base profile; c1's prompt changes stay unproven and the agent prompt stays GOLD's; no more generation on the remaining budget. Next milestone FILTER-1 (measure gates+auditor against an independent 2-judge panel on ~60 stored calls; pass = escape rate <= 5%) and an agent-model replay (Gemini 4 Hydrogen/Carbon/Argon vs Neon HIGH).
