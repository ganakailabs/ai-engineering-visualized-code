#!/usr/bin/env bash
# One SFT + LoRA run on Llama 3.2 1B Instruct (official mlx_lm.lora flags).
# --iters 600 is the figure in the official LORA.md example, not a tuned value for this task.
# /usr/bin/time -l records wall time and maximum RSS (bytes) on macOS.
#
# Second run (Chapter 6 exercise): name the run and pass the one setting you change,
#   RUN=layers4 NUM_LAYERS=4 bash 03_train.sh
# That writes adapters/Llama-Northwind-Triage-lora-1b-v0-layers4 and run-records/layers4/.
# With neither variable set, the command is exactly the one recorded on 21 November 2026.
# An adapter folder that already holds adapters.safetensors is never overwritten
# unless you set OVERWRITE=1.
#
# The 3B comparison: the same recipe on the 3B base (run 01 and 02 with SIZE=3b first),
#   SIZE=3b bash 03_train.sh
# That writes adapters/Llama-Northwind-Triage-lora-3b-v0 and run-records/train-3b-v0.*.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
# shellcheck disable=SC1091
source size.sh
RUN="${RUN:-}"
NUM_LAYERS="${NUM_LAYERS:-}"
ADAPTER="adapters/Llama-Northwind-Triage-lora-${SIZE}-v0${RUN:+-$RUN}"
REC="run-records${RUN:+/$RUN}"
mkdir -p adapters run-records "${REC}"
if [ -f "${ADAPTER}/adapters.safetensors" ] && [ "${OVERWRITE:-0}" != "1" ]; then
  echo "STOP: ${ADAPTER}/adapters.safetensors already exists. Name a new run (RUN=...) or set OVERWRITE=1."
  exit 3
fi
avail="$(df -g / | awk 'NR==2 {print $4}')"
echo "disk_check before-train: $(df -h / | tail -1) avail_gi=${avail}" | tee -a ${DISK_LOG}
if [ "${avail}" -lt "${FLOOR_GB}" ]; then
  echo "STOP: free space on / is ${avail} GiB, below the ${FLOOR_GB} GiB floor."
  exit 2
fi
# Printed before training: with set -e a failed training run ends the script at once.
cat <<'NOTE'
If this runs out of memory, retry in this order and keep every log:
  1. add --grad-checkpoint, then --num-layers 8, then --num-layers 4 (default is 16)
  2. convert a 4-bit copy (mlx_lm.convert ... -q) and point --model at it: that is QLoRA
  3. for the 3B base, the same order applies (SIZE=3b; see README.md)
NOTE
CMD=(mlx_lm.lora --model "${MODEL_DIR}" --train --data data/v0
  --iters 600 --batch-size 1 --mask-prompt --adapter-path "${ADAPTER}" --seed 42)
if [ -n "${NUM_LAYERS}" ]; then
  CMD+=(--num-layers "${NUM_LAYERS}")
fi
{
  echo "start: $(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST')"
  echo "command: ${CMD[*]}"
} | tee "${REC}/train-${SIZE}-v0.meta"
/usr/bin/time -l "${CMD[@]}" 2>&1 | tee "${REC}/train-${SIZE}-v0.log"
echo "end: $(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M:%S IST')" | tee -a "${REC}/train-${SIZE}-v0.meta"
if [ -f "${ADAPTER}/adapters.safetensors" ]; then
  ADAPTER="${ADAPTER}" python - <<'PY' | tee -a "${REC}/train-${SIZE}-v0.meta"
import hashlib, os
p = os.environ["ADAPTER"] + "/adapters.safetensors"
h = hashlib.sha256(open(p, "rb").read()).hexdigest()
print(f"adapters.safetensors bytes={os.path.getsize(p)} sha256={h} sha256_12={h[:12]}")
PY
fi
