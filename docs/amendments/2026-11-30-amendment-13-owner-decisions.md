# Amendment 13 (2026-11-30, owner decisions): tenure options, REF-2 without metadata turns, [noise] as an STT gap

## (a) Unrequested tenure (tenure-option/1)
**Decision (owner):** the agent may propose a tenure the caller did not ask for only when it states the tenure explicitly and offers it as
an option for a budget the caller stated. Otherwise it is an error.

**Code:**
- `validators.tenure_option_ok`: the end-of-call tool-argument check, for tenure / months / term keys.
- `v3_turn_gates.unreturned_issues`: the per-turn check.
- A **budget** is a limit expression within about 30 characters of an amount of at least 1,000. Examples: "25,000-kkulla thaan mudiyum",
  "EMI 25000 se oopr nahin", "my limit is around …", "under", "तक".
  - An amount next to "monthly / EMI" alone is not a budget: "2,17,000 podalaam. maasam evlo varum?" asks the EMI for a down payment.
- **Stated** means the agent's next turn names the tenure in months, or the same number in years, including lists ("72 or 84 months",
  "7 साल").

**KATs** (`tests/gate_kats/test_amendment13.py`, from stored traces):

| Case | Before | After |
|---|---|---|
| GOLD-T2 000 E33 (84 months; the caller said "under 25,000"; the agent said "84 மாச tenure … 24,210") | rejected | allowed |
| GOLD-T3 008 E27 (72 months; "EMI 25000 se oopr nahin"; the agent said "72 months के लिए … 24,275") | rejected | allowed |
| GOLD-T3 000 a9 / a10 ("check the EMI for 84 months?", "72 அல்லது 84 months") | flagged | allowed |
| True positive: GOLD-T2 000 with the budget turn removed (a slice) | rejected | **still rejected** |
| True positive: tenure never stated to the caller | - | rejected |

**Labels changed:**
- In validation 1, the two "real-error controls" (GOLD-T2 000 E33, GOLD-T3 008 E27) are **false positives under this policy**.
- Validation 1's majority votes on them (REAL_ERROR, 3–0 and 2–1) were made without the policy. Under the new labels they count as
  disagreements; validation 1 is 21 of 23 under the new policy.
- Validation 2 gives the adjudicator the policy and includes both as false positives (FP-05, FP-15).

**GOLD-T2 and GOLD-T3 stored results are unchanged.** As re-scores:
- GOLD-T2 000 would be cleared of its tool-argument rejection. It never reached the audit, so it is gate-clean and unaudited.
- GOLD-T3 008 likewise: gate-clean, unaudited.

## (b) REF-2 without logged metadata turns (ref2/2)
**Change:** `~/zen_private_prod/ref2/build_pool.py` drops caller "turns" that are logged metadata blocks (`<user_number>`, `<did_No>`,
`<call_id>`, `<user_time>` …).
- REF-2 is rebuilt as **ref2/2** (`ref2_*_v2.json`), with the same rules, sampling and seed.
- `caller_realism_v2.json` is re-derived by `scripts/caller_realism_aggregate.py` (caller-realism-aggregate/2).

**Effect on the good-call sets:** with the metadata turn gone, 6 Hindi automotive calls fall below rule R1's minimum of 4 caller turns.
The rules are unchanged; the data is cleaner.

| | Hindi automotive: ref2/1 → ref2/2 | Tamil real estate (report-only): ref2/1 → ref2/2 |
|---|---|---|
| Good calls | 101 → **95** | 32 → 32 |
| Caller turns | 1,071 → 1,030 | 336 → 304 |
| Caller words median / p90 | 5 / 24 → **4 / 17** | 4 / 21 → **3 / 9** |
| Caller words by band: 1–2 / 3–5 / 6–10 / 11–20 / 21–40 / 41+ | .335 / .189 / .249 / .111 / .103 / .013 → **.355 / .204 / .269 / .115 / .050 / .007** | .393 / .223 / .238 / .042 / .048 / .057 → **.434 / .247 / .263 / .046 / .010 / .000** |
| STT script, turn-weighted: Latin / native / mixed | .775 / .184 / .041 → **.738 / .217 / .045** | .524 / .354 / .122 → **.474 / .391 / .135** |
| Hindi per-call mode: all-Latin calls; mixed-call mix (Latin / native / mixed) | .545; .531 / .383 / .086 → **.495; .459 / .449 / .092** | - |
| Question-ending rate | 0.596 (0.555–0.639) → 0.577 (0.534–0.623) | 0.242 → 0.242 |
| Agent words p90 | 46 (42–49) → **43 (37–47)** | 28 → 28 |
| Agent words median | 19 → 19 | 13 → 13 |
| Unprompted offers | 0.004 → 0.003 | 0.003 → 0.003 |
| Check-in | 0.035 → 0.036 | 0.006 → 0.006 |

**Consequences:**
- Amendment 10's bands now come from ref2/2. The long caller bands shrink: Hindi 21–40 drops from .103 to .050, and the Tamil 41+ band,
  which was only metadata, is gone.
- GOLD-T3's frozen criteria were computed on ref2/1 and its verdicts stand. A future run on ref2/2 would use the Hindi agent-p90 limit
  **47** (was 49) and the question-rate range **0.534–0.623**.
- GOLD-T3's Hindi caller median (7) is further above the new range (4, CI 4–5).

## (c) [noise] becomes an STT gap (stt-noise-gap/1)
**Change:** in the STT channel (`stt_channel.noise_gap`, applied in v3 `Channel.realise`), the noise beat's `[noise]` marker and any
hyphen-cut word are **dropped** from what the agent receives.
- The caller's own words (`customer_speech.reference_text`) keep the marker as the plant's evidence.
- The noise beat's verification (the caller turn happened) is unaffected.
- **KAT:** the stored GOLD-T3 caller turns containing `[noise]` (001, 011) come out with no marker and non-empty text. A hyphen inside a
  word ("SX-kku") is not a cut.

## Tests
- `tests/gate_kats/test_amendment13.py`: 5 KATs.
- The existing gate KATs, the must_reject / must_accept bank and the byte-identity mock test pass. `LISTS.yaml` is untouched.
