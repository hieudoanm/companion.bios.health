#!/usr/bin/env bash
# Install or build BIOS Companion from a local clone.
#
#   git clone https://github.com/hieudoanm/companion.bios.health
#   cd companion.bios.health && ./scripts/install-local.sh             # desktop bundle (default)
#   ./scripts/install-local.sh --dev                                   # run API + workbench from source
#   ./scripts/install-local.sh --api                                   # install a local API launcher
#   ./scripts/install-local.sh --landing                               # print the hosted site URL
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$ROOT/packages/apps/cross/tauri"
API_DIR="$ROOT/packages/server/api"
INSTALL_DIR="${INSTALL_DIR:-$HOME/.local/bin}"

log() { printf '\033[1;34m==>\033[0m %s\n' "$*"; }
die() { printf '\033[1;31merror:\033[0m %s\n' "$*" >&2; exit 1; }

usage() {
  cat <<'EOF'
Usage: install-local.sh [--desktop|--dev|--api|--landing]

  --desktop   Build the Tauri desktop bundle from this checkout (default).
              Artifacts are written under
              packages/apps/cross/tauri/src-tauri/target/release/bundle/.
  --dev       Install dependencies, start the local API in the background,
              and run the Vite workbench on http://127.0.0.1:1420.
  --api       Install a `bios-companion-api` launcher into INSTALL_DIR
              (default ~/.local/bin). The launcher runs the API through uv
              from this checkout.
  --landing   No install needed — print the static landing-site URL.

Environment:
  INSTALL_DIR  Launcher destination for --api (default: ~/.local/bin)
EOF
  exit "${1:-0}"
}

MODE=desktop
for arg in "$@"; do
  case "$arg" in
    --desktop) MODE=desktop ;;
    --dev) MODE=dev ;;
    --api) MODE=api ;;
    --landing) MODE=landing ;;
    -h | --help) usage 0 ;;
    *) die "unknown argument: $arg (try --help)" ;;
  esac
done

need() {
  command -v "$1" >/dev/null 2>&1 || die "$1 not found; install it and retry"
}

sync_python() {
  need uv
  log "Syncing Python API dependencies"
  (cd "$API_DIR" && uv sync --group dev)
}

sync_node() {
  need pnpm
  log "Installing JavaScript workspace dependencies"
  (cd "$ROOT" && pnpm install)
}

case "$MODE" in
  desktop)
    need cargo
    sync_python
    sync_node
    log "Building production workbench"
    (cd "$APP_DIR" && pnpm build)
    log "Building Tauri desktop bundle (this can take several minutes)"
    (cd "$APP_DIR" && pnpm exec tauri build)
    log "Desktop artifacts are available under:"
    printf '  %s\n' "$APP_DIR/src-tauri/target/release/bundle"
    log "The desktop shell expects the local API. Start it with:"
    printf '  cd %s && uv run bios-api\n' "$API_DIR"
    ;;
  dev)
    sync_python
    sync_node
    log "Starting local API on http://127.0.0.1:8000"
    (cd "$API_DIR" && uv run bios-api) &
    API_PID=$!
    cleanup() {
      kill "$API_PID" >/dev/null 2>&1 || true
    }
    trap cleanup EXIT INT TERM
    sleep 2
    log "Starting workbench on http://127.0.0.1:1420"
    (cd "$APP_DIR" && exec pnpm dev)
    ;;
  api)
    need uv
    mkdir -p "$INSTALL_DIR"
    LAUNCHER="$INSTALL_DIR/bios-companion-api"
    cat >"$LAUNCHER" <<EOF
#!/usr/bin/env bash
exec uv run --project "$API_DIR" bios-api "\$@"
EOF
    chmod +x "$LAUNCHER"
    sync_python
    log "Installed $LAUNCHER"
    case ":$PATH:" in
      *":$INSTALL_DIR:"*) ;;
      *) log "note: $INSTALL_DIR is not on your PATH" ;;
    esac
    ;;
  landing)
    echo "The landing site is hosted on GitHub Pages:"
    echo "  https://hieudoanm.github.io/companion.bios.health/"
    echo "Build locally with: cd packages/landing && pnpm install && pnpm dev"
    ;;
esac
