#!/usr/bin/env bash
set -Eeuo pipefail

log() {
  printf '==> %s\n' "$*"
}

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

tmp_installer="$(mktemp)"
cleanup() {
  rm -f "$tmp_installer"
}
trap cleanup EXIT

command -v curl >/dev/null 2>&1 || die "curl is required"
export PATH="$HOME/.local/bin:$HOME/bin:$PATH"

log "Downloading Codex CLI installer"
curl -fsSL https://chatgpt.com/codex/install.sh -o "$tmp_installer"

log "Running Codex CLI installer"
sh "$tmp_installer"

log "Validating Codex CLI"
command -v codex >/dev/null 2>&1 || die "codex was not found on PATH after installation"
codex --version

log "Codex CLI installation complete"
echo "On a headless host, run 'codex login --device-auth' as the target user."
