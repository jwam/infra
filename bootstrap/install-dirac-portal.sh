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
command -v curl >/dev/null 2>&1 || die "curl is not installed"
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

wait_for_http() {
  local url="$1"
  local label="$2"
  local attempt

  for attempt in $(seq 1 30); do
    if curl -fsS --max-time 3 "$url" >/dev/null; then
      log "${label} responds on ${url}"
      return 0
    fi
    sleep 2
  done

  return 1
}

log "Waiting for services"
if ! wait_for_http "http://${tailscale_ip}:8090/" "Portal"; then
  printf '\nPortal validation failed. Current container state:\n' >&2
  (cd "$service_dir" && docker compose ps) >&2 || true
  printf '\nRecent logs:\n' >&2
  (cd "$service_dir" && docker compose logs --tail=80) >&2 || true
  die "portal did not answer on http://${tailscale_ip}:8090/"
fi

wait_for_http "http://${tailscale_ip}:8092/" "File Browser" \
  || log "File Browser is not answering yet on http://${tailscale_ip}:8092/"
wait_for_http "http://${tailscale_ip}:8888/lab" "JupyterLab" \
  || log "JupyterLab is not answering yet on http://${tailscale_ip}:8888/lab"

log "Dirac Portal is ready"
printf 'Portal:      http://%s:8090\n' "$tailscale_ip"
printf 'Files:       http://%s:8092\n' "$tailscale_ip"
printf 'JupyterLab:  http://%s:8888/lab\n' "$tailscale_ip"
