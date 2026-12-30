#!/usr/bin/env bash
# Install BIOS Companion via curl: downloads the source and builds it locally.
#
#   curl -fsSL https://raw.githubusercontent.com/hieudoanm/companion.bios.health/master/scripts/install.sh | sh
#
# Options (environment variables):
#   BIOS_COMPANION_REF    git ref to install (default: master; use a tag or SHA)
#   BIOS_COMPANION_REPO   repository URL (default: https://github.com/hieudoanm/companion.bios.health)
#   BIOS_COMPANION_MODE   install-local.sh mode (default: desktop; also dev,
#                         api, landing)
#
# Requires curl, tar, uv, pnpm, and a Rust toolchain for the desktop bundle.
set -euo pipefail

REPO="${BIOS_COMPANION_REPO:-https://github.com/hieudoanm/companion.bios.health}"
REF="${BIOS_COMPANION_REF:-master}"
MODE="${BIOS_COMPANION_MODE:-desktop}"

log() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
die() { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }

for tool in curl tar uv pnpm; do
  command -v "$tool" >/dev/null 2>&1 ||
    die "$tool not found. Install uv and pnpm before running this installer"
done

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

BASE="${REPO%.git}"
case "$BASE" in
  https://github.com/*) ARCHIVE="$BASE/archive/refs/heads/$REF.tar.gz" ;;
  *) die "unsupported repository URL: $REPO (expected https://github.com/...)" ;;
esac
# Tags live under refs/tags, not refs/heads — probe both.
if ! curl -fsSL -o /dev/null "$ARCHIVE" 2>/dev/null; then
  ARCHIVE="${BASE}/archive/refs/tags/$REF.tar.gz"
fi

log "Downloading $REPO @ $REF"
curl -fsSL "$ARCHIVE" -o "$TMP/src.tar.gz" ||
  die "download failed: $ARCHIVE"
tar -xzf "$TMP/src.tar.gz" -C "$TMP"
SRC="$(find "$TMP" -mindepth 1 -maxdepth 1 -type d | head -1)"
[ -n "$SRC" ] || die "could not unpack archive"

log "Installing (this can take several minutes)"
bash "$SRC/scripts/install-local.sh" "--$MODE"
