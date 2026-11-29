# Handover — state of the Zen Eval Data Engine (2026-11-18)

Read `CLAUDE.md` first for the hard rules. This file covers what exists, what was learned, what is pending, and how
to resume.

## 1. What the system is
A pipeline that turns a dataset specification into frozen-checkpoint benchmark items for the LLM inside a voice agent:

**spec → business registry + opportunity map → feasibility → adaptive plan → sample config → author a complete
reference call → validate and replay → review → discover evaluation opportunities → verify → coverage ledger →
export (candidate inputs kept apart from hidden assertions) → splits and immutable release.**

The candidate sees only the deployer prompt, the speech-to-text history, runtime events, tool calls and results, and
the tool schemas. It never sees reference speech, private author context or the reference continuation.

## 2. Code map (src/zen)
| area | files | notes |
|---|---|---|
| schemas | schemas/{trace,config,checkpoint,domain}.py | canonical events; config incl. world_variant, customer.reason |
| registries | registries/domains/automotive/{catalog,tools}.yaml, scenarios/*.yaml (8 executable archetypes) | each archetype maps to a catalog composite (e.g. RESCHEDULE = AUT-C14); `business_purpose`, `customer_reasons`, `world_variants` |
| sampling | sampling/sampler.py, sampling/normalize.py | naturalistic budget (most calls have 0–1 situational facts), weighted settings, legacy-config normalisation (`zen normalize-configs`) |
| generation | generation/generator.py, world.py, knowledge.py | prompt v5 (`prompts/trace_generation/v5`); `generate_one` = single inference, or a bounded tool loop with a `sandbox_call` function (API authors); diagnostic target conditions are injected into the prompt |
| sandbox | environment/sandbox.py, environment/session.py | deterministic tools; signed (HMAC) session log; `verify_trace` requires trace = log |
| validation | validation/{validators,grounding,consent,stt_diff}.py | replay, observation invariant, grounding, consent, language/script, speakability, lifecycle, STT recognition vs normalisation (incl. number_substitution and number_segmentation) |
| evaluation | evaluation/{discovery,targets,applicability,evaluator,stats}.py | retrospective discovery + deterministic verification; target realisation; scoring (missing judge → BLOCKED, never PASS); cluster-bootstrap stats |
| engine | engine/{spec,registry,opportunities,feasibility,ledger,planner,runner,export,splits,release}.py | autonomous runtime; see docs/engine/ARCHITECTURE.md |
| orchestration | orchestrator.py | `run-batch`/`approve-batch` with a human gate between batches |
| linguistics | linguistics/{colloquial,skills,analysis,translit,script_policy}.py | 86 extracted spoken-language skills (registries/linguistic/skills/*.yaml), retrieval CLI `zen colloquial`, skill `zen-colloquial` |
| knowledge | registries/knowledge/conversation_behaviour.yaml (v1.5) | conversational logic CL1–CL8, agent responsiveness AR1–AR3, measured production evidence EV1–EV2 |
| reviewers | prompts/semantic_validation/logic_review_v3.md, critic_v2.md | logic reviewer is uncalibrated: on a 15-item held-out set it detects 7 of 9 defects but names the right category for only 2 of 9 |

## 3. Key findings so far (do not re-learn them)
- **Speakers voiced the scenario.** Root cause: the test designer's objective was shown as the speaker's goal; outbound
  calls had no stated purpose; customers had no private reason; legacy profiles stacked facts. Fixed (prompt situation
  text, business_purpose/customer_reasons, normalisation). See GENERATION_ROOT_CAUSES.md, phase 6.
- **Authors invented tool results** (a ₹1 EMI error). Fixed with authoritative sandbox observations. In hi/ta batch 1
  the signed log caught a real tampering author.
- **Diagnostic targets silently disappeared** (a numeric STT error became a Creta/Greta spelling change). Fixed: explicit
  target conditions plus `targets.check`. Historical realisation was 5/14; batch 1 was 6/8.
- **Turn shape vs 723 real calls** (aggregate, registries/empirical/turn_shape_2026-11-18.json): real customer turns
  have a median of about 6 words; about 23% of real calls are under 4 turns. Old synthetic calls were too long, v5 too
  short. Never enforce this as a quota.
- **Several "defects" were validator bugs:** callee says hello first; a closing followed by "ok"; speech after
  `<end_call/>`; calendar-derived weekdays; a call with no tools needing no session; digits changing with a clitic. All
  fixed with regression tests.

## 4. Data and experiments (data/datasets/<name>, data/experiments/…)
| dataset | what | status |
|---|---|---|
| exp-v2, exp-v3, pilot-v4(.1) | pre-v5 historical calls | development/calibration only, never benchmark |
| exp5-B/C | v5 without/with colloquial examples | superseded by later work |
| exp6-A..D | Tamil 2×2 (examples × skills), one matched config | done; 5 more languages planned (EXP6_PROTOCOL.md), not approved |
| exp6-smoke | first authoritative-sandbox calls | done |
| exp7-fix | 4 conversational-logic regenerations (before/after) | done (data/experiments/exp7/BEFORE_AFTER.md) |
| exp8-pilot | 24-config readiness pilot (FREEZE_v1, ACCEPTANCE_CRITERIA, AMENDMENTS) | batch 1 (6 calls) done; 18 configs deferred |
| exp9-hita | 100 hi+ta configs in 5×20 batches (FREEZE.json, ALLOCATION_AND_BUDGET.md with amendments) | **batch 1 done (20 accepted from 21 attempts); paused for team review; batches 2–5 not generated** |

Batch 1 report: data/experiments/hita/batch1/REPORT.json. It used 1.50M subagent tokens. Diagnostic targets not
realised in batch 1: TR-6a119fa79e3c (hi, A04.S01.V07) and TR-318c1067fcb0 (ta, A04.S01.V02).

## 5. Review artifacts (published claude.ai pages; owners differ because the user switched accounts)
- Hindi/Tamil batch 1: https://claude.ai/artifact/F3GK4AdXChns3sWu2DHpZf (private; spoken.html = blinded view).
  ChatGPT ZIP: data/releases/hita-batch1/hita-batch1_chatgpt_bundle.zip
- Consolidated review (all earlier sets + pilot batch 1): https://claude.ai/artifact/SterVF6GnTo6Rb3MPFpoKY. Older
  pages belong to other accounts and can't be updated; publish new ones if needed.
- Native-review worksheets: data/review/native/. Reviewer calibration set: data/calibration/logic/.

## 6. Open items (in priority order)
1. **Live API validation of the engine.** Needs an API key and pricing in profiles.yaml, plus user approval of the
   budget. Then run `zen engine run specs/calibration_pilot.yaml`.
2. **Team/native review of hi/ta batch 1**, then decide on batches 2–5 (`zen run-batch`, or re-plan through the engine).
3. Human calibration of the logic reviewer and the judge (held-out sets kept separate; never tune on held-out).
4. Candidate-model runs (3–4 models) for discriminative power. Probe legitimate alternative responses.
5. Rubric work for A02.* (language sub-axes are never recognised), A07.S06, A05.S04. Persona and security need
   designs. Multi-turn candidate evaluation is not implemented (A03.S03, A03.S06, A01.S03 stay unsupported).
6. Customer-side conversational data (role-play or authorised fragments): plan in PHASE4_PLANS.md §3.
7. Datasheet, licence and provider-ToS review, public package, verification of RELATED_WORK.md citations (τ-Voice is
   unverified).

## 7. How to resume safely
- Run the tests first.
- Read `STATE.json` / `run.log` in data/experiments/<exp>/batch<N>/ or data/runs/<name>/ledger.json before acting.
- For any new generation: freeze the configs, write acceptance criteria before looking at outputs, run in batches,
  report every attempt, stop on systemic failures, and ask before spending.

## 8. 2026-11-18 (afternoon): integrity, provider identity, first end-to-end API run
**Work happens in `~/zen_dev/Zen_Eval_Data_Engine` (git, branch `dev/api-engine`), NOT in the shared folder.** The shared
folder's existing files were overwritten three times by an external copy process (batched, original mtimes preserved,
new files untouched — consistent with a one-way rsync/SFTP sync from another copy). Evidence and a running watcher:
`~/zen_integrity/` (events.jsonl). Not committed to git: zen-agent-harness (PII), source workbooks, venvs, keys,
`registries/linguistic/colloquial_register.jsonl` (contains ~80 e-mail/UPI strings inside examples; scrub before commit).

Provider facts (verified by probes, see configs/providers/profiles.yaml):
* `claude-sonnet-anthropic` → api.anthropic.com (deployment 20b3efef66df9ea8). **Any request carrying `temperature` was
  silently served by gemini-3.6-flash (deployment 22c2dd8944922612).** Sampling is now omitted for Claude. The
  2026-11-18 morning smoke "Sonnet" trace TR-80ff41bf13a1 was very likely written by gemini-3.6-flash (not verifiable).
* `gemini-3.7-flash` alias is served by **models/gemini-3.8-flash**. `deepseek-v4.1-flash-or` → openrouter.ai.
* Every request records alias, group, host, model path, deployment, response id; mismatch stops the run.

Contract fixes: author opportunity labels are advisory (variant→sub-axis resolution logged; unknown ids dropped);
planner stores target sub-axes; prompt v6 shows no taxonomy ids; DeepSeek "parse error" was truncation at 16000 output
tokens; export now uses the same reference-defect exclusion as coverage (it previously exported all verified items).

**smoke-e2e-v3 (Sonnet author, Gemini reviewer, prompt v6)**: every stage executed — allocation → tool-assisted
authoring (12 requests, 2–3 sandbox calls per call) → replay/validation (4/4 accepted, first attempt) → logic review
(3 natural, 1 minor customer over-answer) → discovery (19 proposed, 18 verified; 1 rejected for hindsight) →
targets.check (A05.S05.V04 and A04.S01.V07 realised) → coverage ledger → export (18 candidate checkpoints, hidden
assertions separate). Cost $0.65: 194,594 in / 38,203 out (18,790 reasoning) / 0 cached tokens, 17 requests.
v1 and v2 of the run were stopped by the identity check (artefacts kept).

Open problems seen in v3 (not yet fixed): business coverage credits the planned archetype, not the realised path (the
SALES-EMI call never called the exchange valuation; the RESCHEDULE call ended deferred without rescheduling); prompt
caching never triggers (the cached system block is tiny); no native-speaker review yet. Domain grounding design and
plan: docs/engine/DOMAIN_GROUNDING.md; matrix: docs/engine/AUTOMOTIVE_IMPLEMENTATION_MATRIX.md.
