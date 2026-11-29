# GOLD-T1b amendment 3 (owner, 2026-11-29): diagnose, then resume

Owner-approved changes after GOLD-T1b stopped on the cost projection after 2 calls (P2001-000, P2001-001):

1. **DeepSeek integrity hold.** The proxy served Gemini for both DeepSeek aliases (from 14:17). No DeepSeek alias in any role until
   the model check verifies a real DeepSeek endpoint (hygiene integrity hold).
2. **Gate fixes from the diagnosis** (each with a KAT on unedited attempt copies, tests/gate_kats/test_fp_diag.py; LISTS.yaml untouched):
   - promise/4: a permission-seeking offer ("quotation அனுப்பட்டுமா?" = "shall I send?") is not a send promise (P2001-000).
   - caller-drift/2: a wrong id the caller corrects in the same turn on the storyline's self_correction beat is not drift; ids on
     planted stt_confusion / ambiguous_value turns are exempt (P2001-001).
3. **Retry accounting (retry-count/2).** The per-turn limit was and stays 3 retries (1 attempt + 3 retries). `retries_by_gate` now
   counts only retries; `gate_failures_by_gate` counts failed attempts; `max_retries_per_turn` is recorded.
4. **Projection (projection/2).** Per-call cost from this run's calls only; projected total = all-in spend + per-call × remaining
   calls + reserve (Opus-only blind check, Opus-judged probe, Opus audits of completing calls).
5. **Resume** from call 002, same run, same saved plans (`plans.json`); calls 000 and 001 are kept as generated (rejected under the
   earlier gates; not regenerated, not re-scored by hand).
6. **Cap $10.00 total**, all spend included (both attempts, all canaries, generation, audits, blind check, probe).
7. **Limitations recorded:** Opus 5.5 is the only auditor and judge (single-family auditing). Both probe candidates (gemini-4-carbon,
   gemini-3.5-flash-lite) are in the same family as the agent author (gemini-4-neon). Carbon is used only if it passes the model
   check at probe time.
