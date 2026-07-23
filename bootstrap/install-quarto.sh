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

quarto_version="1.9.38"
architecture="$(dpkg --print-architecture)"

case "$architecture" in
  amd64)
    quarto_sha256="bd0d73c1042fc5f719fb87753f0874c11344e516ee2cfbe4fe3ed4e4458c3988"
    ;;
  arm64)
    quarto_sha256="bafb37009e54915ad1d4b4a638d877e9c14c5467c7df1a8cfa217fb3558e12f8"
    ;;
  *)
    die "unsupported Debian architecture: ${architecture}"
    ;;
esac

if command -v quarto >/dev/null 2>&1; then
  installed_version="$(quarto --version)"
  if [[ "$installed_version" == "$quarto_version" ]]; then
    log "Quarto ${quarto_version} is already installed"
    exit 0
  fi
  log "Replacing Quarto ${installed_version} with ${quarto_version}"
fi

command -v curl >/dev/null 2>&1 || die "curl is required"
command -v sha256sum >/dev/null 2>&1 || die "sha256sum is required"

tmp_dir="$(mktemp -d)"
cleanup() {
  rm -rf -- "$tmp_dir"
}
trap cleanup EXIT

package_name="quarto-${quarto_version}-linux-${architecture}.deb"
package_path="${tmp_dir}/${package_name}"
download_url="https://github.com/quarto-dev/quarto-cli/releases/download/v${quarto_version}/${package_name}"

log "Downloading Quarto ${quarto_version} for ${architecture}"
curl -fsSL "$download_url" -o "$package_path"

log "Verifying Quarto package checksum"
printf '%s  %s\n' "$quarto_sha256" "$package_path" | sha256sum --check -

log "Installing Quarto ${quarto_version}"
apt_get install -y "$package_path"

installed_version="$(quarto --version)"
[[ "$installed_version" == "$quarto_version" ]] \
  || die "expected Quarto ${quarto_version}, found ${installed_version}"

log "Quarto ${installed_version} installation complete"
