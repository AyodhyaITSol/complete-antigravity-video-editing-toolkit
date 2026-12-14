#!/usr/bin/env bash
# Complete Antigravity Video Editing Tool Kit - one-shot setup for Linux, macOS and Windows WSL2.
# Usage: ./setup.sh [options]      Run ./setup.sh --help for the list.
# Safe to run again: every step checks what is already there and only adds what is missing.
set -Eeuo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export AVT_KIT="$KIT_DIR"
export AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
PY_VERSION="${AVT_PYTHON:-3.12}"
NODE_MIN=20

DO_SYSTEM=1; DO_PY=1; DO_ML=1; DO_KOKORO=1; DO_NODE=1; DO_REMOTION=1; DO_REPOS=1
DO_EFFECTCRAFT=1; DO_INDICF5=0; DO_GPU=auto; DO_COMFYUI=0; DO_MODELS=0; DO_TEST=1
REPO_GROUPS="core,styles,clip"

usage() {
  cat <<'EOF'
Complete Antigravity Video Editing Tool Kit - setup

  ./setup.sh                 install everything that runs on CPU, then run the self-test
  ./setup.sh --all           also IndicF5, GPU tools (if a GPU is found) and model downloads

Options
  --all              = --with-indicf5 --with-models --gpu auto (+ repo group gpu)
  --with-indicf5     install AI4Bharat IndicF5 (Hindi/Indic voice TTS) in its own venv
  --with-models      pre-download Whisper large-v3-turbo + Hindi wav2vec2 (~2 GB)
  --gpu auto|yes|no  GPU tools (CUDA torch, Blender, NVENC check). auto = only if a GPU is detected
  --with-comfyui     clone ComfyUI for Wan 2.2 / LTX video models (GPU strongly recommended)
  --no-system        do not use apt/dnf/pacman/brew (assume ffmpeg, git, node, curl exist)
  --no-ml            skip torch + WhisperX (faster-whisper still installed)
  --no-kokoro        skip Kokoro TTS
  --no-remotion      skip the Remotion starter + headless Chrome
  --no-repos         do not clone the open-source skill/style repos
  --no-effectcraft   skip the EffectCraft prebuilt release download
  --repos LIST       repo groups to clone, comma list of core,styles,clip,gpu (default core,styles,clip)
  --no-test          skip the final self-test
  --test-only        only run the self-test
  -h, --help         this help

Environment
  AVT_HOME     where everything is installed (default: <kit>/runtime)
  AVT_PYTHON   Python version for the main venv (default 3.12; uv downloads it if missing)
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --all) DO_INDICF5=1; DO_MODELS=1; DO_GPU=auto; REPO_GROUPS="core,styles,clip,gpu" ;;
    --with-indicf5) DO_INDICF5=1 ;;
    --with-models) DO_MODELS=1 ;;
    --gpu) shift; DO_GPU="${1:-auto}" ;;
    --with-comfyui) DO_COMFYUI=1 ;;
    --no-system) DO_SYSTEM=0 ;;
    --no-ml) DO_ML=0 ;;
    --no-kokoro) DO_KOKORO=0 ;;
    --no-remotion) DO_REMOTION=0 ;;
    --no-repos) DO_REPOS=0 ;;
    --no-effectcraft) DO_EFFECTCRAFT=0 ;;
    --repos) shift; REPO_GROUPS="${1:-core}" ;;
    --no-test) DO_TEST=0 ;;
    --test-only) DO_SYSTEM=0; DO_PY=0; DO_ML=0; DO_KOKORO=0; DO_NODE=0; DO_REMOTION=0; DO_REPOS=0; DO_EFFECTCRAFT=0; DO_GPU=no ;;
    -h|--help) usage; exit 0 ;;
    *) echo "unknown option: $1" >&2; usage; exit 2 ;;
  esac
  shift
done

# shellcheck source=scripts/lib.sh
. "$KIT_DIR/scripts/lib.sh"

mkdir -p "$AVT_HOME"/{bin,logs}
LOG="$AVT_HOME/logs/setup-$(date +%Y%m%d-%H%M%S).log"
log "kit:  $KIT_DIR"
log "home: $AVT_HOME"
log "log:  $LOG"
detect_os
log "os: $AVT_OS ($AVT_ARCH), package manager: ${AVT_PKG:-none}"

