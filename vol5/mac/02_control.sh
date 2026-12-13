#!/usr/bin/env bash
# Untuned control on the dev split: same template and decoding as the candidate.
# SIZE=3b bash 02_control.sh scores the untuned 3B base into control-3b-*.
# Also scores the held-out regression box (n=4). Labels are the v0 labels (author-reviewed 13 December 2026, no change).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
# shellcheck disable=SC1091
source size.sh
python score_mlx.py --model "${MODEL_DIR}" \
  --data data/v0/valid.jsonl --out "run-records/control-${SIZE}-dev.jsonl" | tee "run-records/control-${SIZE}-dev.txt"
python score_mlx.py --model "${MODEL_DIR}" \
  --data data/regression/valid.jsonl --out run-records/control-${SIZE}-regression.jsonl | tee run-records/control-${SIZE}-regression.txt
python summarize_scores.py --pred run-records/control-${SIZE}-dev.jsonl --split dev --name "control dev" | tee run-records/control-${SIZE}-dev.score.txt
python summarize_scores.py --pred run-records/control-${SIZE}-regression.jsonl --split regression --name "control regression" | tee run-records/control-${SIZE}-regression.score.txt
