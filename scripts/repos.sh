#!/usr/bin/env bash
# Manage the planning repo nested under this workspace (_bmad-output).
# Never resets, stashes or force-pushes.
#
#   scripts/repos.sh setup    clone linguazen.specs into _bmad-output if missing
#   scripts/repos.sh sync     fetch and fast-forward main (even off that branch)
#   scripts/repos.sh status   show branch and local changes
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ORG="${LINGUAZEN_GIT_ORG:-git@github.com:zhmachenkov-d}"
SPECS_DIR="_bmad-output"
SPECS_REPO="linguazen.specs"
SPECS_BASE="main"

die() { echo "error: $*" >&2; exit 1; }
log() { echo "==> $*"; }

is_clean() { [[ -z "$(git -C "$1" status --porcelain)" ]]; }

setup() {
  if [[ ! -d "$ROOT/$SPECS_DIR/.git" ]]; then
    log "$SPECS_DIR: clone $SPECS_REPO"
    git clone "$ORG/$SPECS_REPO.git" "$ROOT/$SPECS_DIR"
  fi
  log "setup done"
}

sync() {
  local specs="$ROOT/$SPECS_DIR"
  local failed=()

  if [[ -d "$specs/.git" ]]; then
    log "$SPECS_DIR/$SPECS_BASE"
    git -C "$specs" fetch --prune origin
    if [[ "$(git -C "$specs" branch --show-current)" == "$SPECS_BASE" ]]; then
      if ! is_clean "$specs"; then
        failed+=("$SPECS_DIR: uncommitted changes on $SPECS_BASE")
      else
        git -C "$specs" pull --ff-only || failed+=("$SPECS_DIR: fast-forward failed")
      fi
    else
      # On a feature branch: fast-forward main without switching away.
      git -C "$specs" fetch origin "$SPECS_BASE:$SPECS_BASE" \
        || failed+=("$SPECS_DIR: $SPECS_BASE cannot fast-forward")
    fi
  else
    failed+=("$SPECS_DIR: missing, run setup")
  fi

  if ((${#failed[@]})); then
    printf 'needs attention (nothing was forced):\n' >&2
    printf '  - %s\n' "${failed[@]}" >&2
    exit 1
  fi
  log "all base branches up to date"
}

status() {
  if [[ -d "$ROOT/$SPECS_DIR/.git" ]]; then
    log "$SPECS_DIR"
    git -C "$ROOT/$SPECS_DIR" status -sb | sed 's/^/  /'
  else
    echo "$SPECS_DIR: missing, run setup"
  fi
}

cmd="${1:-}"; shift || true
case "$cmd" in
  setup|sync|status) "$cmd" "$@" ;;
  *) sed -n '2,8p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
