#!/usr/bin/env bash
set -Eeuo pipefail

log() {
  printf '==> %s\n' "$*"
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

log "Updating system"
apt_get update
apt_get full-upgrade -y

log "Installing base packages"
apt_get install -y \
  git \
  gh \
  curl \
  wget \
  tmux \
  vim \
  htop \
  btop \
  tree \
  jq \
  ripgrep \
  fd-find \
  bat \
  unzip \
  zip \
  build-essential \
  ca-certificates \
  gnupg \
  openssh-client

log "Base installation complete"
