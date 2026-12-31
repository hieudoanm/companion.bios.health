# packages/apps — applications

User-facing applications for the BIOS Companion workbench, organized by
platform family. Each application is a thin shell over the shared scientific
core in [`../libs/python/bioscore`](../libs/python/bioscore/) and the
dataset tooling in [`../libs/python/biosdata`](../libs/python/biosdata/) —
signal processing, dose-response modeling, and benchmark logic live in the
libraries, never in the UI. API access goes through the local analysis service
in [`../server/api`](../server/api/); components stay presentational.

| Path               | Platform family        | Status |
| ------------------ | ---------------------- | ------ |
| [`cross/`](cross/) | Cross-platform desktop | Active |

## Product contract every shell must keep

- **Local-first** — no cloud authentication, telemetry, accounts, or required
  network. The workbench talks to a localhost FastAPI service or committed
  fixtures.
- **Honest science** — no medical, diagnostic, therapeutic, clinical dosing,
  or human personalization claims, and no stimulation hardware control. This
  is a data-exploration workbench.
- **Immutable sources, regenerable caches** — raw source datasets are never
  mutated; derived HDF5 caches and exports must be reproducible from them.
- **Thin shells** — scientific logic belongs to `bioscore`; the API layer is a
  thin adapter; UI code owns rendering and interaction only.

New platform shells belong in a `<platform-family>/` directory here and must
reuse `bioscore`/`biosdata` rather than reimplementing scientific logic.
