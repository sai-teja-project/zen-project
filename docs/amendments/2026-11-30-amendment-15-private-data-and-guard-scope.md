# Amendment 15: where private non-production data lives, the privacy guard's scope, and the colloquial clean-up (2026-11-30)

**Status:** recorded at the owner's request. **Revised the same day:** the first version said the colloquial register was not
production-derived, and the owner's decision (b) check showed that is wrong for its agent side. Corrected below.

## 1. The guard's scope is unchanged
The privacy guard (prod-index/1, privacy-guard/2) indexes every file under `~/zen_private_prod`, except `keys/` and the synthetic
integrity fixtures.

Test-env/1 added `~/zen_private_data/repo_local` (mode 700/600) for private data that the guard does not index:
- the owner's workbooks (`Zen eval axes.xlsx`, `Zen_Automotive_Metadata_v2_REVISED.zip`, `metadata_proposals/`);
- the sandbox signing key;
- the two colloquial registers.

**None of these were ever indexed.** Before test-env/1 they were plain gitignored files in the repo. Incident #3 moved 25 other
files into `~/zen_private_prod/repo_local`: the 9 numbers-only references, `convozen_prod_sample` and 15 integrity fixtures.

## 2. What the colloquial registers are (corrected)
**How the counts reconcile:**

| Step | Count |
|---|---|
| Raw register rows | 15,326 |
| Rows not split | 9,830 |
| Multi-phrase rows split into aligned pairs | 5,496 rows → 17,751 pairs |
| Candidates (9,830 + 17,751) | 27,581 |
| Excluded by `valid_example` (5,536 structural, 32 identifier-like, 16 script) | 5,584 |
| **Cleaned entries** | **21,997** |

**Origin:**
- Native annotators corrected formal agent sentences from calls in 9 service domains.
- The prod-index check (counts only) shows that **309 of the 15,326 raw entries contain a string that also occurs in a production
  call record.** By field:
  - `agent_sentence` 284;
  - `meaning` 22;
  - `code_mixed` 5;
  - `formal_phrase` 1.
- 103 of the matching strings are 10 or more words long, and 257 occur in fewer than 5 production records.
- **So the agent sentences the annotators worked from were, at least in part, production agent sentences.** The register is not
  purely role-play.
- The annotators' own corrections (`colloquial`, `code_mixed`) overlap production in only 5 entries.

## 3. What can reach a model, and the clean-up (owner decision (b))
| Path | Fields sent to a model |
|---|---|
| V3 / GOLD colloquial guidance (`guidance.py`) | cleaned entries only: `formal_phrase`, `colloquial`, `code_mixed`, reason category |
| Legacy generator register examples (`generator.py`, `ZEN_REGISTER_EXAMPLES`) | raw entries: `formal_phrase`, `colloquial`, `code_mixed`, `reason_category`, `source_domain` |
| `agent_sentence`, `meaning`, `source_*`, `validation` | not sent as such (only the local `zen colloquial` search reads `meaning`) |

**Correction (owner guardrail 7, 2026-11-30):** "production-derived text is never sent" is **not accurate**.
- `formal_phrase` is cut from the agent sentence, which is partly production. It **is sent**, in both the V3 guidance and the
  legacy register examples.
- The privacy guard (prod-index/1) only recognises production strings of **24 characters or more**. A shorter production-derived
  phrase can reach a model unguarded.
- After the deletions in §3, no sent field contains an indexed production string of 24 characters or more. Shorter overlaps are
  neither measured nor guarded.
- The owner has waived the privacy concern for this, and nothing else changes.

**Deleted on 2026-11-30.** Backups are in `~/zen_private_data/backup/2026-11-30_amendment15/` (mode 600).
- **Cleaned file:** the **5** entries whose sent fields contain a production string, `COL-dd5ea5018a-p8`, `COL-b3fa36f28d`,
  `COL-73d44657f5`, `COL-dfee26327d` and `COL-59b2c09282`. 21,997 → **21,992**. The manifest records the removal, the new sha256
  and the entry count.
- **Raw register:** the **6** rows whose sent fields contain a production string: the 5 parents above plus `COL-28bfdc873b`,
  which the cleaning filter already excluded. 15,326 → **15,320**.
  - Rebuilding the cleaned file from the raw one would now also drop the other pieces of `COL-dd5ea5018a`. That is acceptable and
    recorded here.
- **Check after deletion:** 0 entries in either file contain a production-derived string in a field that can be sent.

## 4. Why the agent side is not moved under the index
- **It's already covered where it matters.** The 284 `agent_sentence` and 22 `meaning` strings that occur in production are
  already indexed through the production call records that contain them. The guard flags them wherever they appear in a request.
- **Indexing the whole file would make every agent sentence "production"**, including the role-play ones that occur in no
  production record. Every `formal_phrase` is cut from an agent sentence, so the colloquial guidance would then flag on almost
  every call.
- **On the guard's purpose:** the sent fields contain no indexed production string of 24 characters or more, and any such string
  still triggers the guard through the production records. Shorter production-derived phrases inside `formal_phrase` can be sent
  (see the correction in §3). The owner has waived that concern.
- **Alternative, if the owner wants the stricter reading:** move `colloquial_register.jsonl` under `~/zen_private_prod`. Accept that
  the guard then flags formal phrases of 24 characters or more, and run with `ZEN_REGISTER_EXAMPLES=0`. The legacy generator then
  loses its examples; V3 is unaffected.

## 5. Incidents
- **Incident #4:** the owner classified the GOLD-T4 001 "no production text in external requests" red (2026-11-30) as a
  **false positive**. The agent generated a stock 7-word greeting phrase that is in no prompt and contains no names or digits.
  Recorded in ZEN_PROJECT_STATE.
- **Incident #3:** **still open on one item.** The push of the history-free `gh-clean` branch waits for the owner to confirm the
  recreated GitHub repo. `~/zen_backups/GH_PUSH_ENABLED` exists (2026-11-29 18:34), but no confirmation is recorded.
  - Closed items: private files moved and gitignored; export by allowlist with overlap and secret gates; overlap rule settled by
    the owner's waiver (1b3d6d6); colloquial export risk removed (export allowlist excludes them; their sent fields are now clean).
  - The incident closes once the owner confirms the repo.
