# Incident 4: classification of production overlaps (counts only; per-string table is private)

Method (`scripts/privacy_ngram_classify.py`): every maximal run of at least 6 consecutive words shared between prompt-feeding text and production calls is one "overlap". Frequency = number of distinct production calls (8,221 calls from the primary call files, deduplicated by call_id) containing it. Class: **generic** = no digit, no capitalised name-like word, no gazetteer name (299 names from the domain registries), no word seen in 3 or fewer calls, and frequency at least 5. Everything else is **identifying** (conservative: low frequency alone is enough). Heuristic; the owner reviews the generic list.
Per-string table (hash id, class, frequency, reasons, source file; no text): `~/zen_private_prod/privacy_review/INCIDENT4_CLASSIFICATION.json` (mode 600).

## Counts
- Distinct overlaps over the annotator corpus, skills, mined patterns and the other 74 flagged files: 11,533. **Generic 936, identifying 10,597.**
- Frequency buckets (generic / identifying): 1-2 calls: 0 / 9,524; 3-4: 0 / 974; 5-19: 818 / 59; 20+: 118 / 40.
- Why identifying (a span can have several reasons): low frequency 10,498; rare word 1,347; gazetteer name 417; digit 83; capitalised word 46.
- By source: raw annotator register 8,540 overlaps (647 generic / 7,893 identifying); sanitised corpus 2,596 (222 / 2,374); skills files 6 languages 250 (50 / 200 approx: ml 23/77, ta 9/40, kn 6/30, mr 0/24, te 7/17, hi 5/9); mined_patterns 14 / 71.
- Entries affected: sanitised corpus 6,659 of 21,992 entries (30%) contain an identifying overlap, 1,184 generic only, 14,149 clean. Raw register 11,925 of 15,320 (78%).
- The 4 screen strings: 3 generic (frequency 277, 299, 299 calls), 1 flagged identifying only by a gazetteer word (225 calls; likely a brand or place word inside a stock phrase; needs the owner's eye).

## Reading
Overlap is by construction: the annotator corpus is made of production agent turns and their corrections, so most overlaps are low-frequency verbatim production sentences. That is exactly what the guard exists to keep out of prompts; the sanitised corpus still carries them into prompts today.

## Not done yet (waiting for the owner)
- Removal of identifying overlaps (would drop 6,659 sanitised entries, 30%, change the manifest hash and the approved resource, and touch the tracked skills files and their git history), and purge of affected outputs. Needs the go because of the size and because stored runs used these prompts.
- The reviewed allowlist (generic spans) in ~/zen_private_prod: proposed entries are in the private table; nothing is allowlisted and the guard skips nothing yet.
