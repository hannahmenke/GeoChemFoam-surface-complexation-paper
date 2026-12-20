#!/usr/bin/env bash
# Compatibility entry point for the fracture case.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n "${ITEM1_RUNTIME_SETUP:-}" ]]; then
    source "$ITEM1_RUNTIME_SETUP"
    export GCFOAM_RUNTIME_ROOT="$GCFOAM_DIR"
fi
exec ./runAll.sh
