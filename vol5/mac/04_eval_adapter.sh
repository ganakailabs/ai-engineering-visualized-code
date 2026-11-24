#!/usr/bin/env bash
# Score the adapter on the same dev split with the same template and decoding.
# Also scores the held-out regression box (n=4). Labels are unreviewed v0 drafts.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
python score_mlx.py --model models/Llama-3.2-1B-Instruct-mlx \
  --adapter adapters/Llama-Northwind-Triage-lora-1b-v0 \
  --data data/v0/valid.jsonl --out run-records/candidate-1b-dev.jsonl | tee run-records/candidate-1b-dev.txt
python score_mlx.py --model models/Llama-3.2-1B-Instruct-mlx \
  --adapter adapters/Llama-Northwind-Triage-lora-1b-v0 \
  --data data/regression/valid.jsonl --out run-records/candidate-1b-regression.jsonl | tee run-records/candidate-1b-regression.txt
python summarize_scores.py --pred run-records/candidate-1b-dev.jsonl --split dev --name "candidate dev" | tee run-records/candidate-1b-dev.score.txt
python summarize_scores.py --pred run-records/candidate-1b-regression.jsonl --split regression --name "candidate regression" | tee run-records/candidate-1b-regression.score.txt
