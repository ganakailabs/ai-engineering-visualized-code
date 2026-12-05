#!/usr/bin/env bash
# Driver for the 3B comparison: 01 -> 02 -> 03 -> 04 -> out-of-task, SIZE=3b, free-space floor 2 GiB.
# Stops at the first failure. Never deletes anything.
set -uo pipefail
cd "$(dirname "$0")"
export SIZE=3b FLOOR_GB=2
LOG=run-records/run-3b-driver.log
mkdir -p run-records
check() {  # $1 label
  avail="$(df -g / | awk 'NR==2 {print $4}')"
  echo "[$(TZ=Asia/Kolkata date '+%H:%M:%S IST')] driver disk_check $1: $(df -h / | tail -1) avail_gi=${avail}" | tee -a "$LOG"
  if [ "${avail}" -lt "${FLOOR_GB}" ]; then echo "DRIVER STOP: below ${FLOOR_GB} GiB" | tee -a "$LOG"; exit 2; fi
}
step() {  # $1 label, rest = command
  label="$1"; shift
  check "before-$label"
  echo "[$(TZ=Asia/Kolkata date '+%H:%M:%S IST')] driver START $label" | tee -a "$LOG"
  "$@"; rc=$?
  echo "[$(TZ=Asia/Kolkata date '+%H:%M:%S IST')] driver END $label rc=${rc}" | tee -a "$LOG"
  if [ "${rc}" -ne 0 ]; then echo "DRIVER STOP: $label failed (rc=${rc})" | tee -a "$LOG"; exit "${rc}"; fi
}
step 01 bash 01_install_convert.sh
step 02 bash 02_control.sh
step 03 bash 03_train.sh
step 04 bash 04_eval_adapter.sh
source .venv-vol5/bin/activate
check before-out-of-task
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx --out run-records/out-of-task-base-3b.json | tee -a "$LOG"
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx --adapter adapters/Llama-Northwind-Triage-lora-3b-v0 --out run-records/out-of-task-adapter-3b.json | tee -a "$LOG"
python - <<'PY' | tee run-records/artifact-hashes-3b.txt | tee -a "$LOG"
import hashlib, os, glob
paths = sorted(glob.glob("models/Llama-3.2-3B-Instruct-mlx/*.safetensors")) + ["adapters/Llama-Northwind-Triage-lora-3b-v0/adapters.safetensors"]
for p in paths:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(8 << 20), b""):
            h.update(c)
    d = h.hexdigest()
    print(f"{p} bytes={os.path.getsize(p)} sha256={d} sha256_12={d[:12]}")
tot = 0
for root in ("models/Llama-3.2-3B-Instruct-mlx", "adapters/Llama-Northwind-Triage-lora-3b-v0"):
    t = sum(os.path.getsize(os.path.join(r, n)) for r, _, fs in os.walk(root) for n in fs if not os.path.islink(os.path.join(r, n)))
    print(f"tree {root} bytes={t} gib={t/1024**3:.3f}")
PY
check final
echo "DRIVER DONE" | tee -a "$LOG"
