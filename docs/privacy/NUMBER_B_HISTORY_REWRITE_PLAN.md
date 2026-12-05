# Number B: role check and history-rewrite plan (for owner approval; nothing rewritten)

## Role check (counts only; value never printed)
Production calls containing number B as a spoken or written number in a turn, by speaker role:
- customer side (`user`, `customer`): 15 distinct calls with the `user` role, plus 6 more under the `customer` label in other production files (the same calls are not de-duplicated across the two label schemes);
- agent side (`assistant`, `agent`): 1 call under each label.
So it is customer-spoken in at least 15 calls. It is also in 312 raw annotator-register entries and in 2 entries of the sanitised annotator corpus (the one injected into prompts). I have not read the calls to say whose number it is. A number repeated by 15 different callers may be a business or shared number the callers read out, but that is a guess.

## Where it is
- Live tree, replaced today with a synthetic number: `registries/linguistic/skills/ml-IN.yaml`, `docs/linguistic/SKILLS_REPORT.md`. (Tests: none contain B; the 3 test files hold the placeholder number A.)
- Left as the owner asked (historical or generated): 14 files under `data/handoff/`, `data/releases/`, `data/snapshots/`, `docs/review/dossier/`.
- Not tracked, not changed (approved manifest hash kept): `registries/linguistic/colloquial_sanitized.jsonl` (2 entries, prompt-fed) and `colloquial_register.jsonl` (312 entries, not prompt-fed).
- Public GitHub export branch `gh-clean` (35 commits, tip pushed): B is in 6 files across its history: `data/handoff/linguistic-skills/ml-IN.prompt.md`, `data/handoff/linguistic-skills/ml-IN.response.json`, `data/handoff/subagent-v4/CFG-5ad2f75aa2cc9a81.prompt.md`, `docs/linguistic/SKILLS_REPORT.md`, `docs/review/dossier/src/registries/linguistic/skills/ml-IN.yaml.html`, `registries/linguistic/skills/ml-IN.yaml`. So it has been public.
- Dev history (`dev/api-engine`, 439 commits across all refs): 8 files, adding the two release bundle copies and the two corpus files above.

## Plan (needs owner approval before any step)
1. Freeze pushes. Make a backup bundle of both repos to `~/zen_backups/` first.
2. Dev repo: `git filter-repo --replace-text` with a rules file (kept in `~/zen_private_prod`, not the repo) that maps number B in every spelling found (with and without +91, spaces, hyphens) to the synthetic number. Only blobs containing B change; commit ids from the first affected commit onward are rewritten.
3. Public export repo (`gh-clean`): the same rewrite, or, simpler, rebuild `gh-clean` from the rewritten dev tree as a fresh history-free branch (as was done for incident 3).
4. Re-run the scans (this scan, the production-overlap check, the secret scan) on every rewritten ref; counts must be 0 for B.
5. Force-push to GitHub only after owner confirmation. Limits that no rewrite fixes: GitHub keeps unreachable commits by SHA for a while, forks and clones already taken, and cached views. Asking GitHub support to garbage-collect and purge cached views is the only way to remove those.
6. Untracked, prompt-fed corpus: removing B from `colloquial_sanitized.jsonl` changes its sha and needs a manifest update and owner approval; the owner's 2026-12-05 decision kept entries as they are, so this is left as a separate question.
7. Rebuild stored review pages and handoff bundles that quote B only if the owner wants them cleaned.

## Open questions for the owner
- Is number B a business number (then this is low risk) or a customer's? Only the owner or a production reviewer can say; I have not opened the calls.
- Rewrite dev history, public history, both, or accept?
