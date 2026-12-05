#!/usr/bin/env bash
# Ch 12: import the fused 1B GGUF into Ollama and compare its labels with mlx-lm's fused
# 16-bit labels on DEV + REGRESSION (n=13), with the same prompt string (the mlx tokenizer's
# chat template, sent raw), greedy (temperature 0), max 8 tokens. Never deletes a model.
#   FLOOR_GB=3 bash 07_ollama_compare.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
FLOOR_GB="${FLOOR_GB:-5}"
REC=run-records
NAME="northwind-triage-1b-f16:v0"
GGUF="models/Llama-Northwind-Triage-1b-fused-v0/ggml-model-f16.gguf"
avail="$(df -g / | awk 'NR==2 {print $4}')"
echo "$(date '+%F %T %Z') disk_check before-ollama: $(df -h / | tail -1) avail_gi=${avail} need_gi=3" | tee -a "${REC}/disk-quant.log"
if [ "$((avail - 3))" -lt "${FLOOR_GB}" ]; then echo "STOP: floor"; exit 2; fi
if [ -e "${REC}/ollama-1b.log" ]; then echo "STOP: ${REC}/ollama-1b.log exists"; exit 3; fi
mkdir -p ollama
[ -e ollama/Modelfile ] || printf 'FROM ../%s\nPARAMETER temperature 0\n' "${GGUF}" > ollama/Modelfile
{ echo "start: $(date '+%F %T %Z')"; ollama --version; echo "command: ollama create ${NAME} -f ollama/Modelfile"; cat ollama/Modelfile; } > "${REC}/ollama-1b.log"
(cd ollama && /usr/bin/time -l ollama create "${NAME}" -f Modelfile) >> "${REC}/ollama-1b.log" 2>&1
ollama list | grep -F "northwind-triage-1b-f16" >> "${REC}/ollama-1b.log"
python ollama_score.py --name "${NAME}" --tok models/Llama-Northwind-Triage-1b-fused-v0 | tee -a "${REC}/ollama-1b.log"
echo "end: $(date '+%F %T %Z')" >> "${REC}/ollama-1b.log"
df -h / | tail -1 | tee -a "${REC}/disk-quant.log"
