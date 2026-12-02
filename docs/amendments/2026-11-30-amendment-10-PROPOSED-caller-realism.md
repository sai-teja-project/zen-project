> **APPROVED by the owner, 2026-11-30.** Applied in docs/GOLD_T3.md. GOLD-T3 runs with ZEN_CALLER_REALISM=1. GOLD-T3 has not started; it waits for the proxy fix.

# Amendment 10 (PROPOSED, not applied; for the owner's decision): caller realism from REF-2

**Status:**
- Implemented **behind a flag that is off**: `ZEN_CALLER_REALISM=1` (`src/zen/simulation/caller_realism.py`, caller-realism/1).
  With the flag unset, generation is byte-for-byte unchanged (tested).
  The gate-suite hash still changes, because `author_mode.py` is one of its hashed files. GOLD-T3's manifest will therefore not
  carry GOLD-T2's gate_suite_version, which had already changed with amendment 8.
- Generator side only: the agent prompt, gates, tightener and audit are untouched.
- GOLD-T3 does not use it unless you adopt it.

**Why:** REF-2 shows the largest realism gaps are on the caller side, measured on GOLD-T2 (Opus caller):

| | GOLD-T2 | Production |
|---|---|---|
| Hindi caller median words | 19 | 5 (CI 4–6; hi/automotive, 101 good calls) |
| Tamil caller median words | 13 | 4 (report-only) |
| Hindi STT output | 100% romanised | 77.5% romanised (CI 71–84%), 18.4% native (CI 13–24%), 4.1% mixed |

## Change 1: caller turn length (caller guidance and beat style)
- Each caller turn gets a **length band**, drawn (seeded by plan and turn) from the REF-2 good-call distribution of caller words per
  turn. Source: `production_aggregates/caller_realism_v2.json`, counts only.
- The band reaches the caller as a turn note: "LENGTH THIS TURN: about 6-10 words", or for 1–2 words, "one or two words only: a
  backchannel or fragment (for example 'haan ji', 'achha', 'ok')".
- The caller system prompt gets one style paragraph: real callers mostly speak in fragments; answer what was asked; let the agent lead.
- The beat cue ("bring it up when it fits") is unchanged. Every turn draws from the full distribution: the first rehearsal excluded
  fragments while a concern was pending, and that removed almost all of them, because a concern is pending on nearly every GOLD turn.
- The plan is logged per turn in `side.caller_length_plan`.

| Caller words per turn | 1–2 | 3–5 | 6–10 | 11–20 | 21–40 | 41+ |
|---|---|---|---|---|---|---|
| Hindi, hi/automotive (101 good calls, 1,071 turns) | 0.335 | 0.189 | 0.249 | 0.111 | 0.103 | 0.013 |
| Tamil, ta/real_estate (32 good calls, 336 turns; generation style only, criteria report-only) | 0.393 | 0.223 | 0.238 | 0.042 | 0.048 | 0.057 |

## Change 2: Hindi STT script (STT channel)
- Production script is a property of the **deployment's ASR**, not of each turn:
  - 55 of 101 good Hindi automotive calls are 100% romanised;
  - the other 46 average 53% romanised, 38% native and 9% mixed per turn.
- So the channel draws a **per-call recogniser mode**, seeded by plan:
  - an all-Latin call with probability 0.545;
  - otherwise each turn's script is drawn from 53 / 38 / 9.
- The turn-weighted result is about 78% romanised, with the rest native or mixed, and each call is internally consistent.
- **Tamil is unchanged** (owner: Hindi only). Tamil STT stays at the stt-production-formats/1 mix (72% Latin), which is above REF-2's
  Tamil real-estate 52% (report-only). That would be a separate decision.
- The older aggregate `stt_production_formats.yaml` (Hindi 99.4% Latin) came from one source (auto_sample), all of whose deployments
  output romanised text. REF-2 includes automotive deployments with Devanagari ASR. Both numbers are real; REF-2 is the wider slice.

## Dress rehearsal (free: mock models only; no API call, no ledger written)
- Command: `scripts/amendment10_rehearsal.py ~/zen_experiments/gold-t2/plans.json ~/zen_experiments/a10-rehearsal` (12 GOLD-T2 plans,
  flag off, then on).
- Output: `~/zen_experiments/a10-rehearsal/REHEARSAL.json`.
- **The mock caller follows the length note exactly**, so the rehearsal measures the plan and the STT channel, not whether Opus
  follows the note.
- For the rehearsal, the mock agent speaks Tamil in Tamil calls (mock only). Before that, Tamil mock calls stopped at the first turn on
  the language gate.

| Hindi (6 calls) | Production hi/automotive | Flag off | **Flag on** |
|---|---|---|---|
| Caller turns measured | 1,071 | 27 | 33 |
| Caller median words | 5 (CI 4–6) | 3 | **6** (inside, at the edge) |
| Caller p90 words | 24 | 4 | 21 |
| Turns of 1–2 words | 0.335 | 0.148 | 0.303 |
| 3–5 / 6–10 / 11–20 / 21–40 | 0.189 / 0.249 / 0.111 / 0.103 | 0.852 / 0 / 0 / 0 | 0.121 / 0.242 / 0.182 / 0.152 |
| STT romanised | 0.775 (0.708–0.840) | 1.000 | **0.758** (inside) |
| STT native | 0.184 (0.128–0.244) | 0.000 | **0.212** (inside) |
| STT mixed | 0.041 (0.025–0.057) | 0.000 | 0.030 |
| Per-call romanised share | 55% of calls all-Latin | all 1.0 | 1.0, 1.0, 1.0, 1.0, 0.5, 0.0 |

| Tamil (6 calls; report-only) | Production ta/real_estate | Flag on |
|---|---|---|
| Caller median words | 4 (CI 3–4) | **4** |
| Turns of 1–2 / 3–5 / 6–10 words | 0.393 / 0.223 / 0.238 | 0.419 / 0.290 / 0.161 |
| STT romanised (unchanged by design) | 0.524 (0.442–0.595) | 0.774 |

There is no Tamil flag-off baseline in the mock: the Hindi-speaking mock agent stops Tamil calls at turn 0. The real Tamil baseline is
GOLD-T2's: caller median 13.

**Reading:**
- With the flag on, the planned bands and the channel produce distributions inside the REF-2 ranges, as far as 6 calls (about 30 turns
  per language) can show.
- **Not shown:** whether the real caller model keeps to the bands. GOLD-T2's Opus caller wrote 19-word turns without any length note.
  Only a paid run can measure compliance, and only on the caller side.

## Risks (for the decision)
- **Beats and plants:** shorter caller turns give fewer chances to raise a concern. Concerns land on the longer turns, and the GOLD
  early-close gate keeps the call open while a beat is pending, so calls may get longer in turns. The batch would report beat
  realisation and call length.
- **Caller gates:** caller drift and identity checks are unaffected by length. A 1–2-word turn can still carry a number or an ID.
- **The STT gate:** native-script Hindi turns now reach stt_number_words. The channel's digit rule applies before the script change,
  so digits stay digits.
- **Cost:** shorter caller turns slightly cut caller output tokens. Calls may have more turns.
- **Principle:** these are ranges, not targets. The bands are guidance, and nothing rejects a caller turn for its length.

## If adopted
- GOLD-T3 runs with `ZEN_CALLER_REALISM=1`. caller-realism/1 and `caller_realism_v2.json` are frozen and recorded in the run manifest.
- The GOLD-T3 report adds caller length and STT script against REF-2: Hindi pass/fail-eligible if you make it a criterion; Tamil
  report-only.
