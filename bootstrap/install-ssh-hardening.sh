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

allow_users="${SSH_ALLOW_USERS:-${TARGET_USER:-${SUDO_USER:-$(id -un)}}}"
[[ -n "$allow_users" ]] || die "no SSH users configured"

for user in $allow_users; do
  id "$user" >/dev/null 2>&1 || die "user ${user} does not exist"
done

log "Installing SSH hardening dependencies"
apt_get update
apt_get install -y openssh-server

log "Backing up sshd_config"
sudo cp /etc/ssh/sshd_config "/etc/ssh/sshd_config.bak.$(date +%Y%m%d-%H%M%S)"
sudo install -d -m 0755 /etc/ssh/sshd_config.d

log "Writing JCP SSH hardening config for: ${allow_users}"
sudo tee /etc/ssh/sshd_config.d/99-jcp-hardening.conf >/dev/null <<CONF
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication yes
KbdInteractiveAuthentication no
X11Forwarding no
AllowUsers ${allow_users}
ClientAliveInterval 300
ClientAliveCountMax 2
CONF

log "Testing SSH configuration"
sudo sshd -t

log "Enabling and reloading SSH"
sudo systemctl enable --now ssh
sudo systemctl reload ssh

echo "SSH hardening applied."
echo "PasswordAuthentication is still enabled for now."
echo "We will disable it only after confirming key-based login from your laptop."
