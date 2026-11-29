# Pilot amendments (changes after FREEZE_v1; configs and prompts never changed)
1. 2026-11-18, after batch 1 ingest — infrastructure: configs.jsonl had been made read-only to freeze it; the pipeline
   opens it for writing, so ingest failed. Write permission restored; freeze now verified by sha256 (unchanged: OK).
2. 2026-11-18, after batch 1 validation — CHECKER fix (stt_diff v+1): '19-ന്' → '10 ന്' (a real numeric recognition
   error the author declared as needs_clarification) was classified as number formatting because of the clitic. Rule
   added: different digit values on both sides = number_substitution (recognition). Regression test added. Effect:
   TR-f5d75e385351 A04.S01.V07 realised; corpus-wide realised targets 5 → 8 (re-run of TARGET_REALISATION).
