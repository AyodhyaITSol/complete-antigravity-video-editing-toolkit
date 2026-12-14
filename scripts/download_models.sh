#!/usr/bin/env bash
# Pre-download the speech models the kit uses (Hugging Face cache, ~2 GB total).
set -Eeuo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
VPY="$AVT_HOME/venv/bin/python"
"$VPY" - <<'PY'
from huggingface_hub import snapshot_download
for rid in ["Systran/faster-whisper-small", "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
            "theainerd/Wav2Vec2-large-xlsr-hindi", "hexgrad/Kokoro-82M"]:
    try:
        print("downloading", rid); snapshot_download(rid)
    except Exception as e:
        print("failed", rid, e)
PY
