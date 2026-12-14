#!/usr/bin/env bash
# GPU availability test (wrapper). Uses the kit venv's python when present so torch/CUDA is checked too.
set -Eeuo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
export AVT_HOME
PY="$AVT_HOME/venv/bin/python"; [ -x "$PY" ] || PY="$(command -v python3)"
exec "$PY" "$KIT_DIR/scripts/gpu_check.py" "$@"
