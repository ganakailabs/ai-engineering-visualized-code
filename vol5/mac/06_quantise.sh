#!/usr/bin/env bash
# Ch 10: quantise the fused 1B student to 8-bit and 4-bit with mlx_lm.convert, then
# score each width with the same score_mlx.py, template and greedy decoding on DEV and
# REGRESSION (n=13). The sealed box stays closed. Never overwrites a model or record.
#   FLOOR_GB=3 bash 06_quantise.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
FLOOR_GB="${FLOOR_GB:-5}"
REC=run-records
LOG="${REC}/disk-quant.log"
FUSED=models/Llama-Northwind-Triage-1b-fused-v0
GROUP=64
disk_ok() {
  local label="$1" need_gb="${2:-0}" avail
  avail="$(df -g / | awk 'NR==2 {print $4}')"
  echo "$(date '+%F %T %Z') disk_check ${label}: $(df -h / | tail -1) avail_gi=${avail} need_gi=${need_gb}" | tee -a "${LOG}"
  if [ "$((avail - need_gb))" -lt "${FLOOR_GB}" ]; then
    echo "STOP: would go below the ${FLOOR_GB} GiB floor." | tee -a "${LOG}"; exit 2
  fi
}
mlx_lm.convert --help > "${REC}/quant-convert-help.txt" 2>&1 || true
for B in 8 4; do
  OUT="models/Llama-Northwind-Triage-1b-q${B}-v0"
  P="${REC}/quant-1b-q${B}"
  if [ -e "${OUT}" ] || [ -e "${P}.log" ]; then echo "STOP: ${OUT} or ${P}.log exists"; exit 3; fi
  disk_ok "before-q${B}" 2
  CMD="mlx_lm.convert --hf-path ${FUSED} --mlx-path ${OUT} -q --q-bits ${B} --q-group-size ${GROUP} --q-mode affine"
  { echo "start: $(date '+%F %T %Z')"; echo "command: ${CMD}"; } > "${P}.log"
  /usr/bin/time -l ${CMD} >> "${P}.log" 2>&1
  echo "end: $(date '+%F %T %Z')" >> "${P}.log"
  python - "${OUT}" >> "${P}.log" <<'PY'
import hashlib, os, sys
d = sys.argv[1]; tot = 0
for root, _, fs in os.walk(d):
    for f in fs:
        p = os.path.join(root, f); tot += os.path.getsize(p)
        if f.endswith(".safetensors"):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            print(f"{p} bytes={os.path.getsize(p)} sha256_12={h[:12]}")
print(f"tree {d} bytes={tot} gib={tot/2**30:.3f}")
PY
  grep -E '"(bits|group_size|mode)"' "${OUT}/config.json" >> "${P}.log" || true
  python score_mlx.py --model "${OUT}" --data data/v0/valid.jsonl --out "${P}-dev.jsonl" | tee "${P}-dev.txt"
  python score_mlx.py --model "${OUT}" --data data/regression/valid.jsonl --out "${P}-regression.jsonl" | tee "${P}-regression.txt"
  python summarize_scores.py --pred "${P}-dev.jsonl" --split dev --name "q${B} dev" | tee "${P}-dev.score.txt"
  python summarize_scores.py --pred "${P}-regression.jsonl" --split regression --name "q${B} regression" | tee "${P}-regression.score.txt"
done
python - <<'PY' | tee "${REC}/quant-1b-changed.txt"
import json
def rows(p): return [json.loads(x) for x in open(p) if x.strip()]
for b in (8, 4):
    ch = []
    for s in ("dev", "regression"):
        a, q = rows(f"run-records/fused-1b-{s}.jsonl"), rows(f"run-records/quant-1b-q{b}-{s}.jsonl")
        assert len(a) == len(q)
        ch += [f"{s}:row{x['row']} {x['pred']}->{y['pred']}" for x, y in zip(a, q)
               if x["pred"] != y["pred"] or y["pred"] is None]
    print(f"q{b} labels changed vs fused 16-bit (n=13): {len(ch)} {ch}")
PY
disk_ok "after-quant" 0
