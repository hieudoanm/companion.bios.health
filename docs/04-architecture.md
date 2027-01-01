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

- `bioscore` contains pure numerical logic: signal metrics, response matrices, Gaussian-process models, optimization, offline search benchmarks, and reproducible optimization episodes.
- `biosdata` contains dataset manifests, deterministic demo-data generation, the schema-versioned HDF5 trial-store boundary, public Pennsieve HDF5 normalization, shallow multi-subject indexing, CSV/XLSX metadata normalization, and Pennsieve Discover inventory/cache tooling.
- `api` translates HTTP requests into `bioscore`/`biosdata` calls, serializes Pydantic response models, persists experiment journal entries, coordinates SQLite-backed background import jobs, and renders deterministic CSV/JSON/SVG/PDF report exports.

## TypeScript layering

- `lib/api.ts` owns transport.
- `pages/` owns view composition.
- `components/` owns rendering.
- `App.tsx` owns page state and initial data loading.

## Interactive rendering

Dense physiological traces use uPlot because large downsampled arrays need canvas-backed zooming and cursor synchronization. Three-dimensional surrogate surfaces use Plotly, loaded lazily so the initial workbench bundle remains small; observed heatmaps and report figures remain lightweight SVG. Plotly is never used for observed evidence without a visible surrogate-model label.

## Background jobs

Potentially long source-HDF5 normalization runs through a local SQLite job table and an in-process worker thread. The API remains responsive, progress is persisted after each normalized stimulation, queued jobs can be canceled, and interrupted running jobs are marked failed when a new API process starts. This is deliberately not a distributed cloud queue.

## Generated artifacts

Canonical SVG branding lives in `assets/branding/svg/`. Raster icons, package
copies, Tauri icons, and screenshots are generated artifacts. Production
screenshots are captured by Playwright scripts from built artifacts; workbench
API traffic is routed to committed deterministic fixtures so captures do not
depend on a running Python service. Workbench images are split into
`screenshots/desktop/` and `screenshots/mobile/` by form factor.
`pnpm --filter @companion.bios.health/tauri e2e:fixtures` regenerates those fixtures by
starting the real API against an isolated temporary experiment journal.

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

## Pennsieve HDF5 normalization

`biosdata.pennsieve_hdf5` reads subject-level public HDF5 files in which each
stimulation group contains matrix-like `ecg` and `neural` datasets with named
columns. It selects `processed_ecg` when available, otherwise `raw_ecg`; selects
one neural recording channel (`record1` by default); detects stimulation onset
from `stim_timing`; resamples both signals with `scipy.signal.resample_poly` to
a shared target rate (5 kHz by default); and preserves frequency, current,
duration, pulse-width, polarity, shape, channel, source-rate, and source-path
metadata in the canonical derived store. Normalization is deterministic and
regenerable; it is not a byte-for-byte archival copy.

## Experiment journal

Optimization episodes are synchronous fast offline simulations in the current
release. Each completed episode is stored in a local SQLite database at
`~/.cache/bios-companion/experiments.sqlite3` (or `BIOS_EXPERIMENT_DB`) both as
summary columns and as an immutable schema-versioned JSON payload. This split
keeps journal listing cheap while preserving complete step-level reproducibility.
