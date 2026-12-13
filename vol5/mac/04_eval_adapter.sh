#!/usr/bin/env bash
# Score the adapter on the same dev split with the same template and decoding.
# Also scores the held-out regression box (n=4). Labels are the v0 labels (author-reviewed 13 December 2026, no change).
# For a second run, use the same RUN name you gave 03_train.sh:
#   RUN=layers4 bash 04_eval_adapter.sh
# For the 3B comparison, SIZE=3b bash 04_eval_adapter.sh (records candidate-3b-*).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
# shellcheck disable=SC1091
source size.sh
RUN="${RUN:-}"
ADAPTER="adapters/Llama-Northwind-Triage-lora-${SIZE}-v0${RUN:+-$RUN}"
REC="run-records${RUN:+/$RUN}"
mkdir -p "${REC}"
python score_mlx.py --model "${MODEL_DIR}" \
  --adapter "${ADAPTER}" \
  --data data/v0/valid.jsonl --out "${REC}/candidate-${SIZE}-dev.jsonl" | tee "${REC}/candidate-${SIZE}-dev.txt"
python score_mlx.py --model "${MODEL_DIR}" \
  --adapter "${ADAPTER}" \
  --data data/regression/valid.jsonl --out "${REC}/candidate-${SIZE}-regression.jsonl" | tee "${REC}/candidate-${SIZE}-regression.txt"
python summarize_scores.py --pred "${REC}/candidate-${SIZE}-dev.jsonl" --split dev --name "candidate dev" | tee "${REC}/candidate-${SIZE}-dev.score.txt"
python summarize_scores.py --pred "${REC}/candidate-${SIZE}-regression.jsonl" --split regression --name "candidate regression" | tee "${REC}/candidate-${SIZE}-regression.score.txt"
