# Amendment 27: profile zen-v3-gold-b2 and the paid pooled equivalence test, Control vs (b2)

Owner decisions: 2026-12-02 (approve (b2); paid equivalence test, hi + ta, 40 plans per arm, paired, same seeds; cap $24 hard stop; no arm (a)) and 2026-12-03 (monitor additions; record that move-conditioned caller bands are off in both arms; push before the run).

**Change (code).**
- `src/zen/engine/agent_prompt_b2.py` (agent-prompt-b2/1) and the engine profile **`zen-v3-gold-b2`** (`registries/engine_profiles.yaml`, key `agent_prompt: b2`). `src/zen/engine/v3.py` applies it only when the active profile has that key. It (1) removes the three VOICE_STYLE clauses that conflict with AGENT_NOTES, (2) appends the existing agent-rules/1 and agent-rules/2 texts (previously applied only by the Engine W agent), (3) for hi-IN only, appends a REF-2 hi/automotive ranges line worded as a tendency. Not changed: the business prompt's SOP confirmations and read-backs, all gates, the tightener, the caller prompt and its length bands.
- Telemetry only (no effect on generation, traces or acceptance; both arms): decision events `prompt_blocks` (block names, chars, estimated tokens, profile) and `caller_length_band` (band, lo, hi). `test_traces_byte_identical_with_stream_on_and_off` still holds.
- `scripts/screen_stage1.py` phase 3 (`--plans-file`, `--plan-range`, `--owner-cap-usd`): settings `equiv-control` and `equiv-b2` run the same roles and the same plans; they differ only in the engine profile. `scripts/screen_preflight.py` accepts the same arguments.
- `scripts/equiv_evaluate.py`: pre-registration, live status, early stop and verdict. Monitor: `watch.html`, `equiv.json`, `turns.json`, `callinfo.json`, `failures.json` (separate repo `~/zen_dev/zen_monitor`).

**Pre-registration (written to the run folder before any paid call; copy in `docs/experiments/equiv_b2/PREREGISTRATION.json`).**
Quality floor as approved: spotless lower bound >= floor - 0.10; 0 hard-gate hits in accepted calls; application-verified plants >= floor - 0.10; no core realism statistic worse; audit findings <= floor + 0.10. Required confirmations before guarded actions must not fall. Realism must rise (consent-kind rate, back-to-back consent and unprompted offers toward their REF-2 bands; question-ending rate inside its band). Early stop after 10 plans per arm: any hard-gate hit in an accepted (b2) call, or (b2) spotless >= 3 below Control.
**Move-conditioned caller length bands are OFF in both arms** (they are not implemented; both arms use the existing move-agnostic bands, ZEN_CALLER_REALISM=1). That fix is a separate, later test.

**Run.** hi-IN 20 + ta-IN 20 plans (seed 2701, pinned in `docs/experiments/equiv_b2/plans.json`), two arms, cap $24 hard stop (estimate $22.4 + $1.4 reserve), drift check reused (adjudicate/2, recall 0.944, specificity 1.0). Nothing is adopted without the owner's go.

**Tests.** `tests/unit/test_agent_prompt_b2.py`, `test_b2_mock_run.py` (both arms end to end on the mock participants), `test_equiv_harness.py`, `test_equiv_evaluate.py`.
