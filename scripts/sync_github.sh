#!/bin/bash
# sync-github/1: export the latest dev/api-engine commit + synthetic run records (phones/emails masked) to ~/zen_dev/zen_gh_push,
# secret-scan it, commit, and push to GitHub main. Runs from the post-commit hook; never pushes if the scan has any hit.
set -u
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX GIT_EDITOR GIT_AUTHOR_DATE   # the hook inherits the committing repo's git env
DEV=~/zen_dev/Zen_Eval_Data_Engine; EXP=~/zen_dev/zen_gh_push; LOG=~/zen_backups/sync_github.log
REMOTE=${ZEN_GH_REMOTE:-https://github.com/sai-teja-project/zen-project.git}
exec >>"$LOG" 2>&1; echo "== $(date -Is) $(git -C $DEV rev-parse --short HEAD)"
cd $EXP && git checkout -q gh-push || exit 1
git -C $DEV archive HEAD | tar -x -C $EXP
mkdir -p $EXP/experiments_store/v2/v25 $EXP/experiments_store/v3
for d in ~/zen_experiments/v25-*/ ; do r=$(basename $d); rsync -a --delete --exclude 'GOVERNOR_INFLIGHT.*' $d $EXP/experiments_store/v2/v25/$r/; done
for d in ~/zen_experiments/v3-*/ ; do r=$(basename $d); rsync -a --delete --exclude 'GOVERNOR_INFLIGHT.*' $d $EXP/experiments_store/v3/$r/; done
cp ~/zen_experiments/v25-rescore*.json ~/zen_experiments/v25-rescore*.txt $EXP/experiments_store/v2/v25/ 2>/dev/null
python3 - <<'PY'
import re,pathlib
PH=re.compile(r"(?:\+91[\s-]?)?(?<!\d)[6-9]\d{9}(?!\d)"); EM=re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
for root in ('experiments_store/v2/v25','experiments_store/v3'):
    for p in pathlib.Path(root).rglob('*'):
        if p.is_file() and p.suffix in ('.json','.jsonl','.md','.txt','.yaml','.out','.log','.sh'):
            s=p.read_text(errors='ignore'); t=EM.sub('[email]',PH.sub('[phone]',s))
            if t!=s: p.write_text(t)
PY
git add -A
BAD=$(git diff --cached --name-only | grep -Eic 'hydo?gen.*\.json|keys/|zen_private_prod|\.env$|\.mongo')
HITS=$($DEV/.venv/bin/python scripts/secret_scan.py . | tail -1)
echo "$HITS | forbidden paths $BAD"
if [ "$BAD" != "0" ] || ! echo "$HITS" | grep -q " 0 hits"; then echo "BLOCKED: scan hit; nothing committed or pushed"; git reset -q; exit 1; fi
git diff --cached --quiet || git commit -q -m "sync: dev/api-engine $(git -C $DEV rev-parse --short HEAD) — $(git -C $DEV log -1 --format=%s | cut -c1-120)" -m "Exported by scripts/sync_github.sh; secret scan 0 hits.

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01XZr8QKgknmBbUZb2xXpzUz"
GIT_TERMINAL_PROMPT=0 timeout 120 git push "$REMOTE" HEAD:main && echo "pushed $(git rev-parse --short HEAD)" || echo "PUSH FAILED (credentials?) — local export is at $(git rev-parse --short HEAD)"