# ---------------------------------------------------------------- 1. system packages
install_system() {
  [ "$DO_SYSTEM" = 1 ] || { log "skipping system packages (--no-system)"; return 0; }
  case "$AVT_PKG" in
    apt)
      local req=(git curl ca-certificates ffmpeg build-essential pkg-config libcairo2-dev libpango1.0-dev python3-dev unzip xz-utils)
      local opt=(fonts-noto-core fonts-noto-color-emoji espeak-ng libnss3 libgbm1 libxkbcommon0 libatk-bridge2.0-0 libgtk-3-0 shellcheck)
      local missing=()
      for p in "${req[@]}"; do dpkg -s "$p" >/dev/null 2>&1 || missing+=("$p"); done
      if [ ${#missing[@]} -gt 0 ]; then
        log "apt install: ${missing[*]}"
        $SUDO apt-get update -y >>"$LOG" 2>&1 || warn "apt-get update failed"
        $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y "${missing[@]}" >>"$LOG" 2>&1 || die "apt-get install failed, see $LOG"
      fi
      for p in "${opt[@]}"; do
        dpkg -s "$p" >/dev/null 2>&1 || $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y "$p" >>"$LOG" 2>&1 || warn "optional package $p not installed"
      done ;;
    dnf)
      $SUDO dnf install -y git curl ffmpeg-free gcc gcc-c++ make pkgconf cairo-devel pango-devel python3-devel unzip xz google-noto-sans-devanagari-fonts espeak-ng ShellCheck >>"$LOG" 2>&1 || warn "some dnf packages failed (ffmpeg may need RPM Fusion)" ;;
    pacman)
      $SUDO pacman -Sy --needed --noconfirm git curl ffmpeg base-devel pkgconf cairo pango python unzip xz noto-fonts espeak-ng shellcheck >>"$LOG" 2>&1 || warn "some pacman packages failed" ;;
    brew)
      for p in git ffmpeg pkg-config cairo pango espeak-ng shellcheck; do
        brew list "$p" >/dev/null 2>&1 || brew install "$p" >>"$LOG" 2>&1 || warn "brew install $p failed"
      done
      brew list --cask font-noto-sans-devanagari >/dev/null 2>&1 || brew install --cask font-noto-sans-devanagari >>"$LOG" 2>&1 || warn "Devanagari font cask not installed" ;;
    *) warn "no supported package manager: install git, curl, ffmpeg, cairo/pango dev files and a Devanagari font yourself" ;;
  esac

  # Node.js 20+
  if ! node_ok; then
    log "installing Node.js 22 (found: $(node -v 2>/dev/null || echo none))"
    case "$AVT_PKG" in
      apt) curl -fsSL https://deb.nodesource.com/setup_22.x | $SUDO -E bash - >>"$LOG" 2>&1 && $SUDO apt-get install -y nodejs >>"$LOG" 2>&1 ;;
      dnf) curl -fsSL https://rpm.nodesource.com/setup_22.x | $SUDO bash - >>"$LOG" 2>&1 && $SUDO dnf install -y nodejs >>"$LOG" 2>&1 ;;
      pacman) $SUDO pacman -S --needed --noconfirm nodejs npm >>"$LOG" 2>&1 ;;
      brew) brew install node >>"$LOG" 2>&1 ;;
      *) true ;;
    esac
    node_ok || die "Node.js $NODE_MIN+ is required. Install it (https://nodejs.org or nvm) and run setup again."
  fi

  # uv (fast Python + venv manager; downloads the right Python by itself)
  if ! have uv; then
    log "installing uv"
    curl -LsSf https://astral.sh/uv/install.sh | sh >>"$LOG" 2>&1 || die "uv install failed"
    export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
  fi
}

check_required() {
  local bad=0
  for c in git curl ffmpeg ffprobe node npm uv; do
    if have "$c"; then ok "$c: $(command -v "$c")"; else warn "missing: $c"; bad=1; fi
  done
  node_ok || { warn "Node.js $NODE_MIN+ needed, found $(node -v 2>/dev/null || echo none)"; bad=1; }
  [ "$bad" = 0 ] || die "required tools missing (run without --no-system, or install them)"
}

# ---------------------------------------------------------------- 2. Python venv
torch_index_args() {
  # CPU wheels on Linux without NVIDIA (avoids a 2.5 GB CUDA download); default index elsewhere.
  if [ "$AVT_OS" = linux ] && ! have nvidia-smi; then
    echo "--index-url https://download.pytorch.org/whl/cpu --extra-index-url https://pypi.org/simple --index-strategy unsafe-best-match"
  fi
}

