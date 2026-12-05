# Tracked files vs personal details from production (owner check 2026-12-05)

`scripts/pii_tracked_check.py`: production values extracted from the primary production call files only (derived copies hold our own synthetic text), held as hashes in memory; every text file in `git ls-files` (4,246 files) scanned. Counts and paths only; no value is printed or stored.

| Class | Production values | Tracked files with a match | Matches |
|---|---|---|---|
| Phone numbers (10-digit, Indian mobile) | 8,330 | 22 | 24, from 2 distinct numbers |
| Vehicle registrations | 46 | 0 | 0 |
| Long ids (9+ chars, letters or digits) | 30,549 | 22 | 24, the same two numbers (the phone pattern is also an id pattern) |
| Person names (honorific + name in production) | 135 | 56 (heuristic) | see below |
| Addresses | not extracted | not checked | no reliable pattern; not covered by this check |

## Phone numbers
- Number A: appears in 40 production calls and has a placeholder pattern (repeated or sequential digits). In 6 tracked files (8 matches: unit-test fixtures and their HTML dossier copies). Placeholder; no action proposed.
- Number B: not a placeholder pattern; appears in 15 production calls (so it looks like a shared or business number, not one customer's, but I cannot tell without reading calls and have not). In 16 tracked files, 1 match each: `registries/linguistic/skills/ml-IN.yaml`, its handoff and release copies (`data/handoff`, `data/releases/*`, `data/snapshots`), `docs/linguistic/SKILLS_REPORT.md`, three tests (`tests/test_grounding_cards.py`, `tests/test_realism_enforce.py`, `tests/unit/test_guidance.py`) and their dossier HTML copies.

## Names
The heuristic over-reports. 11 distinct name-like tokens from production occur in tracked files outside very common words: 7 are in the generator's own synthetic name pool (`src/zen/simulation/name_slots.py`, so a coincidence of common names); 2 are ordinary words (a licence file and a VM inventory); 2 remain, in the ml-IN handoff prompt and docs SYN persona pages (1 token) and in the persona generator and gate fixtures (1 token). The per-file name counts of 328 are mostly one common first name in gate-KAT fixtures. I cannot say any is a real customer without looking at the calls.

## Proposed fix (for approval; nothing applied)
1. Replace number B with a synthetic number in the 16 tracked files (skill example, derived handoff and release copies, 3 tests and their dossier copies). Caution: the skill file edit changes `registries/linguistic/skills/ml-IN.yaml`'s hash and the released bundles are historical; I would edit the live skill and tests only and record the release copies as known, unless you want them rewritten.
2. For the 2 remaining name tokens, you decide: review them privately, or replace them with names from the synthetic pool.
3. No action on number A, registrations (0) or the other names.
