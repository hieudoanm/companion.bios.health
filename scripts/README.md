# scripts

Helper scripts for `companion.bios.health`. Run from the repository root unless
noted otherwise.

## `install-local.sh`

Build or install BIOS Companion from a local clone.

- `--desktop` (default) builds the Tauri desktop bundle.
- `--dev` starts the local API plus the workbench from source.
- `--api` installs a `bios-companion-api` launcher into `~/.local/bin` (or
  `INSTALL_DIR`).
- `--landing` prints the hosted static-site URL.

## `install.sh`

Install BIOS Companion via curl: downloads the source archive and delegates to
`install-local.sh`.

```bash
curl -fsSL https://raw.githubusercontent.com/hieudoanm/companion.bios.health/master/scripts/install.sh | sh
```

Optional environment variables:

- `BIOS_COMPANION_REF` — branch, tag, or commit-ish archive ref
- `BIOS_COMPANION_REPO` — GitHub repository URL
- `BIOS_COMPANION_MODE` — `desktop`, `dev`, `api`, or `landing`

## Platform notes

Desktop builds require the Tauri/Rust system dependencies for the host platform.
On Debian/Ubuntu these include the WebKitGTK, GTK, appindicator, librsvg, and
compiler packages listed in `.github/workflows/ci.yaml`.

The desktop shell expects the local FastAPI service. Run it with
`cd packages/server/api && uv run bios-api`, use `--dev` for a combined source
session, or install the `bios-companion-api` launcher with `--api`.

## Safety boundary

These scripts install research software only. They do not install drivers,
hardware-control services, cloud credentials, telemetry, or medical-device
functionality.