install_python() {
  [ "$DO_PY" = 1 ] || return 0
  local VPY="$AVT_HOME/venv/bin/python"
  if [ ! -x "$VPY" ]; then
    log "creating venv (Python $PY_VERSION) at $AVT_HOME/venv"
    uv venv --python "$PY_VERSION" "$AVT_HOME/venv" >>"$LOG" 2>&1 || die "uv venv failed"
  fi
  log "python core packages (manim, faster-whisper, librosa, edge-tts, yt-dlp ...)"
  uv pip install --python "$VPY" -r "$KIT_DIR/requirements/core.txt" >>"$LOG" 2>&1 || die "core pip install failed, see $LOG"
  if [ "$DO_ML" = 1 ]; then
    log "torch + WhisperX (word-level alignment)"
    # shellcheck disable=SC2046
    uv pip install --python "$VPY" $(torch_index_args) -r "$KIT_DIR/requirements/ml.txt" >>"$LOG" 2>&1 || warn "torch/whisperx install failed, see $LOG"
  fi
  if [ "$DO_KOKORO" = 1 ]; then
    log "Kokoro-82M TTS"
    # shellcheck disable=SC2046
    uv pip install --python "$VPY" $(torch_index_args) -r "$KIT_DIR/requirements/kokoro.txt" >>"$LOG" 2>&1 || warn "kokoro install failed, see $LOG"
  fi
  # NLTK data needed by whisperx alignment
  "$VPY" - >>"$LOG" 2>&1 <<'PY' || warn "nltk punkt_tab download failed (only needed by whisperx)"
try:
    import nltk
    nltk.download("punkt_tab", quiet=True)
except ImportError:
    pass
PY
}

# ---------------------------------------------------------------- 3. Node packages
install_node() {
  [ "$DO_NODE" = 1 ] || return 0
  mkdir -p "$AVT_HOME/node"
  cp -n "$KIT_DIR/templates/node-template/package.json" "$AVT_HOME/node/package.json" 2>/dev/null || true
  if [ ! -d "$AVT_HOME/node/node_modules/three.quarks" ]; then
    log "npm: three, three.quarks, R3F, drei, postprocessing, rapier, tweakpane"
    (cd "$AVT_HOME/node" && npm install --no-audit --no-fund >>"$LOG" 2>&1) || warn "npm install (node template) failed"
  else ok "node template already installed"; fi
}

install_remotion() {
  [ "$DO_REMOTION" = 1 ] || return 0
  local R="$AVT_HOME/remotion-starter"
  if [ ! -f "$R/package.json" ]; then mkdir -p "$R"; cp -R "$KIT_DIR/templates/remotion-starter/." "$R/"; fi
  if [ ! -d "$R/node_modules/remotion" ]; then
    log "npm: Remotion starter"
    (cd "$R" && npm install --no-audit --no-fund >>"$LOG" 2>&1) || die "Remotion npm install failed, see $LOG"
  else ok "Remotion starter already installed"; fi
  log "Remotion headless Chrome"
  (cd "$R" && npx --yes remotion browser ensure >>"$LOG" 2>&1) || warn "remotion browser ensure failed"
}

# ---------------------------------------------------------------- 4. open-source repos
clone_repos() {
  [ "$DO_REPOS" = 1 ] || return 0
  bash "$KIT_DIR/scripts/clone_repos.sh" "$REPO_GROUPS" 2>&1 | tee -a "$LOG"
}

# ---------------------------------------------------------------- 5. EffectCraft prebuilt
install_effectcraft() {
  [ "$DO_EFFECTCRAFT" = 1 ] || return 0
  local ver="0.26.0" d="$AVT_HOME/effectcraft" asset=""
  if [ -x "$AVT_HOME/bin/effectcraft-cli" ]; then ok "EffectCraft already installed"; return 0; fi
  case "$AVT_OS-$AVT_ARCH" in
    linux-x86_64) asset="effectcraft-$ver-linux-x86_64.tar.gz" ;;
    linux-aarch64|linux-arm64) asset="effectcraft-$ver-linux-aarch64.tar.gz" ;;
    mac-*) asset="effectcraft-cli-$ver-macos-universal.zip" ;;
    *) warn "EffectCraft: no prebuilt for $AVT_OS-$AVT_ARCH (build from repos/effectcraft with Rust 1.95+)"; return 0 ;;
  esac
  log "EffectCraft $ver ($asset, ~100 MB)"
  mkdir -p "$d"
  curl -fL --retry 3 -o "$d/$asset" "https://github.com/storytold/effectcraft/releases/download/v$ver/$asset" >>"$LOG" 2>&1 || { warn "EffectCraft download failed"; return 0; }
  case "$asset" in
    *.tar.gz) tar -xzf "$d/$asset" -C "$d" ;;
    *.zip) unzip -oq "$d/$asset" -d "$d" ;;
  esac
  rm -f "$d/$asset"
  local cli; cli="$(find "$d" -type f -name 'effectcraft-cli' -perm -u+x 2>/dev/null | head -n1)"
  local gui; gui="$(find "$d" -type f -name 'effectcraft' -perm -u+x 2>/dev/null | head -n1)"
  [ -n "$cli" ] && ln -sf "$cli" "$AVT_HOME/bin/effectcraft-cli"
  [ -n "$gui" ] && ln -sf "$gui" "$AVT_HOME/bin/effectcraft"
  [ -n "$cli" ] && ok "EffectCraft CLI: $cli" || warn "EffectCraft extracted but CLI binary not found in $d"
}

