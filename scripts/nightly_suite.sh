#!/usr/bin/env bash
# nightly full suite (owner 2026-12-03). Run in tmux:  tmux new -d -s nightly-suite 'scripts/nightly_suite.sh'
# Every day at 02:00 local: full parallel suite on a clean checkout state of the working tree; one summary line per run in ~/zen_experiments/nightly/SUMMARY.log.
cd "$(dirname "$0")/.."; mkdir -p ~/zen_experiments/nightly
while true; do
  now=$(date +%s); next=$(date -d "today 02:00" +%s); [ "$next" -le "$now" ] && next=$(date -d "tomorrow 02:00" +%s)
  sleep $((next - now))
  d=$(date +%F); head=$(git rev-parse --short HEAD); dirty=$(git status --porcelain | wc -l)
  scripts/test.sh full > ~/zen_experiments/nightly/$d.log 2>&1; rc=$?
  echo "$d head=$head dirty_files=$dirty rc=$rc $(grep -E 'passed|failed' ~/zen_experiments/nightly/$d.log | tail -1)" >> ~/zen_experiments/nightly/SUMMARY.log
done
