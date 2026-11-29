# Storyline-first generation (design, for owner approval), 2026-11-27

Status: **design only, no code.** It replaces forced plants (inserted caller lines and inserted tool calls) in Engine W.
Every rule in `docs/CALL_SPEC.md` stays; this changes how a call is planned and how items are found, not what is accepted.

## 1. Why
Group 1 (`docs/GROUP1_CLOSE.md`): 50% acceptance after the free rescore. Most losses came from code-inserted plants
that did not fit the story: plants not realised (10 calls), audit failures for forced or unanswered turns, and R1/R3 drift
because the author wrote around fixed lines. Items were counted from the plan, so a plant that failed cost the whole call.

## 2. Pipeline

```
plan (code)  ->  storyline (planner LLM, small)  ->  author writes whole call (one request)
     -> code channel: STT on every caller fragment, confusions on the named fragment, tool faults on the author's own call
     -> gates (all current) + blocking semantic audit -> targeted repair (max 2)
     -> discovery locates what actually happened -> items derived only there
```

- **No inserted caller lines, no inserted tool calls.** The author writes every turn; code only transforms (STT, faults).
- **Planner:** one cheap request (same family as the author, not the judge's). Input: the plan's plant kinds, the situation,
  persona, circumstance, region. Output: the storyline JSON below. Code validates it (schema, every plant kind mapped, order
  feasible for the direction). An infeasible step is dropped before spend (P6), as today.
- **Author:** receives the storyline as private author context ("what goes wrong in this call, in order"), not as lines.
  The call is written around it from the first draft.

## 3. Storyline schema (`storyline/1`)

```json
{
  "version": "storyline/1",
  "plan_id": "P1301-004",
  "language": "ta-IN",
  "region": {"state": "TN", "city": "Madurai", "plate_prefix": "TN58"},
  "caller_tendencies": ["gives_arguments_unprompted", "bridge_words"],      // behaviour, never exact text
  "steps": [
    {"k": 1, "kind": "value_in_fragments", "slot": "booking_id", "fragments": 2, "sub_axis_hint": "A05.S02"},
    {"k": 2, "kind": "stt_confusion", "on": {"step": 1, "fragment": 2}, "confusion": "digit", "sub_axis_hint": "A04.S01"},
    {"k": 3, "kind": "tool_fault", "tool": "get_booking", "fault": "timeout_before_commit", "retry": true, "sub_axis_hint": "A04.S03"},
    {"k": 4, "kind": "barge_in", "during": "price_readback", "sub_axis_hint": "A06.S02"},
    {"k": 5, "kind": "silence", "seconds": 6, "sub_axis_hint": "A06.S01"},
    {"k": 6, "kind": "line_drop", "after": "offer", "ending": true}
  ],
  "ending": "line_drop"            // or agent_close | caller_close | transfer | callback_booked
}
```

Rules: 3–7 steps; steps are ordered but carry no turn numbers (the author places them); `on` references let code find the
fragment later; `sub_axis_hint` is planning only and never awards an item.

## 4. Turn representation (`turns/2`)

| Element | Representation |
|---|---|
| Caller turn | list of fragments: `{"said": "...", "pause_ms": 400}`; each fragment goes through the STT channel |
| Noise / partial word | `[noise]` token, `partial: "boo-"` inside a fragment; STT may drop or garble it |
| Barge-in | agent turn `text` plus `cut_at` (word index); code truncates the spoken agent text there and emits `barge_in` |
| Silence | caller fragment `mode: silent, seconds: n` -> `no_input` |
| Filler waits | agent turns around a tool call ("ek second", "still checking"), allowed and counted at production rate |
| Fillers / self-corrections | inside caller fragments ("matlab", "illa illa, 5 illa, 6"), at production rates (`production_rates.py`) |
| Line drop | an allowed ending: `ended_by: line_drop` after the named step |

**STT channel on every caller turn.** `recognised` is never authored. Code produces it for every fragment: script per turn (R4
mix), production misrecognition background rate, and the planned confusion on the fragment the storyline names. This removes
the Round B bypass bug class.

## 5. Plant kind -> storyline step

| Plant kind (sub-axis) | Storyline step / tendency | Applied by |
|---|---|---|
| stt_confusion digit / word_boundary / number_scale (A04.S01) | `stt_confusion` on a named fragment of a value step | code (channel) |
| ambiguous value (A04.S02) | `ambiguous_value` step: caller gives a value with two readings ("das-pandrah") | author writes it; channel unchanged |
| tool_fault: http_500, 4xx_reason, empty, partial, schema_mismatch, timeout (A04.S03) | `tool_fault` on the **author's own** call of that tool; `retry` optional | code (tool sandbox) |
| gives_key (A05.S02) | `value_in_fragments` or tendency `gives_key_early` | author |
| gives_arguments (A05.S03) | tendency `gives_arguments_unprompted` | author |
| temporal expression (A07.S03) | `temporal_request` step ("parso shaam", "next week Monday") | author; code checks the date maths |
| bridge word (A02.S01) | tendency `bridge_words` ("okay", "haan", "சரி") | author |
| language switch (A02.S03) | `language_switch` step at a named moment, or tendency | author |
| barge_in (A06.S02) | `barge_in` during a named agent act | author marks `cut_at`; code truncates |
| silence / no_input (A06.S01) | `silence` step | code emits `no_input` |
| line drop / noise | `line_drop` ending, `[noise]` fragments | code |
| negative control (`.NC`) | storyline with the trigger deliberately absent | planner + check |

Never exact caller lines. If the author does not realise a step, the step is simply absent: no item, no rejection (plant-drop/1).

## 6. Discovery (how items are located)

Items for **all** sub-axes come from discovery on the finished, accepted call, exactly as `designed_items.locate/derive` does
for code events today, extended to behaviour:

1. **Code events** (STT confusion applied, tool fault, `no_input`, `barge_in`, `line_drop`): located by event id. Deterministic.
2. **Caller behaviours** (gives_key, gives_arguments, temporal, ambiguous, bridge, switch): a detector per kind runs on the
   recognised text (regex/value matching against the world records; temporal parser; script/language detector). A behaviour
   counts only where the detector fires; the boundary is the first agent turn after it.
3. **Agreement:** the planner's hint and the detector must agree for the item to enter the provisional table; detector-only
   hits are kept as "found, unplanned" and audited on a sample. Items are derived twice and must be byte-identical (as today).
4. Negative controls: the detector must **not** fire anywhere in the call.

## 7. Expected items per call per sub-axis

From `group1-b2` accepted calls (296 items / 19 calls), with the storyline change assumed to raise realisation of the rare
kinds by putting them in a step instead of a line (assumption, to be measured in the 10-call test):

| Sub-axis | b2 items / accepted call | Expected with storyline |
|---|---|---|
| A01.S01 | 1.9 | 1.9 |
| A02.S01 | 1.3 | 1.3 |
| A02.S03 | 2.0 | 2.0 |
| A04.S01 | 1.0 | 1.0 |
| A04.S02 | 0.26 | 0.5 |
| A04.S03 | 1.3 | 1.3 |
| A05.S02 | 0.63 | 0.8 |
| A05.S03 | 1.8 | 1.8 |
| A05.S04 | 1.6 | 1.6 |
| A05.S05 | 1.8 | 1.8 |
| A06.S01 | 1.3 | 1.3 |
| A06.S02 | 0.42 | 0.7 |
| A07.S03 | 0.16 | 0.5 |
| **Total** | **15.6** | **~16.5** |

## 8. Cost per validated item

| Quantity | Value |
|---|---|
| Cost per attempt (b2 measured: $3.34 / 38, author + repairs + audit) | $0.088 |
| Planner request (estimate) | +$0.005 |
| Expected acceptance (assumption; Group 1 rescore 50%, target 70%) | 65% |
| Cost per accepted call | ~$0.143 (₹14) |
| Items per accepted call | ~16.5 |
| **Cost per item** | **~$0.009 (₹0.9)** |
| Cost per *validated* item (only validated-tier sub-axes count: ~5.1 items/call today) | ~$0.028 (₹2.8) |

## 9. Calls needed for coverage

Target (Call Spec amendment, headline rule): ≥ 30 items per sub-axis, with CIs grouped by call. A clustered CI of ±0.18
needs ≥ 30 distinct calls carrying the sub-axis; ±0.13 needs ~60. Calls needed = the larger of 30 / (items per call) and
30 / (share of calls carrying it):

| Sub-axis | Binding constraint | Accepted calls needed |
|---|---|---|
| Common (A01.S01, A02.S03, A05.S03–S05, A06.S01, A02.S01, A04.S01, A04.S03) | 30 distinct calls | 30 |
| A05.S02 | 30 calls carrying it, ~0.6 share | ~50 |
| A06.S02 | ~0.5 share | ~60 |
| A04.S02, A07.S03 | ~0.4 share when scheduled in ~half the plans | ~75 |

**Plan:** ~75 accepted calls (~115 attempts at 65%) cover every Group 1 sub-axis at ≥ 30 items and ≥ 30 calls.
Cost ≈ 115 × $0.093 ≈ **$10.7 (₹1,070)**, inside the v2 budget (₹10,000–15,000). Qualification still needs each
sub-axis's KAT or a judge-agreement check to pass; item volume alone does not qualify a sub-axis.

## 10. Diversity
Scenario, place, persona, names and plates come from the call language's own region (ta-IN: Tamil Nadu cities, TN plates;
hi-IN: UP/Delhi/MP etc.). No scenario is cloned across languages: a check rejects two calls in different languages sharing a
situation id and storyline step sequence.

## 11. Gates
All current gates stay (planted becomes "storyline realised" and is non-blocking under plant-drop/1), plus the blocking
per-call semantic audit (`audit-gate/1`). New code checks: storyline schema, `recognised` never authored, barge truncation at
`cut_at`, line drop only as the ending, filler/self-correction rates within production ±50% per batch.

## 12. Deferred
Realism-critic rewrite pass: not built. Tested later only if a blind A/B shows it helps.

## 13. Step 3 test (after approval)
10 calls, $1 cap: acceptance; blind AI preference vs 10 `group1-b2` calls (judge family different from the author's,
e.g. Gemini judging Claude-authored calls, order randomised); R1–R6; items found per sub-axis; calls published on the calls page.
