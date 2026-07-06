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
default_source="/data/codex/carnets-ens"
legacy_mirror="${repo_dir}/services/dirac-portal/carnets-ens-source"
source_dir="${SOURCE_DIR:-${default_source}}"
output_dir="${OUTPUT_DIR:-${repo_dir}/services/dirac-portal/portal/carnets-ens}"
quarto_bin="${QUARTO_BIN:-quarto}"
export XDG_CACHE_HOME="${XDG_CACHE_HOME:-/tmp/quarto-cache}"
export XDG_DATA_HOME="${XDG_DATA_HOME:-/tmp/quarto-data}"
export TMPDIR="${TMPDIR:-/tmp}"
mkdir -p "${XDG_CACHE_HOME}"
mkdir -p "${XDG_DATA_HOME}"
mkdir -p "${TMPDIR}"

if ! command -v "${quarto_bin}" >/dev/null 2>&1; then
  die "quarto not found; install it or set QUARTO_BIN"
fi

if [[ ! -d "${source_dir}" ]]; then
  if [[ "${source_dir}" == "${default_source}" && -d "${legacy_mirror}" ]]; then
    die "source ${source_dir} is missing; sync it from ${legacy_mirror} or rerun with SOURCE_DIR=${legacy_mirror}"
  fi
  die "source directory ${source_dir} does not exist"
fi

mkdir -p "${output_dir}"

cmd=("${quarto_bin}" "render" "${source_dir}" "--output-dir" "${output_dir}")

log "Carnets ENS render"
log "Source: ${source_dir}"
log "Destination: ${output_dir}"
printf '==> Command: '
printf '%q ' "${cmd[@]}"
printf '\n'

"${cmd[@]}"

find "${output_dir}" -type d -exec chmod 755 {} +
find "${output_dir}" -type f -exec chmod 644 {} +

log "Render completed"
find "${output_dir}" -maxdepth 2 -type f | sort
