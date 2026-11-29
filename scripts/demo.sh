#!/usr/bin/env bash
# Local end-to-end demo. Mock providers only; --dry-run makes any paid call fail loudly.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
V=${1:-pilot-demo}
rm -rf data/datasets/pilot data/datasets/pilot-gaps "data/benchmark_versions/$V" "data/execution_results/$V" data/cache
zen import-taxonomy --file "Zen eval axes.xlsx"
zen import-domain --domain automotive --file source/automotive_artifact/automotive.html
zen pilot-configs --dataset pilot
zen generate --dataset pilot --provider mock-generator --dry-run
zen validate --dataset pilot
zen audit --dataset pilot --provider mock-auditor --sample-rate 0.2 --dry-run
zen extract-checkpoints --dataset pilot
zen coverage --dataset pilot --show 5
zen generate-gaps --dataset pilot --out-dataset pilot-gaps --max-configs 12
zen freeze --dataset pilot --version "$V" --allow-provisional
zen evaluate --benchmark "$V" --model mock-candidate-careful --judge mock-judge --dry-run
zen evaluate --benchmark "$V" --model mock-candidate-eager --judge mock-judge --dry-run
zen report --benchmark "$V" --model mock-candidate-careful --dataset pilot --output "data/report_${V}_careful.json"
zen report --benchmark "$V" --model mock-candidate-eager --dataset pilot --output "data/report_${V}_eager.json"
zen compare --benchmark "$V" --models mock-candidate-careful,mock-candidate-eager --output "data/compare_${V}.json"
zen export-harness --benchmark "$V" --output "data/harness_turns_${V}.jsonl"
zen costs --dataset pilot --benchmark "$V" --model mock-candidate-careful
