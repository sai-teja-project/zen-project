# Replicating the Zen data engine from this repository

What is here: all code, registries, prompts, tests, docs; `data/` (zen CLI datasets incl. exp5–exp9, handoff prompts and
responses, releases, response cache); `experiments_store/` (every C+ experiment: situations, call records with ledgers and
receipts, downstream qualification outputs, v1.2 re-qualification and branch runs); `review/` (frozen sets, reports,
freeze/investigation scripts, session log); the native-annotator corpus (`registries/linguistic/colloquial_*.jsonl`).

Differences from the build machine (see `data/MASKING_NOTE.md`):
- customer contact details in the annotator corpus and Malayalam skill examples are masked (605 values);
- `data/.sandbox_key` (tool-receipt signing key) is not included: re-verifying stored receipt signatures needs it;
  generate a new key for new runs;
- this is a sanitized history (`gh-main`), not the original development history.

Setup
1. `python3.11 -m venv .venv && .venv/bin/pip install -e .` (pyproject.toml), then `.venv/bin/python -m pytest -q tests`.
2. Provider keys come from the environment only (`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY` /
   LiteLLM proxy settings as named in `configs/providers/profiles.yaml`). Nothing is read from files.
3. Paths: scripts in `review/reports/investigation/` and some batch scripts expect `~/zen_experiments` and
   `~/zen_reports`. Link them: `ln -s $PWD/experiments_store ~/zen_experiments` and `ln -s $PWD/review/reports ~/zen_reports`
   (frozen sets are in `review/frozen/`).
4. Paid runs refuse to start without `ZEN_SPEND_CAP_USD` and `ZEN_BUDGET_LEDGER_DIRS`.

Expected differences on re-run: model outputs are not deterministic; the response cache in `data/cache` only replays
identical requests; re-generation therefore yields different traces and costs money. Frozen sets are the reference.
