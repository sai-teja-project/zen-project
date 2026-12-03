#!/usr/bin/env bash
# dev-loop test tiers (owner 2026-12-03). Usage: scripts/test.sh <tier> [pytest args]
#   affected : tests whose file names match the changed files (git diff vs HEAD) + the gate KATs (minutes)
#   fast     : everything not marked slow, parallel (-n auto)         -> before a commit
#   full     : everything, parallel                                    -> before a paid run, a freeze or an export (and nightly)
#   serial   : everything, one process (identity check only)
#   profile  : full parallel run with durations; rewrites tests/slow_tests.txt (>= 5 s)
# A docs-only change never needs a suite run, and never restart a running full suite for one.
set -euo pipefail; cd "$(dirname "$0")/.."; PY=.venv/bin/python; tier=${1:-fast}; shift || true
case "$tier" in
  affected)
    mapfile -t ch < <({ git diff --name-only HEAD; git ls-files --others --exclude-standard; } | sort -u)
    declare -A seen; tests=(tests/gate_kats)
    for f in "${ch[@]}"; do
      case "$f" in
        tests/*/test_*.py|tests/test_*.py) tests+=("$f");;
        src/zen/*.py|scripts/*.py) b=$(basename "$f" .py)
          while read -r t; do tests+=("$t"); done < <(grep -rlw --include='test_*.py' -- "$b" tests 2>/dev/null | head -20);;
      esac
    done
    uniq_tests=(); for t in "${tests[@]}"; do [ -n "${seen[$t]:-}" ] || { seen[$t]=1; uniq_tests+=("$t"); }; done
    echo "affected: ${#ch[@]} changed file(s) -> ${#uniq_tests[@]} test target(s)"
    exec $PY -m pytest -q -p no:cacheprovider -n auto "${uniq_tests[@]}" "$@";;
  fast)    exec $PY -m pytest -q -p no:cacheprovider -n auto -m "not slow" "$@";;
  full)    exec $PY -m pytest -q -p no:cacheprovider -n auto "$@";;
  serial)  exec $PY -m pytest -q -p no:cacheprovider "$@";;
  profile) $PY -m pytest -q -p no:cacheprovider -n auto --durations=0 --durations-min=0.5 --junitxml=/tmp/zen_profile.xml "$@"
           $PY - <<'PY'
import xml.etree.ElementTree as ET
r=ET.parse("/tmp/zen_profile.xml").getroot(); k=sorted(f'{t.get("classname")}::{t.get("name")}' for t in r.iter("testcase") if float(t.get("time"))>=5)
open("tests/slow_tests.txt","w").write("# tests >= 5 s in the parallel profile (junit time incl. setup); auto-marked @slow by tests/conftest.py. Regenerate: scripts/test.sh profile\n"+"\n".join(k)+"\n"); print(len(k),"slow tests")
PY
           ;;
  *) echo "tier: affected|fast|full|serial|profile"; exit 2;;
esac
