#!/usr/bin/env bash
# Fuse the adapter; optionally try fp16 GGUF export (official LORA.md:
# GGUF export is limited to Mistral, Mixtral and Llama style models in fp16).
# Whether the result loads in Ollama is an experiment: record success or the exact error.
# Skip a step if it would take free space on / below 5 GiB.
set -euo pipefail
if [ "${SIZE:-1b}" != "1b" ]; then
  echo "05_fuse_try.sh is for the recorded 1B run only; the 3B comparison stops at 04."
  exit 2
fi
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
mkdir -p run-records models

disk_ok() {
  local label="$1" need_gb="${2:-0}"
  local avail
  avail="$(df -g / | awk 'NR==2 {print $4}')"
  echo "disk_check ${label}: $(df -h / | tail -1)  avail_gi=${avail} need_gi=${need_gb}" | tee -a run-records/disk.log
  if [ "${avail}" -lt 5 ]; then
    echo "STOP: free space on / is ${avail} GiB, already below the 5 GiB floor." | tee -a run-records/disk.log
    return 2
  fi
  if [ "${need_gb}" -gt 0 ] && [ "$((avail - need_gb))" -lt 5 ]; then
    echo "SKIP: need about ${need_gb} GiB and only ${avail} GiB free; would go below 5 GiB." | tee -a run-records/disk.log
    return 2
  fi
  return 0
}

if disk_ok "before-fuse" 3; then
  mlx_lm.fuse --model models/Llama-3.2-1B-Instruct-mlx \
    --adapter-path adapters/Llama-Northwind-Triage-lora-1b-v0 \
    --save-path models/Llama-Northwind-Triage-1b-fused-v0 2>&1 | tee run-records/fuse-1b.log
  python - <<'PY' | tee -a run-records/fuse-1b.log
import os
root = "models/Llama-Northwind-Triage-1b-fused-v0"
total = 0
for dirpath, _, files in os.walk(root):
    for n in files:
        p = os.path.join(dirpath, n)
        if not os.path.islink(p):
            total += os.path.getsize(p)
print(f"fused_bytes={total}")
print(f"fused_gib={total/1024**3:.3f}")
PY
else
  echo "Fuse skipped because of disk floor." | tee run-records/fuse-1b.log
  exit 0
fi

if disk_ok "before-gguf" 3; then
  # mlx_lm.fuse joins save_path / gguf_path, so use a bare filename and pass --save-path.
  mlx_lm.fuse --model models/Llama-3.2-1B-Instruct-mlx \
    --adapter-path adapters/Llama-Northwind-Triage-lora-1b-v0 \
    --save-path models/Llama-Northwind-Triage-1b-fused-v0 \
    --export-gguf --gguf-path ggml-model-f16.gguf \
    2>&1 | tee run-records/gguf-1b.log || echo "GGUF export failed: keep the log" | tee -a run-records/gguf-1b.log
else
  echo "GGUF export not tried: would take free space on / below 5 GiB." | tee run-records/gguf-1b.log
fi
disk_ok "after-fuse-gguf" 0 || true
