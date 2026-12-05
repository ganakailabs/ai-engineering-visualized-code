# Sourced by 01-04: choose the base size. SIZE=1b (default) or SIZE=3b.
# With SIZE unset, every path and record name is the one used on 21 November 2026.
SIZE="${SIZE:-1b}"
# Free-space floor in GiB for the disk checks (default 5; set FLOOR_GB=2 to allow a tighter disk).
FLOOR_GB="${FLOOR_GB:-5}"
case "${SIZE}" in
  1b) SIZE_TAG="1B"; MODEL_SRC_REC="run-records/model-source.txt"; MAC_REC="run-records/mac.txt"; DISK_LOG="run-records/disk.log" ;;
  3b) SIZE_TAG="3B"; MODEL_SRC_REC="run-records/model-source-3b.txt"; MAC_REC="run-records/mac-3b.txt"; DISK_LOG="run-records/disk-3b.log" ;;
  *) echo "STOP: SIZE must be 1b or 3b (got '${SIZE}')."; exit 2 ;;
esac
MODEL_DIR="models/Llama-3.2-${SIZE_TAG}-Instruct-mlx"
OFFICIAL_REPO="meta-llama/Llama-3.2-${SIZE_TAG}-Instruct"
FALLBACK_REPO="mlx-community/Llama-3.2-${SIZE_TAG}-Instruct-bf16"
export SIZE SIZE_TAG MODEL_DIR OFFICIAL_REPO FALLBACK_REPO MODEL_SRC_REC FLOOR_GB MAC_REC DISK_LOG
