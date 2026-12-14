#!/usr/bin/env bash
# Shared helpers for the kit's shell scripts (sourced, not run).
# shellcheck disable=SC2034
log()  { printf '\033[1;36m[avt]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m[avt] ok\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[avt] WARN:\033[0m %s\n' "$*" >&2; }
die()  { printf '\033[1;31m[avt] ERROR:\033[0m %s\n' "$*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }

node_ok() {
  have node || return 1
  local major
  major="$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)"
  [ "$major" -ge "${NODE_MIN:-20}" ]
}

detect_os() {
  AVT_ARCH="$(uname -m)"
  case "$(uname -s)" in
    Darwin) AVT_OS=mac ;;
    Linux) AVT_OS=linux ;;
    MINGW*|MSYS*|CYGWIN*) die "Run this inside WSL2 (Ubuntu), not Git Bash. See docs/WINDOWS.md or use setup.ps1." ;;
    *) AVT_OS=other ;;
  esac
  AVT_PKG=""
  if [ "$AVT_OS" = mac ]; then
    have brew && AVT_PKG=brew
  else
    if have apt-get; then AVT_PKG=apt; elif have dnf; then AVT_PKG=dnf; elif have pacman; then AVT_PKG=pacman; fi
  fi
  SUDO=""
  if [ "$(id -u)" -ne 0 ] && have sudo; then SUDO="sudo"; fi
  [ "$AVT_OS" = mac ] && SUDO=""
  export AVT_OS AVT_ARCH AVT_PKG SUDO
}
