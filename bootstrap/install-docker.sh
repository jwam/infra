#!/usr/bin/env bash
set -Eeuo pipefail

log() {
  printf '==> %s\n' "$*"
}

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

SUDO=()
if ((EUID != 0)); then
  command -v sudo >/dev/null 2>&1 || die "sudo is required when not running as root"
  sudo -v || die "root privileges are required"
  SUDO=(sudo)
fi

if ((EUID == 0)); then
  [[ -n "${SUDO_USER:-}" && "${SUDO_USER}" != "root" ]] \
    || die "run this script via sudo from the target non-root user"
  docker_user="$SUDO_USER"
else
  docker_user="$(id -un)"
fi
id "$docker_user" >/dev/null 2>&1 || die "user ${docker_user} does not exist"

run_root() {
  "${SUDO[@]}" "$@"
}

run_as_docker_user() {
  sudo -H -u "$docker_user" -g docker -- "$@"
}

apt_get() {
  "${SUDO[@]}" env \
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

architecture="$(dpkg --print-architecture)"
docker_keyring="/etc/apt/keyrings/docker.asc"
docker_sources="/etc/apt/sources.list.d/docker.sources"
tmp_key=""

cleanup() {
  [[ -z "$tmp_key" || ! -f "$tmp_key" ]] || rm -f "$tmp_key"
}
trap cleanup EXIT

log "Detected ${PRETTY_NAME:-Debian} (${debian_codename}, ${architecture})"

log "Removing conflicting distribution Docker packages if present"
conflicting_packages=(
  docker.io
  docker-compose
  docker-doc
  podman-docker
  containerd
  runc
)
installed_conflicts=()
for package in "${conflicting_packages[@]}"; do
  if status="$(dpkg-query -W -f='${Status}' "$package" 2>/dev/null)" \
    && [[ "$status" == "install ok installed" ]]; then
    installed_conflicts+=("$package")
  fi
done

if ((${#installed_conflicts[@]})); then
  apt_get remove -y -- "${installed_conflicts[@]}"
else
  log "No conflicting packages found"
fi

log "Installing apt prerequisites"
apt_get update
apt_get install -y ca-certificates curl

log "Installing Docker's official GPG key"
run_root install -m 0755 -d /etc/apt/keyrings
tmp_key="$(mktemp)"
curl -fsSL https://download.docker.com/linux/debian/gpg -o "$tmp_key"
run_root install -m 0644 "$tmp_key" "$docker_keyring"

log "Configuring Docker's official apt repository"
run_root tee "$docker_sources" >/dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: ${debian_codename}
Components: stable
Architectures: ${architecture}
Signed-By: ${docker_keyring}
EOF

log "Refreshing apt package indexes"
apt_get update

log "Installing Docker Engine and Compose plugin"
apt_get install -y \
  docker-ce \
  docker-ce-cli \
  containerd.io \
  docker-buildx-plugin \
  docker-compose-plugin

log "Enabling and starting Docker"
run_root systemctl enable --now docker
run_root systemctl is-active --quiet docker

log "Adding ${docker_user} to the docker group"
run_root groupadd -f docker
run_root usermod -aG docker "$docker_user"

log "Validating Docker CLI and daemon as ${docker_user}"
run_as_docker_user docker --version
run_as_docker_user docker compose version
run_as_docker_user docker info >/dev/null

log "Running Docker hello-world validation as ${docker_user}"
run_as_docker_user docker run --rm hello-world >/dev/null

log "Docker installation complete"
log "Existing sessions for ${docker_user} may need a new login before Docker works without sudo"
