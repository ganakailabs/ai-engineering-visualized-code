#!/usr/bin/env bash
# Install mlx-lm with training extras and obtain Llama 3.2 1B Instruct in MLX format.
# SIZE=3b bash 01_install_convert.sh fetches the 3B Instruct weights the same way
# (about 6.0 GiB for the mlx-community bf16 copy, so it asks for 8 GiB free).
# Prefer official meta-llama weights via mlx_lm.convert. If that fails (gated/401
# and no Hugging Face token), fall back to the ungated mlx-community MLX copy of
# the same 1B Instruct weights. The Llama 3.2 Community License still applies.
# Pin the version you actually install and write it down (0.32.2 was latest on PyPI, checked 21 Nov 2026).
# System Python 3.14 may lack mlx wheels; create the venv with uv and Python 3.12.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
mkdir -p run-records models
# shellcheck disable=SC1091
source size.sh
# Keep caches inside this folder so disk use is visible and nothing is written outside ~/aiev-vol5.
export PATH="${HOME}/.local/bin:${PATH}"
export HF_HOME="${ROOT}/.hf-home"
export HUGGINGFACE_HUB_CACHE="${HF_HOME}/hub"
export TRANSFORMERS_CACHE="${HF_HOME}/transformers"
unset HF_TOKEN HUGGING_FACE_HUB_TOKEN HUGGINGFACE_TOKEN || true
# Do not silently pick up a login from the default Hugging Face cache.
export HF_HUB_DISABLE_IMPLICIT_TOKEN=1

disk_ok() {
  local label="$1" need_gb="${2:-0}"
  local avail
  avail="$(df -g / | awk 'NR==2 {print $4}')"
  echo "disk_check ${label}: $(df -h / | tail -1)  avail_gi=${avail} need_gi=${need_gb}" | tee -a run-records/disk.log
  if [ "${avail}" -lt 5 ]; then
    echo "STOP: free space on / is ${avail} GiB, already below the 5 GiB floor." | tee -a run-records/disk.log
    exit 2
  fi
  if [ "${need_gb}" -gt 0 ] && [ "$((avail - need_gb))" -lt 5 ]; then
    echo "STOP: need about ${need_gb} GiB and only ${avail} GiB free; would go below 5 GiB." | tee -a run-records/disk.log
    exit 2
  fi
}

disk_ok "before-venv" 3

if ! command -v uv >/dev/null 2>&1; then
  echo "uv not found on PATH (looked in ${HOME}/.local/bin). Install uv or add it to PATH."
  exit 1
fi

# Recreate only if missing; keep an existing venv so retries do not re-download wheels.
if [ ! -x .venv-vol5/bin/python ]; then
  uv venv .venv-vol5 --python 3.12 --seed
fi
# shellcheck disable=SC1091
source .venv-vol5/bin/activate
# uv venvs may ship without pip unless --seed is used; uv pip works either way.
uv pip install --python .venv-vol5/bin/python "mlx-lm[train]==0.32.2"
python -c "import mlx, mlx_lm, mlx.core as mx; print('mlx', getattr(mlx, '__version__', '?')); print('mlx_lm', getattr(mlx_lm, '__version__', '?')); print('device', mx.default_device())" | tee -a run-records/mac.txt
python -c "import sys; print('venv_python', sys.version.replace('\n',' '))" | tee -a run-records/mac.txt
uv pip freeze --python .venv-vol5/bin/python | grep -i -E '^(mlx|mlx-lm)==' | tee -a run-records/mac.txt

if [ "${SIZE}" = "3b" ]; then NEED_GB=8; else NEED_GB=3; fi
disk_ok "after-venv-before-model" "${NEED_GB}"

DEST="${MODEL_DIR}"
: > "${MODEL_SRC_REC}"

try_official() {
  echo "Trying official convert: ${OFFICIAL_REPO}" | tee -a "${MODEL_SRC_REC}"
  # 8-minute bound: a gated/401 failure should be quick; a real download may need a retry without the bound.
  /usr/bin/time -l mlx_lm.convert --model "${OFFICIAL_REPO}" \
    --mlx-path "${DEST}" 2>&1 | tee "run-records/convert-${SIZE}.log"
}

if [ ! -f "${DEST}/config.json" ]; then
  set +e
  try_official
  official_rc=${PIPESTATUS[0]}
  set -e
  if [ "${official_rc}" -ne 0 ] || [ ! -f "${DEST}/config.json" ]; then
    echo "Official convert failed or produced no model (exit ${official_rc}). Falling back to ${FALLBACK_REPO}." | tee -a "${MODEL_SRC_REC}" "run-records/convert-${SIZE}.log"
    disk_ok "before-community-download" "${NEED_GB}"
    /usr/bin/time -l python - <<'PY' 2>&1 | tee "run-records/download-community-${SIZE}.log"
import os
from huggingface_hub import HfApi, snapshot_download
repo = os.environ["FALLBACK_REPO"]
info = HfApi().model_info(repo)
rev = info.sha
print(f"repo={repo}")
print(f"revision={rev}")
print(f"gated={getattr(info, 'gated', None)}")
path = snapshot_download(repo_id=repo, revision=rev, local_dir=os.environ["MODEL_DIR"])
print(f"local_dir={path}")
open(os.environ["MODEL_SRC_REC"], "a").write(
    f"fallback_repo={repo}\nfallback_revision={rev}\n"
    f"note=Llama 3.2 Community License still applies. This is a pre-converted MLX copy of Llama-3.2-{os.environ['SIZE_TAG']}-Instruct.\n"
    "convert=skipped; weights already in MLX format (mlx-community conversion; see its README for the mlx-lm version).\n"
)
PY
  else
    echo "Official convert succeeded: ${OFFICIAL_REPO} -> ${DEST}" | tee -a "${MODEL_SRC_REC}"
  fi
else
  echo "Model already present at ${DEST}; skipping download." | tee -a "${MODEL_SRC_REC}"
fi

# Record on-disk size and any revision file the snapshot left behind.
python - <<'PY' | tee -a "${MODEL_SRC_REC}"
import os, hashlib, json
root = os.environ["MODEL_DIR"]
total = 0
for dirpath, _, files in os.walk(root):
    for n in files:
        p = os.path.join(dirpath, n)
        if os.path.islink(p):
            continue
        total += os.path.getsize(p)
print(f"model_bytes={total}")
print(f"model_gib={total/1024**3:.3f}")
# huggingface snapshot often writes refs or .hfd
for cand in [os.path.join(root, "config.json"), os.path.join(root, ".hfd", "id")]:
    if os.path.exists(cand):
        print(f"found {cand}")
PY
disk_ok "after-model"
