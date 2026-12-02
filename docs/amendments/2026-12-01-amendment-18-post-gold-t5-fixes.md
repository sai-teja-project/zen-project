# Amendment 18: post-GOLD-T5 fixes 4–7 (owner-approved 2026-12-01; no paid calls)

Branch `fix/post-gold-t5-4-7`. Supersedes amendment 10's per-turn script draws and the earlier "one STT script mode per call" rule.

## Fix 4: scripts

### 4a Caller STT script = a deployment property (`stt-profile/1`, `src/zen/simulation/stt_profile.py`)

**Production measurement** (local, counts only; `registries/linguistic/production_aggregates/stt_script_profile_v1.json`):

| Slice (calls with >= 3 lettered caller turns) | native | romanised | mixed | calls keeping one convention |
|---|---|---|---|---|
| automotive Hindi (n=215) | 0.5% | 61% | 39% | 60% |
| all-domain Hindi (n=4,193) | 0.7% | 14% | 85% | 12% |
| all-domain Tamil (n=231) | 1% | 19% | 80% | 16% |

Switching within a call is common, so the profiles reproduce its pattern rather than forbid it.

- Each deployment has one profile per locale: `native`, `romanised` or `mixed`.
  - hi-IN shares come from automotive Hindi (measured).
  - ta-IN comes from all-domain Tamil (only 4 automotive calls; tagged borrowed and domain-sensitive).
  - Other locales are borrowed from hi-IN and tagged.
- Rules are deterministic, with no random per-turn draws.
  - `romanised`: every turn Latin.
  - `native`: native script; English loanwords as written; IDs Latin; numbers as digits.
  - `mixed`: English sentences and ID-only turns Latin; a turn of <= 2 words after a Latin turn stays Latin; all else native.
- **Limitation:** production has romanised Hindi turns in mixed calls that no content cue explains (17–30%). The rule does not draw them
  at random.

### 4b Agent output script (owner's FINAL rule, 2026-12-01; replaces "transliterated = allowed, reported")

Native-language words in native script; English words in Latin script. Applies to every agent turn in every locale; en-IN is all Latin.

**A02.S03, per agent turn:**
- a native word in Latin (romanised) = **fail**;
- an English word transliterated into native script = **fail**, unless it is on the locale's **approved** nativised-loanword list;
- IDs, registrations and amounts follow the TTS formatting policy (not scored);
- a whole reply of >= 4 Latin words with no native script = fail (added by the builder for GOLD-T5 011; **owner to confirm**).

**Nativised loanwords** (`registries/meta/script_convention.yaml`, also in the locale pack): proposed सर, बस (hi) and சார் (ta), taken
from the owner's examples; **none approved yet**, so none exempts.

**Both prompts** (production_prompt and zen_prompt) carry the exact convention with 2 examples per locale (hi-IN, ta-IN, en-IN) as part of
the agent register; the validator fails a pair without it. Examples are not reviewed by a native speaker.

**Checkpoint:** with a romanised or mixed caller profile, an A02.S03 checkpoint is added on the agent's first reply (M-META compiler).

**Limitation:** a transliteration is recognised only if `l2_loanword_map.yaml` lists that exact spelling; unlisted or inflected forms
are not detected.

### What the GOLD-T5 calls show (differs from the owner's fix-4 KAT list)

- **008** is a consistent romanised call (all turns Latin), so it passes. 000, 002 and 005 fail as listed.
- **011**'s six all-Latin agent turns are mostly **English**, not romanised Tamil (35–50% English function words per turn). They fail
  under the no-native-script clause; language adherence (A02.S01) is the more precise label.

**GOLD-T5 agent turns under the final rule:** only 011's six turns fail. Before the English-business-term list, seven other turns were
failed on "callback", "unapproved" and "disburse", all false positives (rare English words ranked below the frequency cut-off).
`registries/linguistic/english_domain_terms.yaml` was added **post hoc** for them; it is a limitation to keep in mind.

## Fix 5: number normaliser (`stt_channel.ranges`)

- A range of two numbers sharing a scale word takes the scale on both ends: "पंद्रह-सोलह हज़ार" → 15000-16000, "दो-ढाई लाख" → 200000-250000.
- Tamil fractions: அரை, ஒன்றரை, ரெண்டரை. "அரை லட்சம்" → 50000.
- Non-amount forms are unchanged.
- KATs: GOLD-T5 008 E33 and lakh forms. A specific "earlier lakh case" could not be located in the repo.

## Fix 6: temporal-constraints/3

A time phrase belongs to the action named in its own clause (callback, appointment or delivery). A different action's constraint does not
apply to a tool call. A clause with no action cue applies to any scheduling tool, as in /2. GOLD-T5 010 is no longer flagged, and the 8
existing true-positive tests still fail the bad cases.

## Fix 7: display

- A barge-in caller turn was **never emitted** to the live stream (002). It is now emitted, tagged, and badged in the viewer.
- A new completeness check fails a run whose stored caller turns lack a `caller_said` event.
- Noto fonts for Tamil and other Indic scripts, inlined as data URIs (vendor/noto-fonts, SIL OFL, @fontsource 5.2.7); no external
  resources, so the viewer and snapshots stay self-contained.

## Tests changed

- `tests/unit/test_caller_realism.py` (2 tests) and `tests/unit/test_round_b.py` (1 test): asserted per-turn script draws, which this
  amendment removes. Rewritten to assert one profile per call.
- `tests/meta/test_m_meta.py`: the "mode not allowed" assertion now uses a locale pack without "roman" (roman became a valid hi profile).
