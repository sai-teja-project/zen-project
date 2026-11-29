# Retrospective discovery vs previously declared opportunities (2026-11-17)

Discovery ran on the 44 calls that passed deterministic validation (4 rejected calls excluded); 36 of them had candidate decision points.


## NATURALISTIC

| set | calls | A: declared before (generator-proposed, kept) | B: discovered (proposed) | C: verified + extracted | rejected by verification | unique sub-axes (C) | traces with ≥1 (C) | languages (C) | scenarios (C) |
|---|---|---|---|---|---|---|---|---|---|
| v5-B | 6 | 1 | 31 | 17 | 12 | 9 | 6 | 6 | 5 |
| v5-C | 6 | 1 | 31 | 20 | 11 | 10 | 6 | 6 | 5 |
| v4.1 | 4 | 20 | 30 | 19 | 11 | 12 | 4 | 4 | 4 |
| v3 | 8 | 0 | 83 | 64 | 20 | 16 | 8 | 6 | 8 |
| v2 | 8 | 0 | 72 | 56 | 20 | 15 | 8 | 6 | 8 |

## DIAGNOSTIC

| set | calls | A: declared before (generator-proposed, kept) | B: discovered (proposed) | C: verified + extracted | rejected by verification | unique sub-axes (C) | traces with ≥1 (C) | languages (C) | scenarios (C) |
|---|---|---|---|---|---|---|---|---|---|
| v5-B | 2 | 2 | 12 | 7 | 5 | 6 | 2 | 2 | 2 |
| v4.1 | 2 | 3 | 16 | 10 | 4 | 4 | 2 | 2 | 2 |

## Why proposals failed verification

- hindsight value: 178
- reference fails its own check: 9
- not discriminative: 5
- not a structural candidate: 2

## Agreement with previously declared opportunities (v2, v3, v4.1; exact boundary + sub-axis)

- both: 6
- old only (not rediscovered): 17
- new only (missed before): 143

## Sub-axis distribution of verified opportunities (all sets)

{'A05.S03': 46, 'A08.S02': 23, 'A03.S02': 21, 'A05.S05': 20, 'A06.S02': 17, 'A03.S04': 13, 'A05.S01': 9, 'A05.S07': 8, 'A05.S06': 7, 'A05.S02': 6, 'A07.S04': 5, 'A04.S01': 5, 'A03.S01': 5, 'A04.S03': 3, 'A04.S02': 2, 'A06.S01': 2, 'A07.S05': 1}

## Cost
Discovery: 547,505 Sonnet tokens (6 batched runs) for 44 calls → 12,443 per call; 2,836 per verified (point × sub-axis) opportunity. Deterministic verification and extraction: local, no tokens.
