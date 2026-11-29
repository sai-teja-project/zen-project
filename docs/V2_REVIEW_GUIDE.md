# zen-v2-single: review guide (2026-11-27)

This guide is for a reviewer, human or LLM, checking the v2 trace generator for mistakes, loops and implementation problems.
Everything that produces a v2 trace is in this repository. The stored runs are in `experiments_store/v2/`.

## How one call is made (profile `zen-v2-single`)

1. **Plan.** `src/zen/engine/planner.py` `plan_v2`:
   - archetype, direction and language
   - 0–3 planted conditions on caller turns 2/4/6
   - about 30% naturalistic plans, which follow the production outcome mix
   - never gives_key and gives_arguments on one lookup
2. **Situation, built in code.** `scripts/v2_run.py`:
   - `mock_situation` picks a stored situation from `registries/domains/automotive/situations/`.
   - `localise` sets the caller persona from the plan's language pool and the register for the call's language.
3. **World.** `src/zen/simulation/author_mode.py`:
   - `remap_ids`: per-call record ids, confusable ids in about half the calls.
   - `vary_records`: city, dealer and RTO drawn together; plates carry the city's RTO; agent persona from the language pool; car model and amounts.
   - `world_check.issues`: consistency is checked before any spend. Plates must match the dealer city.
4. **Precompute.** `precompute` gives the lookup results in code, and they are put into the prompt.
5. **Planted lines.** `src/zen/engine/planted_lines.py`:
   - the exact critical part of each planted caller line
   - the reference calls that code inserts:
     - the dated call after the temporal line
     - the faulted call
     - the due lookup after gives_key / gives_arguments
   - the recognised form of a planted ID confusion (confusion-first)
6. **Author.** One Sonnet request writes the whole call, tool turns included; there is no tool loop.
7. **Repair loop.** In `_run`:
   - `apply_inserted` runs, then the draft gates (`_pre_issues`), then the replay (`_finish`), then the post gates (`v2_run.turn_issues`).
   - At most **2 targeted turn repairs** (`MAX_REPAIRS`), then the call is dropped.
   - There is never a full regeneration.
8. **Replay.**
   - STT channel in code: digit rendering is not an error; only planted confusions carry the STT tag.
   - Planted confusion exactly at the planted turn, on the planted value.
   - Lookups after the confusion use the recognised id.
9. **Gates.** `src/zen/engine/v2_gates.py`:
   - opening, leaks, replay, realism (median ≤ 20, p90 ≤ 26), planted (each condition's own boundary)
   - one target per boundary, language, address, region (plates)
   - validator codes
10. **Items.** `src/zen/evaluation/designed_items.py` derives the items in code, twice, and the two derivations must be identical.

## Spend guard

- `ZEN_NO_SPEND=1` makes every provider call raise `NoSpendError`. `scripts/v2_rescore.py` sets it before any import.
- A real run needs `--run-id` and `--budget-usd`, which becomes the governor cap. Without them `v2_run.py` exits.
- In the past, importing `v2_run` started a batch. That batch is P1 in `experiments_store/v2/v2single40`, marked unapproved in the ledger.

## Places worth checking

- **Loop termination.** `while True` in `author_mode._run` breaks on:
  - no issues
  - `len(repairs) >= MAX_REPAIRS`
  - no turn-addressable issue

  Check that a repair that changes nothing cannot spin.
- **Idempotence.** `apply_inserted` runs before every gate pass. A second pass must not insert again; there is a test for this.
- **Turn counting.** Customer turns are counted from 1, silent turns included. The planted gate counts `customer_speech` and `no_input` events.
- **Confusion consistency.**
  - `planted_lines.lines` and the replay must produce the same recognised form (`stt_channel.confuse`, deterministic).
  - After the confusion, the clean value may appear neither in agent speech nor in a lookup until the caller repeats it (`clean_id_after_confusion`).
- **Known open issues.**
  - Two repairs do not always remove the clean id from agent speech. Confusion-first (planted-lines/6) is the fix; it has not yet been measured on a live batch.
  - Plates are rewritten by string substitution over the state JSON. A plate-like string inside free text would be rewritten too.
  - The romanised-language check uses marker-word lists. It is a heuristic, not a language identifier.

## Tests

`.venv/bin/python -m pytest -q tests`. The known-answer tests for the v2 rounds are in `tests/unit/test_v2_fixes_round{2..6}.py`, `test_single_request.py`, `test_spend_guard.py` and `test_world_check.py`. Their fixtures are in `tests/fixtures/v2/`.
