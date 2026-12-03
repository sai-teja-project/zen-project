# Item 1: how much of the over-asking gap is plant-induced? (offline, ₹0, counts only)

Script `scripts/plant_confound.py` → `RESULT.json`. Data: all stored GOLD-T4, GOLD-T5 and equiv-b2 (Control and (b2)) calls: 44 calls, 498 agent turns (hi 230, ta 268). Rates are per agent turn. REF-2 band = hi/automotive 95% CI (n=95 calls); Tamil has no pass/fail band (report-only slice), so hi-only is the comparable row.

Windows: an agent turn is "in a plant window" when it is one of the next W agent turns (W = 2 here; 1 and 3 in RESULT.json) after a caller turn that realised a plant or call-event beat (stt_confusion, tool_fault, barge_in, silence, temporal_request, ambiguous_value, bridge_word, gives_key_early, gives_arguments, language_switch; generic style beats are not plants). Plus, in calls whose caller carries OD-A03.S05, handover offers (transfer/connect/callback).

| hi only (22 calls) | consent | back-to-back consent | unprompted offers | check-in |
|---|---|---|---|---|
| REF-2 hi/automotive (95% CI) | 0.019–0.040 | 0–0.007 | 0–0.007 | 0.025–0.048 |
| (a) all turns (230) | 0.213 | 0.057 | 0.078 | 0.078 |
| (b) excluding plant windows, W=2 (154) | 0.143 | 0.045 | 0.045 | 0.084 |
| naturalistic-only | **no such calls** | | | |
| plant-induced share of the gap above the band's upper edge | 40% (0.070 of 0.173) | 24% (0.012 of 0.050) | 46% (0.033 of 0.071) | n/a (rises) |

| hi + ta pooled (44 calls) | consent | back-to-back | unprompted offers | check-in |
|---|---|---|---|---|
| all turns (498) | 0.219 | 0.064 | 0.096 | 0.098 |
| excluding windows W=2 (362) | 0.196 | 0.064 | 0.091 | 0.116 |

Sensitivity (hi only, consent): W=1 0.178, W=2 0.143, W=3 0.162 (W=3 removes most turns of a short call, so the ratio is noisy).

**Findings**
1. **No naturalistic-only calls exist** in the stored data: GOLD plans carry exactly one plant per call, so (b) cannot be measured. A naturalistic arm needs new calls (a plant-free plan set).
2. **Plant windows explain part of the gap, not most of it.** In hi, removing the windows lowers consent from 0.213 to 0.143 and unprompted offers from 0.078 to 0.045, about 40% and 46% of the excess over the band; back-to-back about 24%. After exclusion every rate is still 3–6× above the band's upper edge (consent 0.143 vs 0.040; offers 0.045 vs 0.007). Pooled with Tamil the effect is smaller (consent 0.219 → 0.196).
3. Check-in goes up when windows are excluded (0.078 → 0.084 hi; 0.098 → 0.116 pooled): plants do not drive check-ins.
4. **Caveats.** (i) Removing the two turns after a plant also removes ordinary turns (a selection effect), so the plant share is an estimate, not a clean attribution. (ii) The caller turn that raises an intention (OD-A03.S05 handover, OD-A08.S01 off-topic) is **not recorded** in stored calls: the OD-A03 handling is a call-level upper bound and OD-A08 is not excluded at all. Fix: record the caller turn that realises each intention (an event in the call, no generation change). (iii) Beats verified over the whole call (non-numeric `turn`) cannot be located and are not excluded. (iv) n=22 hi calls.
5. Conclusion for the over-asking fix: the plants are a contributor (about a third to a half of hi excess), so a gate or prompt that ignores them will look weaker on plant calls; but the base behaviour (consent and offers well above the band in ordinary turns) is the main gap, which supports the consent gate and the earlier finding that (b2)'s prompt text did not move it.
