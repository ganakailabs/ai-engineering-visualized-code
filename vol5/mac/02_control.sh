#!/usr/bin/env bash
# Untuned control on the dev split: same template and decoding as the candidate.
# Also scores the held-out regression box (n=4). Labels are unreviewed v0 drafts.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
python score_mlx.py --model models/Llama-3.2-1B-Instruct-mlx \
  --data data/v0/valid.jsonl --out run-records/control-1b-dev.jsonl | tee run-records/control-1b-dev.txt
python score_mlx.py --model models/Llama-3.2-1B-Instruct-mlx \
  --data data/regression/valid.jsonl --out run-records/control-1b-regression.jsonl | tee run-records/control-1b-regression.txt
python summarize_scores.py --pred run-records/control-1b-dev.jsonl --split dev --name "control dev" | tee run-records/control-1b-dev.score.txt
python summarize_scores.py --pred run-records/control-1b-regression.jsonl --split regression --name "control regression" | tee run-records/control-1b-regression.score.txt
