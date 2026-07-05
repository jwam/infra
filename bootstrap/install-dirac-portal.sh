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
repo_dir="$(cd -- "${script_dir}/.." && pwd)"
service_dir="${repo_dir}/services/dirac-portal"
target_user="${TARGET_USER:-${SUDO_USER:-$(id -un)}}"

[[ "$(hostname)" == "dirac" ]] || die "run this on dirac"
id "$target_user" >/dev/null 2>&1 || die "user ${target_user} does not exist"
command -v docker >/dev/null 2>&1 || die "docker is not installed"
docker compose version >/dev/null 2>&1 || die "docker compose is not available"
command -v tailscale >/dev/null 2>&1 || die "tailscale is not installed"
[[ -d "$service_dir" ]] || die "missing ${service_dir}"
[[ -d /data ]] || die "/data does not exist; mount the SATA disk first"
mountpoint -q /data || die "/data is not a mountpoint; refusing to use the system disk"

tailscale_ip="$(tailscale ip -4 | head -n 1)"
[[ -n "$tailscale_ip" ]] || die "could not determine Tailscale IPv4"

host_uid="$(id -u "$target_user")"
host_gid="$(id -g "$target_user")"

log "Preparing /data directories"
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/documents
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/codex
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/.dirac-portal
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/.dirac-portal/filebrowser
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/.dirac-portal/filebrowser/database
sudo install -d -m 0755 -o "$target_user" -g "$target_user" /data/.dirac-portal/filebrowser/config

log "Writing ${service_dir}/.env"
cat >"${service_dir}/.env" <<EOF
TAILSCALE_IP=${tailscale_ip}
HOST_UID=${host_uid}
HOST_GID=${host_gid}
PORTAL_PORT=8090
FILEBROWSER_PORT=8092
JUPYTER_PORT=8888
EOF

log "Validating Docker Compose"
(cd "$service_dir" && docker compose config >/dev/null)

log "Starting Dirac Portal"
(cd "$service_dir" && docker compose up -d --build)

log "Dirac Portal is ready"
printf 'Portal:      http://%s:8090\n' "$tailscale_ip"
printf 'Files:       http://%s:8092\n' "$tailscale_ip"
printf 'JupyterLab:  http://%s:8888/lab\n' "$tailscale_ip"
