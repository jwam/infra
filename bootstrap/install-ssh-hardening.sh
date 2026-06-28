#!/usr/bin/env bash
set -euo pipefail

echo "==> Installing SSH hardening dependencies"
sudo apt install -y openssh-server

echo "==> Backing up sshd_config"
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak.$(date +%Y%m%d-%H%M%S)

echo "==> Writing JCP SSH hardening config"
sudo tee /etc/ssh/sshd_config.d/99-jcp-hardening.conf > /dev/null <<'CONF'
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication yes
KbdInteractiveAuthentication no
X11Forwarding no
AllowUsers jwam
ClientAliveInterval 300
ClientAliveCountMax 2
CONF

echo "==> Testing SSH configuration"
sudo sshd -t

echo "==> Reloading SSH"
sudo systemctl reload ssh

echo "SSH hardening applied."
echo "PasswordAuthentication is still enabled for now."
echo "We will disable it only after confirming key-based login from your laptop."
