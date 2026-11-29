# Frozen releases

Frozen sets are never regenerated or edited. Each later fix lives behind the `reproduce_v1x` switch or in new code paths.

| Release | Manifest | Engine | Label | Location |
|---|---|---|---|---|
| ZenVoice-Bench v1.2.1 | `MAN-0de8166f4a086b53` (307 items, 92 calls, 13 covered: v1.2 + A08.S02) | C+ engine (frozen) | **C+ engine, romanised-Latin STT convention (differs from script_policies default), Hindi, AI-checked** | `review/frozen/v1_2_1/` |
| ZenVoice-Bench v1.2 | `MAN-6dfc44fbe25ffcaa` (290 items, 86 calls, 70 source calls, 12 covered sub-axes) | C+ engine (frozen: reproduces v1.x only) | **C+ engine, romanised-Latin STT convention (differs from script_policies default), Hindi, AI-checked** | `review/frozen/v1_2/` |
| ZenVoice-Bench v1.1 | `MAN-ff76884a22f8b826` (245 items, 66 calls, 9 covered) | C+ engine | C+ engine, romanised-Latin STT convention, Hindi, AI-checked | manifest in `review/frozen/v1_1/` |
| ZenVoice-Bench v1 | see `review/frozen/v1/MANIFEST.json` | C+ engine | C+ engine, romanised-Latin STT convention, Hindi, AI-checked | manifest only |

Notes on the v1.2 label (2026-11-25):
- **STT convention.** The C+ deterministic channel delivers caller speech as romanised Latin text without punctuation
  (`stt_script_convention` of the C+ channel). That differs from `registries/linguistic/script_policies.yaml`, whose
  default is native script for vernacular words, Latin for English words, the records' form for brands and ids, and
  digits for numbers. All new data (zen CLI pipeline, profile zen-2) uses the script_policies default.
- **AI-checked.** Judges were checked against a second AI rater (Sonnet) only. No human or native-speaker validation;
  the native-speaker review sheet (60 items) is `review/frozen/v1_2/REVIEW_SHEET.csv`.
- The manifest's own `scope` field says "Hindi automotive, text channel, synthetic STT, AI-checked; native-speaker
  audit pending"; this file adds the STT-convention qualifier without editing the frozen manifest.

v1.2.1 (2026-11-25, step 0.3 of the reset): the 5 A08.S02 branches left mid-qualification when the owner stopped the
v1.2 batch were qualified with the same fixed pipeline for $0.50 (cap $1.50; total spend $75.71 of $80). A08.S02 reached
coverage-rule/2 (13 items, 13 source calls, 5 personas, 5 regions; 5 natural, 8 scripted), so a v1.2.1 manifest was
written. v1.2 itself is unchanged. A09.S01 did not reach the rule (8 items, 6 calls).
