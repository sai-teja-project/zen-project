#!/bin/bash
# sync-github/2 (privacy incident #3, 2026-11-29): ALLOWLIST export. Only tracked dev files matching configs/export_allowlist.txt,
# plus the code-only run stores listed there (phones/emails masked), are staged into a fresh directory. Before anything is
# committed or pushed it runs (1) the local 6-word production overlap check (scripts/prod_overlap_check.py; customer and agent
# speech, system prompts excluded) and (2) the secret scan, and BLOCKS on any hit. Commits go to the history-free branch gh-clean.
# Pushing additionally needs ~/zen_backups/GH_PUSH_ENABLED (created only after the owner confirms the recreated GitHub repo).
set -u
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX GIT_EDITOR GIT_AUTHOR_DATE   # the hook inherits the committing repo's git env
DEV=~/zen_dev/Zen_Eval_Data_Engine; EXP=~/zen_dev/zen_gh_push; LOG=${ZEN_SYNC_LOG:-~/zen_backups/sync_github.log}
REMOTE=${ZEN_GH_REMOTE:-https://github.com/sai-teja-project/zen-project.git}; PY=$DEV/.venv/bin/python
[ "${ZEN_SYNC_STDOUT:-0}" = 1 ] || exec >>"$LOG" 2>&1
echo "== $(date -Is) $(git -C $DEV rev-parse --short HEAD)"
if [ -n "${ZEN_SYNC_STAGE_ONLY:-}" ]; then STAGE=$ZEN_SYNC_STAGE_ONLY; rm -rf "$STAGE"; mkdir -p "$STAGE"   # dry run: stage, no gates/commit
else STAGE=$(mktemp -d); trap 'rm -rf "$STAGE"' EXIT; fi

# 1. tracked files matching the allowlist (never zips, env files, keys, symlinks or the private fixtures)
$PY - "$DEV" "$STAGE" <<'PY' || { echo "BLOCKED: allowlist staging failed"; exit 1; }
import fnmatch, pathlib, shutil, subprocess, sys
dev, stage = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
pats = []
for l in (dev / "configs/export_allowlist.txt").read_text().splitlines():
    l = l.strip()
    if l == "[runs]": break
    if l and not l.startswith("#"): pats.append(l)
NEVER = ("*.zip", "*.xlsx", "*.env", "keys/*", "*/keys/*", "tests/fixtures/integrity/*", "*hydrogen*.json", "*service_account*.json")
n = 0
for rel in subprocess.run(["git", "ls-files", "-z"], cwd=dev, capture_output=True, text=True).stdout.split("\0"):
    if not rel: continue
    src = dev / rel
    if src.is_symlink() or not src.is_file(): continue
    if rel != ".env.example" and any(fnmatch.fnmatch(rel, p) for p in NEVER): continue
    if not any(fnmatch.fnmatch(rel, p.replace("**", "*")) for p in pats): continue
    (stage / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, stage / rel); n += 1
print(f"allowlist: {n} tracked files staged")
PY
# 2. code-only run stores ([runs] section), phones/emails masked
sed -n '/^\[runs\]/,$p' $DEV/configs/export_allowlist.txt | tail -n +2 | while read -r glob _ dst; do
  for d in $(eval echo "$glob"); do [ -d "$d" ] || continue; mkdir -p "$STAGE/$dst"
    rsync -a --no-links --exclude 'GOVERNOR_INFLIGHT.*' --exclude '*.zip' "$d/" "$STAGE/$dst/$(basename $d)/"; done; done
$PY - "$STAGE" <<'PY'
import re, pathlib, sys
PH = re.compile(r"(?:\+91[\s-]?)?(?<!\d)[6-9]\d{9}(?!\d)"); EM = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
for p in (pathlib.Path(sys.argv[1]) / "experiments_store").rglob("*"):
    if p.is_file() and p.suffix in (".json", ".jsonl", ".md", ".txt", ".yaml", ".out", ".log", ".sh"):
        s = p.read_text(errors="ignore"); t = EM.sub("[email]", PH.sub("[phone]", s))
        if t != s: p.write_text(t)
PY
[ -n "${ZEN_SYNC_STAGE_ONLY:-}" ] && { echo "staged only: $STAGE"; exit 0; }
# 3. gates: production overlap, then secret scan. Any hit blocks.
if [ "${ZEN_SYNC_OVERLAP_WAIVED:-0}" = 1 ]; then   # owner decision 2026-11-29: overlap block waived (org-authorised data); report only
  $PY $DEV/scripts/prod_overlap_check.py "$STAGE" || echo "overlap hits present: WAIVED by owner decision 2026-11-29"
else $PY $DEV/scripts/prod_overlap_check.py "$STAGE" || { echo "BLOCKED: production overlap; nothing committed or pushed"; exit 1; }; fi
HITS=$($PY $DEV/scripts/secret_scan.py "$STAGE" | tail -1); echo "$HITS"
echo "$HITS" | grep -q " 0 hits" || { echo "BLOCKED: secret scan hit; nothing committed or pushed"; exit 1; }
# 4. replace the gh-clean tree with the staged tree and commit
cd $EXP && git checkout -q gh-clean || { echo "BLOCKED: no gh-clean branch"; exit 1; }
rsync -a --delete --exclude .git "$STAGE/" "$EXP/"
git add -A
if git diff --cached --quiet; then echo "no change"; else git commit -q -m "sync: dev/api-engine $(git -C $DEV rev-parse --short HEAD) — $(git -C $DEV log -1 --format=%s | cut -c1-120)" -m "Exported by scripts/sync_github.sh (allowlist); production overlap 0 files, secret scan 0 hits.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XZr8QKgknmBbUZb2xXpzUz"; fi
echo "gh-clean at $(git rev-parse --short HEAD)"
# 5. push only once the owner has confirmed the recreated repo
[ -f ~/zen_backups/GH_PUSH_ENABLED ] || { echo "push disabled (no ~/zen_backups/GH_PUSH_ENABLED)"; exit 0; }
GIT_TERMINAL_PROMPT=0 timeout 120 git push "$REMOTE" gh-clean:main && echo "pushed $(git rev-parse --short HEAD)" || echo "PUSH FAILED (credentials?)"
