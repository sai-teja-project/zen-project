# TICKET-001: parallel test isolation (shared `data/`): fix AFTER the correctness-1 run
Opened 2026-12-03 (owner decision). Status: open; scheduled after the correctness-1 validation run completes.

**Symptom.** Under pytest-xdist (`-n auto`, also `-n 2`/`-n 4` on the three files alone) these fail intermittently with FileNotFoundError / assertion on missing folders:
`tests/unit/test_compare.py` (all three tests), `tests/unit/test_orchestrator.py` (`test_batch_runs_end_to_end_and_gates_next`, `test_tampering_author_is_retried_once_and_stopped`), `tests/unit/test_engine.py::test_budget_exhaustion_stops`.
They pass serially (12 passed, about 2 minutes). They reproduce WITHOUT any correctness-1 change (the three files alone, with the c1 and preflight tests excluded), so this is test isolation, not the c1 work.

**Cause (working hypothesis).** The tests write to fixed folders under the repo's shared `data/` (`data/datasets/unit-orch`, `data/experiments/unit-compare`, `data/experiments/unit-orch`, `data/cache/mock-*`), and several fixtures `shutil.rmtree` the same folders (and the shared mock-provider caches `data/cache/mock-author`, `mock-author-tamper`, `mock-reviewer`) while another worker is using them. Grouping the files on one worker (`xdist_group` + `--dist loadgroup`) did NOT fix it, so the interference also comes from ordering inside a worker and from the shared caches, not only from concurrency across workers.

**Interim certification rule (owner 2026-12-03).** Green = (a) full suite in parallel excluding `test_compare.py`, `test_orchestrator.py` and `test_engine.py::test_budget_exhaustion_stops`, AND (b) those files/test run serially. Both must pass.

**Fix.** Per-test temporary data directories instead of the shared `data/`: make the data root configurable (env `ZEN_DATA_DIR`, default `data/`), point every test at `tmp_path` through an autouse fixture in `tests/conftest.py`, move the mock caches under it, then delete the two certification exclusions and the serial pass from `scripts/test.sh`. Acceptance: the full suite passes 5 consecutive parallel runs with no exclusion.

**Update 2026-12-03 (later).** A third flaky test appeared once in the parallel pass: `tests/unit/test_production_conventions.py::test_author_register_is_production_calibrated` (an env-dependent assertion on the author register text; passes alone and on a stashed tree, 6 passed). Likely an environment-variable leak between tests in one xdist worker (tests that set `os.environ` directly, e.g. `ZEN_PROFILE`). It is run serially in the certification of that day and belongs to this ticket: tests must use `monkeypatch.setenv`, and an autouse fixture should snapshot and restore `os.environ`.

- 2026-12-04: a second xdist-only failure observed, `tests/unit/test_judge_per_item.py::test_default_mode_and_scoring_version` (passes serial, 4/4). Same class (shared data dir / env). Certification rule unchanged.
- 2026-12-04 (later): xdist-only failures seen again: tests/unit/test_grounding.py::test_unchanged_engine_runs_grounded_composition and test_judge_per_item (both pass serially).
- 2026-12-04 (final prep): xdist-only again: test_leak_guard_corrected_identifier::test_unheard_identifier_still_raises, test_grounding (pass serially).
