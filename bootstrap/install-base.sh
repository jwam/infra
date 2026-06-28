#!/usr/bin/env bash
set -euo pipefail

echo "==> Updating system"
sudo apt update
sudo apt full-upgrade -y

echo "==> Installing base packages"
sudo apt install -y \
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
  gnupg

echo "==> Base installation complete"
