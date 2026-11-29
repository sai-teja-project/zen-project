# GOLD-T1b amendment 5 (owner, 2026-11-29): re-score (c), post-hoc fixes to the MEASUREMENT

These four fixes were made **after the results were seen**. They change how calls are measured, not the generation or the stored
records. Each fix has a test on an unedited copy of a stored call (tests/gate_kats/test_fp_c.py). LISTS.yaml is untouched.

1. **audit-context/1:** the blocking audit also receives the scenario's `## Workflow` and `## Business policies` sections,
   verbatim from the agent's deployer prompt. A fact stated there is known to the agent, so stating it is not unreturned_outcome or
   value_before_heard (P2001-007: "48 hours" is in the RSA policy). audit-gate/6.
2. **Identity scope:** identity_before_disclosure is checked only when that workflow or those policies require identity
   confirmation before disclosure (`requires_identity`). For example, the outbound P-REC policy in the RESCHEDULE scenario requires
   it, while the 005 and 007 scenarios do not. Where the item is not required, it is left out of the checklist and any such
   finding is dropped.
3. **blind-report-only/1:** the blind check is reported only. Losing a pairwise preference no longer rejects a call
   (`ZEN_BLIND_REJECTS=1` restores the old rule).
4. **promise/5:** an offer to call back ("Callback schedule करूँ या …?", "shall I schedule a callback?", Tamil -லாமா / -ட்டுமா,
   Hindi "कर दूँ?") is not a callback promise (P2001-008 E39). A real callback promise without the tool call still fails.

**Re-score (c)** (`scripts/gold_t1b_rescore.py --c --audit`, output RESCORE_C.json):
- Calls 000 and 001 stay rejected.
- The Opus blocking audit is re-run once, with the new context, for every call that reaches it. Nothing is generated and no stored
  record is edited.

**Probe:** only if count (c) is at least 6. Carbon is the strong candidate, with hydrogen as the fallback; flash-lite is the weak
candidate; Opus is the judge; at most $2.00; the $10.00 total cap is unchanged.
