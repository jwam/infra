#!/usr/bin/env bash
set -Eeuo pipefail

log() {
  printf '==> %s\n' "$*"
}

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

apt_get() {
  sudo env \
    DEBIAN_FRONTEND=noninteractive \
    NEEDRESTART_MODE=a \
    apt-get \
    -o Dpkg::Options::=--force-confdef \
    -o Dpkg::Options::=--force-confold \
    "$@"
}

[[ -r /etc/os-release ]] || die "/etc/os-release is missing"
# shellcheck disable=SC1091
. /etc/os-release

[[ "${ID:-}" == "debian" ]] \
  || die "this installer supports Debian only; detected ${PRETTY_NAME:-unknown OS}"

debian_codename="${VERSION_CODENAME:-}"
if [[ -z "$debian_codename" && "${VERSION_ID:-}" == 13* ]]; then
  debian_codename="trixie"
fi
[[ -n "$debian_codename" ]] || die "could not determine Debian codename"

keyring="/usr/share/keyrings/tailscale-archive-keyring.gpg"
sources="/etc/apt/sources.list.d/tailscale.list"
base_url="https://pkgs.tailscale.com/stable/debian/${debian_codename}"

log "Installing Tailscale apt prerequisites"
apt_get update
apt_get install -y ca-certificates curl

log "Configuring Tailscale apt repository for Debian ${debian_codename}"
sudo install -d -m 0755 /usr/share/keyrings
curl -fsSL "${base_url}.noarmor.gpg" | sudo tee "$keyring" >/dev/null
curl -fsSL "${base_url}.tailscale-keyring.list" | sudo tee "$sources" >/dev/null

log "Installing Tailscale"
apt_get update
apt_get install -y tailscale

log "Enabling tailscaled"
sudo systemctl enable --now tailscaled

log "Tailscale installation complete"
echo "Run 'sudo tailscale up --hostname <host>' to authenticate this machine."
