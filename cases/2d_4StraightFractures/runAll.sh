#!/usr/bin/env bash

set -Eeuo pipefail
cd "$(dirname "$0")"

repo_root="$(cd ../.. && pwd)"

if [ -f /usr/local/anaconda3/etc/profile.d/conda.sh ]; then
  set +e
  set +u
  # shellcheck disable=SC1091
  source /usr/local/anaconda3/etc/profile.d/conda.sh
  conda activate gcfoam
  set -e
  set -u
fi

# shellcheck disable=SC1090
source "$repo_root/cases/configure_runtime.sh"

run_task() {
  local name="$1"
  if [[ -f "$name" ]]; then
    [[ -x "$name" ]] || chmod +x "$name" || true
    echo "--- Running: $name ---"
    "./$name"
  else
    echo "--- Running command: $name ---"
    $name
  fi
  echo "--- Done: $name ---"
}

echo "=== Run: 4StraightFracturesSurfaceComplexation ==="
echo "Runtime: $GCFOAM_RUNTIME_ROOT ($(git -C "$GCFOAM_RUNTIME_ROOT" rev-parse HEAD))"
if [[ -d processor0 || -d 0 ]]; then
    echo "Use a fresh case directory to avoid mixing flow and transport results." >&2
    exit 1
fi
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
run_task createMesh.sh
run_task initCaseFlow.sh
run_task runCaseFlow.sh
run_task processFlow.sh
run_task initCaseReactiveTransport.sh
run_task runCaseReactiveTransport.sh
run_task processReactiveTransport.sh
echo "=== Completed: 4StraightFracturesSurfaceComplexation ==="
