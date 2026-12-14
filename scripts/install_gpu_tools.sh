#!/usr/bin/env bash
# Install / enable GPU tools. Called by setup.sh when scripts/gpu_check.py finds a GPU.
# Usage: scripts/install_gpu_tools.sh nvidia|rocm|mps|comfyui
# Everything here is optional; the kit always keeps a CPU fallback.
set -Eeuo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
KIND="${1:-auto}"
# shellcheck source=lib.sh
. "$KIT_DIR/scripts/lib.sh"
detect_os
VPY="$AVT_HOME/venv/bin/python"

install_blender() {
  if have blender; then ok "Blender: $(blender --version 2>/dev/null | head -n1)"; return 0; fi
  log "installing Blender"
  if [ "$AVT_OS" = mac ] && have brew; then brew install --cask blender || warn "brew blender failed"
  elif have snap; then $SUDO snap install blender --classic || warn "snap blender failed"
  elif have flatpak; then flatpak install -y flathub org.blender.Blender || warn "flatpak blender failed"
  elif [ "$AVT_PKG" = apt ]; then $SUDO apt-get install -y blender || warn "apt blender failed (distro version may be old)"
  else warn "install Blender from https://www.blender.org/download/ (portable tarball works without root)"; fi
}

blender_extras() {
  bash "$KIT_DIR/scripts/clone_repos.sh" gpu || true
  log "Blender skills: $AVT_HOME/repos/blender-skills (point your agent at its SKILL.md files)"
  log "Blender MCP:    $AVT_HOME/repos/mcp-for-blender (install the addon in Blender, then add the MCP server to your agent; GPL-3.0)"
}

case "$KIND" in
  nvidia)
    log "NVIDIA: CUDA torch (cu128 wheels) in the main venv"
    if [ -x "$VPY" ]; then
      uv pip install --python "$VPY" --reinstall-package torch --reinstall-package torchaudio torch torchaudio --index-url https://download.pytorch.org/whl/cu128 --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match || warn "CUDA torch install failed"
      log "cuBLAS/cuDNN for faster-whisper (CTranslate2) on GPU"
      uv pip install --python "$VPY" nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*" || warn "nvidia libs install failed"
      "$VPY" -c "import torch;print('torch cuda:', torch.cuda.is_available())" || true
    fi
    if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q h264_nvenc; then ok "ffmpeg has NVENC (use -c:v h264_nvenc -preset p5 -cq 19)"
    else warn "this ffmpeg has no NVENC. Static builds with NVENC: https://github.com/BtbN/FFmpeg-Builds/releases"; fi
    install_blender; blender_extras
    [ -x "$AVT_HOME/venv-indicf5/bin/python" ] && { log "IndicF5 venv -> CUDA torch"; uv pip install --python "$AVT_HOME/venv-indicf5/bin/python" --reinstall-package torch --reinstall-package torchaudio torch torchaudio --index-url https://download.pytorch.org/whl/cu128 --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match || true; }
    ;;
  rocm)
    log "AMD ROCm: install ROCm torch wheels (pick the ROCm version from https://pytorch.org/get-started/locally/)"
    [ -x "$VPY" ] && { uv pip install --python "$VPY" --reinstall-package torch --reinstall-package torchaudio torch torchaudio --index-url https://download.pytorch.org/whl/rocm6.4 --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match || warn "ROCm torch install failed"; }
    install_blender; blender_extras ;;
  mps)
    ok "Apple Silicon: default macOS torch already uses MPS; use h264_videotoolbox in ffmpeg"
    install_blender; blender_extras ;;
  comfyui)
    local_dir="$AVT_HOME/ComfyUI"
    if [ ! -d "$local_dir/.git" ]; then git clone --depth 1 https://github.com/Comfy-Org/ComfyUI "$local_dir"; fi
    [ -x "$local_dir/venv/bin/python" ] || uv venv --python 3.12 "$local_dir/venv"
    uv pip install --python "$local_dir/venv/bin/python" -r "$local_dir/requirements.txt" || warn "ComfyUI requirements failed"
    log "ComfyUI ready: $local_dir/venv/bin/python $local_dir/main.py --listen 127.0.0.1"
    log "Video models: Wan 2.2 (https://github.com/Wan-Video/Wan2.2, Apache-2.0) and LTX-Video / LTX-2 (https://github.com/Lightricks/LTX-Video, https://github.com/Lightricks/LTX-2). Download weights via ComfyUI templates; needs 12-24 GB+ VRAM."
    ;;
  *) warn "no GPU kind given; run scripts/gpu_check.sh first" ;;
esac
