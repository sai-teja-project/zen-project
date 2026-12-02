# Amendment 11 (2026-11-30, owner): caller fixes from the GOLD-T3 review

No model calls. Generator-side and caller-side only: the agent prompt and every agent gate are unchanged. KATs come from the stored
GOLD-T3 traces (`tests/gate_kats/test_fp_t3.py`, 7 tests; fixtures are unedited copies of the call records plus P2001-002's raw caller
output from the live recording). `LISTS.yaml` is untouched, and the existing gate KATs pass.

## Changes
| # | Fix (version) | GOLD-T3 evidence | Change | True positives kept |
|---|---|---|---|---|
| 1 | **Caller parsing** (caller-parse/2) | 002: Opus returned `<answer>नहीं, बस। <hangup/></answer>`; the tags went through STT to the agent | `Caller.say` strips every XML-like tag except `<hangup/>` and keeps the words inside | The recorded output becomes "नहीं, बस। <hangup/>" |
| 2 | **Markup gate** (markup-gate/2) | 002 E43 and its STT turn | End of call: any tag other than `<hangup/>` / `<end_call/>` in caller speech, STT text or agent speech is `participant_markup_in_speech`. Per turn (GOLD): a caller turn with such a tag is regenerated (gate `markup`) | `<thinking>` and `<answer>` are flagged; `<hangup/>` and `<end_call/>` are not |
| 3 | **Address matcher** (address-gate/2) | **006 E21 was a gate false positive** (see "Correction"): "सर" matched inside "तीसरी" ("third") | Native titles must be whole words. Python's `\b` does not hold inside Devanagari or Tamil words, so script-aware lookarounds replace it | "सर, बताइए" and "சார், சொல்லுங்க" to a female agent and "ok madam" to a male agent are still flagged; "तीसरी" and "सरकारी" are not |
| 4 | **Per-turn gender agreement** (caller-checks/1 `address`) | (006, as proposed) | The caller turn is checked against the agent persona's gender (the "AGENT PERSONA" line) and regenerated on a mismatch, instead of the whole call being rejected at the end. A slip corrected in the same turn ("மேடம்... இல்ல, சார்") passes | as row 3 |
| 5 | **Per-turn repeat of an answered question** (caller-checks/1 `repeat_answered`) | 011 E42: "இப்போ renew பண்ணா இன்னைக்கு tow free ஆகுமா?" repeats the turn-8 question that the agent answered at turn 9 (the audit's S3 finding) | A caller question is a repeat when it shares at least 3 content words, Jaccard ≥ 0.45, with an earlier caller question, honorifics excluded, and the agent's next turn after that question contained a statement of 4 or more words. A re-ask with a new value (a changed amount, date or ID) is a new question | GOLD-T2 000 E26 (the same question with a new down payment) is not flagged; neither is the first time the question was asked |

**Replay over every stored caller turn** (GOLD-T3 113, GOLD-T2 90, GOLD-T1b 103) with the new checks: exactly 2 flags, 002 E43
(markup) and 011 E42 (repeat), and nothing else. The spotless GOLD-T3 calls trigger none.

## Correction to the GOLD-T3 report (006)
- GOLD-T3 006 was attributed to the caller ("addressed the female agent with the other gender's form").
- **That was wrong:** address-gate/1 matched "सर" inside "तीसरी" ("third"). The caller spoke about itself in the masculine ("आ चुका हूँ"), which is not addressing the agent.
- **006 is a gate false positive.** GOLD-T3 sources become:
  - 4 gate false positives: 002, 003, 005 (likely), 006;
  - 2 agent: 007, 008;
  - 1 caller: 011.

## [noise]: options (no change yet)
The noise beat tells the caller to write `[noise]` where words are lost, and the STT channel passes it through literally (GOLD-T3: 001,
006, 007). Production caller transcripts (hi and ta service domains, 43,744 caller turns; counts only) never contain a noise marker:
- square-bracket tokens are 1.4%, almost all `[voice]`, a channel label;
- ellipses are 0.1%; hyphen-cut words effectively 0.

So real ASR shows noise as missing or wrong words, not as a token.

| Option | What the agent receives | For | Against |
|---|---|---|---|
| A. Keep `[noise]` | the literal token | no change | no real ASR outputs it; the agent can treat it as an explicit signal, which makes the plant easier than real noise |
| **B. STT gap (recommended)** | the turn with the lost words removed (nothing in their place) | matches production; tests whether the agent notices missing information | a gap can be invisible when the remainder reads fluently; the plant verifier needs the clean text (kept in `customer_speech.reference_text`) |
| C. Garbled token | a plausible wrong word in place of the lost span (from stt_confusions_v2, or a short syllable string) | matches ASR substitutions | it may plant a wrong value (a number), which is a different plant (stt_confusion) |
| D. B or C by a seeded draw | either | variety | two behaviours to verify |

## Found during this work (not changed; for decision)
**REF-2 data issue: metadata blocks counted as caller turns.**
- About 10% of production hi/ta caller turns (4,400 of 43,744) are logged metadata blocks (`<user_number>`, `<did_No>`, `<call_id>`,
  `<user_time>` …), not speech. Every good call has one.
- REF-2 counted them as caller turns:

  | | Caller median | Caller p90 | Turns > 40 words |
  |---|---|---|---|
  | hi/automotive, as computed | 5 | 24 | 1.3% |
  | hi/automotive, without them | 4 | 17 | 0.9% |
  | ta/real_estate, as computed | 4 | 21 | 5.7% |
  | ta/real_estate, without them | 3 | 9 | 0% |

- Amendment 10's Tamil 41+ band comes entirely from them, and the STT script shares include them.
- **Proposed fix:** exclude turns carrying these tags in `ref2_metrics.features` and `build_pool`, rebuild REF-2 (ref2/2), and re-derive
  `caller_realism_v2.json`. This is a separate decision because it changes approved references.
