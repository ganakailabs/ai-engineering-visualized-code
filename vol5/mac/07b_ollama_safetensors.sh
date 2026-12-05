#!/usr/bin/env bash
# Ch 12, second import path. The GGUF from mlx_lm.fuse --export-gguf failed to load in
# Ollama 0.40.19 ("invalid gguf type for tokenizer.ggml.token_type"; see
# run-records/ollama-1b.log and ollama-1b-gguf-error.txt). This imports the same fused
# 16-bit model from its safetensors folder instead and runs the same comparison.
#   FLOOR_GB=3 bash 07b_ollama_safetensors.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
FLOOR_GB="${FLOOR_GB:-5}"
REC=run-records
NAME="northwind-triage-1b-st:v0"
L="${REC}/ollama-1b-safetensors.log"
avail="$(df -g / | awk 'NR==2 {print $4}')"
echo "$(date '+%F %T %Z') disk_check before-ollama-st: $(df -h / | tail -1) avail_gi=${avail} need_gi=3" | tee -a "${REC}/disk-quant.log"
if [ "$((avail - 3))" -lt "${FLOOR_GB}" ]; then echo "STOP: floor"; exit 2; fi
if [ -e "${L}" ]; then echo "STOP: ${L} exists"; exit 3; fi
mkdir -p ollama/st
for f in config.json model.safetensors tokenizer.json tokenizer_config.json; do
  [ -e "ollama/st/${f}" ] || ln -s "../../models/Llama-Northwind-Triage-1b-fused-v0/${f}" "ollama/st/${f}"
done
[ -e ollama/Modelfile.st ] || printf 'FROM ./st\nPARAMETER temperature 0\n' > ollama/Modelfile.st
{ echo "start: $(date '+%F %T %Z')"; ollama --version; echo "command: ollama create ${NAME} -f ollama/Modelfile.st"; cat ollama/Modelfile.st; ls -l ollama/st; } > "${L}"
(cd ollama && /usr/bin/time -l ollama create "${NAME}" -f Modelfile.st) >> "${L}" 2>&1
ollama list | grep -F "northwind-triage-1b-st" >> "${L}"
ollama show "${NAME}" >> "${L}" 2>&1
python ollama_score.py --name "${NAME}" --tok models/Llama-Northwind-Triage-1b-fused-v0 --prefix ollama-1b-st | tee -a "${L}"
echo "end: $(date '+%F %T %Z')" >> "${L}"
df -h / | tail -1 | tee -a "${REC}/disk-quant.log"
