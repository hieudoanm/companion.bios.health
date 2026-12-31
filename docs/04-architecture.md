# 04 — Architecture

## Layers

```text
React/Tauri workbench ──► API client ──► FastAPI adapters ──► bioscore/biosdata
       │                                    │
       └── deterministic screenshot fixtures └── immutable HDF5 / derived caches
```

## Application package

`packages/apps/cross/tauri` is the single cross-platform application package.
It contains the shared React/Vite workbench under `src/` and the thin Tauri v2
host under `src-tauri/`; there are no separate `apps/web` or `apps/desktop`
implementations. Browser development uses port 1420, while `tauri dev` loads the
same dev server in the desktop shell.

## Python layering

- `bioscore` contains pure numerical logic: signal metrics, response matrices, Gaussian-process models, optimization, and offline search benchmarks.
- `biosdata` contains dataset manifests, deterministic demo-data generation, the schema-versioned HDF5 trial-store boundary, and Pennsieve Discover inventory/cache tooling.
- `api` translates HTTP requests into `bioscore`/`biosdata` calls, serializes Pydantic response models, and renders deterministic CSV/JSON report exports.

## TypeScript layering

- `lib/api.ts` owns transport.
- `pages/` owns view composition.
- `components/` owns rendering.
- `App.tsx` owns page state and initial data loading.

## Generated artifacts

Canonical SVG branding lives in `assets/branding/svg/`. Raster icons, package
copies, Tauri icons, and screenshots are generated artifacts. Production
screenshots are captured by Playwright scripts from built artifacts; workbench
API traffic is routed to committed deterministic fixtures so captures do not
depend on a running Python service.

## Data policy

Source HDF5 files remain immutable. Derived representations must carry enough metadata to regenerate or invalidate them when source manifests change.

The local exchange store currently uses schema `bioscompanion.trials.v1`: a root
`trials` group contains numerically ordered trial groups with metadata attrs
and gzip-compressed `ecg`/`neural` datasets. The API can load this store by
setting `BIOS_HDF5_TRIAL_STORE` to an absolute or relative HDF5 path; without
it, the API uses the deterministic synthetic generator.

## Pennsieve cache

`biosdata.pennsieve` uses the public Discover browse and download-manifest APIs.
It recursively inventories the immutable published file tree, selects small
metadata/documentation files by default, requires explicit opt-in for the
multi-gigabyte `files/primary` and `files/source` payloads, downloads atomically
through `.part` files, verifies SHA-256, and writes a URL-free
`cache-manifest.json`. Presigned download URLs remain in memory only. The shared
default root is `~/.cache/bios-companion`, overridable with
`BIOS_PENNSIEVE_CACHE`.
