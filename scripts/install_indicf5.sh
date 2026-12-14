#!/usr/bin/env bash
# Install AI4Bharat IndicF5 (Hindi + 10 Indic languages TTS) into its own venv: $AVT_HOME/venv-indicf5
# Model: https://huggingface.co/ai4bharat/IndicF5  (MIT, but GATED: open the page while logged in to
# Hugging Face, accept the terms, then put HF_TOKEN in .env or run "hf auth login").
# Voice consent: use ONLY your own voice or a voice whose owner gave consent as the reference clip.
set -Eeuo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
# shellcheck source=lib.sh
. "$KIT_DIR/scripts/lib.sh"
detect_os
V="$AVT_HOME/venv-indicf5"
if [ ! -x "$V/bin/python" ]; then
  log "creating IndicF5 venv (Python 3.10, as upstream recommends)"
  uv venv --python 3.10 "$V"
fi
IDX=()
if [ "$AVT_OS" = linux ] && ! have nvidia-smi; then
  IDX=(--index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match)
fi
log "installing torch + IndicF5 (git+https://github.com/ai4bharat/IndicF5.git)"
uv pip install --python "$V/bin/python" ${IDX[@]+"${IDX[@]}"} torch torchaudio
uv pip install --python "$V/bin/python" ${IDX[@]+"${IDX[@]}"} -r "$KIT_DIR/requirements/indicf5.txt"
"$V/bin/python" -c "import f5_tts, transformers; print('IndicF5 package OK, transformers', transformers.__version__)"
if [ -f "$KIT_DIR/.env" ]; then set -a; . "$KIT_DIR/.env"; set +a; fi
if [ -n "${HF_TOKEN:-}" ]; then
  log "HF_TOKEN set: pre-downloading ai4bharat/IndicF5 (~1.4 GB)"
  "$V/bin/python" -c "from huggingface_hub import snapshot_download; snapshot_download('ai4bharat/IndicF5')" || warn "download failed: accept the model terms at https://huggingface.co/ai4bharat/IndicF5 first"
else
  warn "HF_TOKEN not set: accept terms at https://huggingface.co/ai4bharat/IndicF5, then add HF_TOKEN to .env (model downloads on first use)"
fi
ok "use: $V/bin/python tools/indicf5_tts.py --help"
