# B3 review fixes + production aggregates (owner, 2026-11-28/29) — $0 (no paid call in this step)

## B3 re-score (all fixes; zen.qa.score_call)
**4 of 12 clean, audited and defect-free: P1601-000, -002, -003, -007** (owner estimate 3-4).
Rejected: result_fidelity 5 (001 says refund days unknown although refund_days=7; 004 24 h vs sla_hours 48; 005 "system didn't open"
after an OK result; 006 SLA 48 vs 24 and 5 min vs 2; 011 24 h vs 48 + promises "only the service amount will be billed"),
eta 1 (009 E30: 6 vs 19:00; E22 passes), validator 2 (008 romanised Hindi agent; 010 slot before lookup), tool_schema 1 (006 retry
with a new idempotency key). The earlier false rejections are gone (004 heard_only, 006 fragmented id).

## Salvage (strict prefix salvage, A8 rules; measurement only — NOT counted toward qualification)
| | Items | Early half | Late half | Items per $ |
|---|---|---|---|---|
| Whole-call (4 clean calls) | 54 | 37 | 17 | 63.8 |
| Salvage (8 rejected calls) | 88 | 78 | 10 | — |
| Whole + salvage | 142 | | | 167.8 |
Spend basis: B3 all-in $0.8464.

## Fixes (root cause -> fix)
| # | Finding | Fix |
|---|---|---|
| 1 | stated values drift from the latest result | result-slots/1: author writes ⟦field⟧, code fills from the latest result in replay; result-fidelity/1 gate (durations by unit, denied values) |
| 2 | false failure (005) | result-fidelity/1: "failed" after an OK result fails |
| 3 | retry used a new key (006) | idempotency key = hash(plan, tool, arguments); retry-key/1 gate |
| 4 | unreturned outcome (011) | outcome-claim/1 gate + audit item |
| 5 | G1 on a fragmented heard id (006); heard_only on the caller's own quote (004) | fragmented-ids/1; caller-knowledge/1 |
| 6 | ETA compared with a later result / 12-h reading | per-turn latest result; 6 = 18:00 unless a morning word; question only if the same sentence ends in "?" |
| 7 | "2005 hundred" (007) | English scale words in the channel |
| 8 | booking figures did not add up (002) | loans scaled with the call factor; balance recomputed; booking world check before spend |
| 9 | workshop-code plants | UNKNOWABLE_PLANTS excluded by the planner |
| 10 | gate defect bank | B3 001/004/005/006/008/009/010/011 must_reject; 000/002/007 must_accept: 22 reject, 7 accept, CI green |

## Production aggregates (owner approval 2026-11-29): built in ~/zen_private_prod by code, no model call, no network
Builder `~/zen_private_prod/build_aggregates.py`, privacy check `check_aggregates.py` (0 hits: no long strings, no digit runs, no
names/cities/dealers, word entries with support >= 20 calls). Committed: `registries/linguistic/production_aggregates/`.
Sources: 4,737 good calls + 358 automotive + 849 cross-domain (hi 4,001, ta 251, other 1,692 calls).
| File | What it holds | Where it changes generation |
|---|---|---|
| caller_cadence_v1.json | words per caller move (ack ~2, consent ~1-2, id ~9, other ~7-8; p90s), id-giving patterns, consent words (hi: yes, ok, हाँ, ha; ta: none reach 20 calls), English bridge words | `author_mode.caller_cadence_line`: one line appended to the caller guidance per language |
| stt_confusion_pairs_v1.json | number phrasing: digits 94.5% (hi), 95.3% (ta). **Digit confusion pairs: none derivable by code** (no ground truth; agents speak numbers as words; read-back corrections one digit apart: 0) | `stt_channel.keep_as_words`: ~5% of number-bearing caller turns keep their number words (58/1000 in a test) |
| situation_patterns_v1.json | per use case (service 480, sales 607, rsa 120 calls): repeat requests, hello loops, busy callers, language switch, very short calls, endings, tool use | `production_rates.rates_for(archetype)`: naturalistic natural-event rates per use case (replaces the model-labelled reference for those events) |

## Privacy incident found (second)
`~/zen_private_prod/production_labels/` (2026-11-23): 358 automotive production calls were sent to Gemini 3.7 flash (364 requests),
DeepSeek v4.1 flash via OpenRouter (359) and Sonnet (259) for labelling. Production text left the store. Not re-run; the new
aggregates are code-only, and production_rates now prefers them.