# ---------------------------------------------------------------- 6. env file
write_env() {
  local chrome=""
  chrome="$(find "$AVT_HOME/remotion-starter/node_modules/.remotion" -type f -name 'chrome-headless-shell' 2>/dev/null | head -n1 || true)"
  cat >"$AVT_HOME/env.sh" <<EOF
# Generated by setup.sh - source this before using the kit:  source "$AVT_HOME/env.sh"
export AVT_KIT="$KIT_DIR"
export AVT_HOME="$AVT_HOME"
export PATH="$AVT_HOME/bin:$AVT_HOME/node/node_modules/.bin:\$HOME/.local/bin:\$PATH"
[ -f "$AVT_HOME/venv/bin/activate" ] && . "$AVT_HOME/venv/bin/activate"
export AVT_CHROME="$chrome"
[ -n "\$AVT_CHROME" ] && export PLAYWRIGHT_CHROME="\$AVT_CHROME" MG_CHROME="\$AVT_CHROME"
# API keys live in <kit>/.env (copy .env.example). Never commit .env.
if [ -f "$KIT_DIR/.env" ]; then set -a; . "$KIT_DIR/.env"; set +a; fi
EOF
  ok "wrote $AVT_HOME/env.sh"
}

# ---------------------------------------------------------------- 7. agy
check_agy() {
  if have agy || [ -x "$HOME/.local/bin/agy" ]; then
    ok "Antigravity CLI (agy) found: $(command -v agy || echo "$HOME/.local/bin/agy")"
  else
    warn "Antigravity CLI (agy) not found. Install it from https://antigravity.google/docs/cli/getting-started and sign in once (docs/AGY.md). The kit works without it; agy is used for thumbnails/posters/research."
  fi
}

# ---------------------------------------------------------------- run
if [ "$DO_SYSTEM" = 1 ] || [ "$DO_PY" = 1 ]; then install_system; fi
if [ "$DO_PY" = 1 ] || [ "$DO_NODE" = 1 ] || [ "$DO_REMOTION" = 1 ]; then check_required; fi
install_python
install_node
install_remotion
clone_repos
install_effectcraft
write_env
check_agy

log "GPU check"
"$AVT_HOME/venv/bin/python" "$KIT_DIR/scripts/gpu_check.py" --json "$AVT_HOME/gpu.json" 2>/dev/null || python3 "$KIT_DIR/scripts/gpu_check.py" --json "$AVT_HOME/gpu.json" || true
GPU_KIND="$(sed -n 's/.*"best": *"\([a-z]*\)".*/\1/p' "$AVT_HOME/gpu.json" 2>/dev/null | head -n1)"
GPU_KIND="${GPU_KIND:-cpu}"
log "best accelerator: $GPU_KIND"
if [ "$DO_GPU" = yes ] || { [ "$DO_GPU" = auto ] && [ "$GPU_KIND" != cpu ]; }; then
  bash "$KIT_DIR/scripts/install_gpu_tools.sh" "$GPU_KIND" 2>&1 | tee -a "$LOG" || warn "GPU tools step had errors"
  [ "$DO_COMFYUI" = 1 ] && { bash "$KIT_DIR/scripts/install_gpu_tools.sh" comfyui 2>&1 | tee -a "$LOG" || true; }
fi
[ "$DO_INDICF5" = 1 ] && { bash "$KIT_DIR/scripts/install_indicf5.sh" 2>&1 | tee -a "$LOG" || warn "IndicF5 install had errors"; }
[ "$DO_MODELS" = 1 ] && { bash "$KIT_DIR/scripts/download_models.sh" 2>&1 | tee -a "$LOG" || warn "model download had errors"; }

if [ "$DO_TEST" = 1 ]; then
  bash "$KIT_DIR/scripts/self_test.sh"
else
  log "done. Next: source \"$AVT_HOME/env.sh\" and run scripts/self_test.sh"
fi
