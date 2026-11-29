# Zen v2.5 — Phase A report (2026-11-28)

Branch `dev/api-engine`. Spend: **$0.005867** (A1 canary only; `~/zen_experiments/v25-a1-canary/canary/api_ledger.jsonl`).
Re-score: `~/zen_experiments/v25-rescore.json` / `.txt` (gate suite hash inside). Tests: `tests/unit/test_v25_phase_a.py`.

## A13: aggregates that could be built inside ~/zen_private_prod (for owner approval; nothing built)
All local, counts only, no text leaves the folder, no model call:
1. **Caller cadence:** per language, caller words per turn (p10/p50/p90), share of 1–3-word turns, fillers per turn, self-corrections,
   repeat-request rate, out-of-order information rate.
2. **Situation patterns:** per archetype and direction, outcome mix, turns to outcome, share of calls where the caller states the reason
   in turn 1, third-party pickup rate, circumstance tags (driving, busy, at work) by keyword counts.
3. **STT confusions:** per language, digit/number/ID mismatch rate between the agent's read-back and the caller's correction, confusion
   pairs (digit pairs, number-scale errors), empty and fragment recognition rate, script mix of recognised text.
