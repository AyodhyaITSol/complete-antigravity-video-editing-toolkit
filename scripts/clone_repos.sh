#!/usr/bin/env bash
# Clone (or update) the upstream open-source repos listed in repos.txt into $AVT_HOME/repos.
# Usage: scripts/clone_repos.sh [groups]     groups: comma list of core,styles,clip,gpu,voice (default core,styles,clip)
set -Eeuo pipefail
KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
AVT_HOME="${AVT_HOME:-$KIT_DIR/runtime}"
GROUPS_WANTED=",${1:-core,styles,clip},"
# shellcheck source=lib.sh
. "$KIT_DIR/scripts/lib.sh"
mkdir -p "$AVT_HOME/repos"
n_ok=0; n_fail=0
while IFS='|' read -r name url group licence _notes; do
  case "$name" in ''|'#'*) continue ;; esac
  name="$(echo "$name" | xargs)"; url="$(echo "$url" | xargs)"; group="$(echo "$group" | xargs)"; licence="$(echo "$licence" | xargs)"
  case "$GROUPS_WANTED" in *",$group,"*) ;; *) continue ;; esac
  dest="$AVT_HOME/repos/$name"
  if [ -d "$dest/.git" ]; then
    if git -C "$dest" pull --ff-only -q >/dev/null 2>&1; then ok "updated $name"; else ok "kept $name (pull skipped)"; fi
    n_ok=$((n_ok+1))
  elif GIT_TERMINAL_PROMPT=0 git clone --depth 1 -q "$url" "$dest" 2>/dev/null; then
    ok "cloned $name  ($licence)"; n_ok=$((n_ok+1))
  else
    warn "could not clone $name from $url"; n_fail=$((n_fail+1))
  fi
done < "$KIT_DIR/repos.txt"
log "repos: $n_ok ok, $n_fail failed -> $AVT_HOME/repos"
[ "$n_fail" = 0 ]
