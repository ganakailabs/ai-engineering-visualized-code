#!/usr/bin/env bash
# Records the machine before any training. Run once on 21 November 2026 (see run-records/mac.txt).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"
mkdir -p run-records
{
  echo "date: $(TZ=Asia/Kolkata date '+%Y-%m-%d %H:%M IST')"
  echo "arch: $(uname -m)"
  echo "chip: $(sysctl -n machdep.cpu.brand_string)"
  echo "memory_bytes: $(sysctl -n hw.memsize)"
  echo "cpus: $(sysctl -n hw.ncpu)"
  sw_vers
  echo "python: $(python3 --version) at $(which python3)"
  echo "free_disk: $(df -h . | tail -1)"
} | tee run-records/mac.txt
