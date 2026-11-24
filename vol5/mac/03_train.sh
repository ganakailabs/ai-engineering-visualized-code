#!/usr/bin/env bash
# One SFT + LoRA run on Llama 3.2 1B Instruct (official mlx_lm.lora flags).
# --iters 600 is the figure in the official LORA.md example, not a tuned value for this task.
# /usr/bin/time -l records wall time and maximum RSS (bytes) on macOS.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
mkdir -p adapters run-records
avail="$(df -g / | awk 'NR==2 {print $4}')"
echo "disk_check before-train: $(df -h / | tail -1) avail_gi=${avail}" | tee -a run-records/disk.log
if [ "${avail}" -lt 5 ]; then
  echo "STOP: free space on / is ${avail} GiB, below the 5 GiB floor."
  exit 2
fi
{
  echo "start: $(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST')"
  echo "command: mlx_lm.lora --model models/Llama-3.2-1B-Instruct-mlx --train --data data/v0 --iters 600 --batch-size 1 --mask-prompt --adapter-path adapters/Llama-Northwind-Triage-lora-1b-v0 --seed 42"
} | tee run-records/train-1b-v0.meta
/usr/bin/time -l mlx_lm.lora \
  --model models/Llama-3.2-1B-Instruct-mlx \
  --train \
  --data data/v0 \
  --iters 600 \
  --batch-size 1 \
  --mask-prompt \
  --adapter-path adapters/Llama-Northwind-Triage-lora-1b-v0 \
  --seed 42 2>&1 | tee run-records/train-1b-v0.log
echo "end: $(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST')" | tee -a run-records/train-1b-v0.meta
if [ -f adapters/Llama-Northwind-Triage-lora-1b-v0/adapters.safetensors ]; then
  python - <<'PY' | tee -a run-records/train-1b-v0.meta
import hashlib, os
p = "adapters/Llama-Northwind-Triage-lora-1b-v0/adapters.safetensors"
h = hashlib.sha256(open(p, "rb").read()).hexdigest()
print(f"adapters.safetensors bytes={os.path.getsize(p)} sha256={h} sha256_12={h[:12]}")
PY
fi
cat <<'NOTE'
If this ran out of memory, retry in this order and keep every log:
  1. add --grad-checkpoint, then --num-layers 8, then --num-layers 4 (default is 16)
  2. convert a 4-bit copy (mlx_lm.convert ... -q) and point --model at it: that is QLoRA
  3. only after a recorded 1B run: try meta-llama/Llama-3.2-3B-Instruct the same way
NOTE
