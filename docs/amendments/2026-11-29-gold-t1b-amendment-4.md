# GOLD-T1b amendment 4 (owner, 2026-11-29): FINAL — implements the approved criteria (no criteria change)

1. **s2-batch/1 implements the approved GOLD-T1 criteria; it does not change them.** Under those criteria, agent turn length (S2)
   and the question-ending rate are batch-level metrics only. In v3 GOLD runs the end-of-call S2 rule (turn > 30 words) still ran as
   a per-call kill through the validator (`realism_agent_turn_length`), and rejected 4 of the 6 resumed calls. It is now recorded as a
   warning when `ZEN_V3_GOLD=1` (`validators.check_realism`). The question rate was already not a per-call gate in GOLD
   (`rate_issues` is off there). Both stay batch metrics, judged over the spotless calls against the reference p90 (38 words) and the
   0.35 limit. v2 runs are unchanged. Test: tests/gate_kats/test_fp_final.py.
2. **Call 005 gate false positives** (KAT on an unedited trace copy; LISTS.yaml untouched):
   - hour-words/3: romanised Tamil hour words ("aaru manikku" = six o'clock) ground a clock time, as the Hindi ones already did.
   - tool-args-dialogue/5: a handover summary's "upset" is grounded when the caller voiced a complaint.
3. **Code re-score** (`scripts/gold_t1b_rescore.py`, output RESCORE_FINAL.json):
   - Stored call records are not edited.
   - Calls 000 and 001 stay rejected as generated.
   - Calls that never reached the blocking audit, because S2 or a gate false positive rejected them first, are audited once by the
     same blocking auditor (Opus 5.5) on the stored call. This is the audit step of the approved criteria, not generation.
4. **Completion:** calls 008–011 are resumed from the saved plans with the same models and gates. Call 008 is generated afresh. Its
   interrupted attempt (owner stop, 17:16) wrote no call record; its requests stay in the ledger. Then come the Opus blind check on
   the spotless calls and the probe under the existing rule. Cap $10.00 all-in.
