#!/usr/bin/env bash
set -Eeuo pipefail

log() {
  printf '==> %s\n' "$*"
}

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

target_user="${TARGET_USER:-${SUDO_USER:-$(id -un)}}"
target_hostname="${TARGET_HOSTNAME:-}"
install_tailscale="${INSTALL_TAILSCALE:-1}"
install_docker="${INSTALL_DOCKER:-1}"
install_quarto="${INSTALL_QUARTO:-1}"
install_codex="${INSTALL_CODEX:-1}"
current_user="$(id -un)"

[[ -n "$target_user" ]] || die "TARGET_USER is required"
id "$target_user" >/dev/null 2>&1 || die "user ${target_user} does not exist"
[[ "$current_user" == "$target_user" ]] \
  || die "run this script as ${target_user}, not as ${current_user}"

if [[ -n "$target_hostname" ]]; then
  log "Setting hostname to ${target_hostname}"
  sudo hostnamectl set-hostname "$target_hostname"
fi

log "Installing base packages"
"${script_dir}/install-base.sh"

log "Configuring SSH for ${target_user}"
TARGET_USER="$target_user" "${script_dir}/install-ssh-hardening.sh"

if [[ "$install_tailscale" == "1" ]]; then
  log "Installing Tailscale"
  "${script_dir}/install-tailscale.sh"
fi

if [[ "$install_docker" == "1" ]]; then
  log "Installing Docker"
  "${script_dir}/install-docker.sh"
fi

if [[ "$install_quarto" == "1" ]]; then
  log "Installing Quarto"
  "${script_dir}/install-quarto.sh"
fi

if [[ "$install_codex" == "1" ]]; then
  log "Installing Codex CLI"
  "${script_dir}/install-codex-cli.sh"
fi

log "Server bootstrap complete"
if [[ "$install_tailscale" == "1" ]]; then
  echo "Next: sudo tailscale up --hostname ${target_hostname:-$(hostname)}"
fi
if [[ "$install_codex" == "1" ]]; then
  echo "Next: codex login --device-auth"
fi
