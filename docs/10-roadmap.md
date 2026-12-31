# 10 — v1 roadmap

This roadmap defines the work required to complete BIOS Companion v1 as specified in [09-full-feature-specification](09-full-feature-specification.md). The roadmap is ordered by dependency, not by importance. All v1 phases are complete; post-v1 exclusions remain out of scope.

## Phase 0 — Documentation baseline

Status: complete.

Deliverables:

- complete feature inventory
- v1 scope and post-v1 exclusions
- acceptance criteria for every feature group
- architecture/data/API/UI documentation updated as implementation proceeds

Completion criteria:

- docs committed and pushed before feature implementation
- no undocumented major feature is added later without updating these documents

## Phase 1 — Pennsieve index and metadata normalization

Status: complete.

Deliverables:

- `biosdata.pennsieve_index`
- HDF5 structure scanner that avoids full array loading
- CSV/XLSX metadata normalization helpers
- schema-versioned `pennsieve-index.json`
- `biosdata-pennsieve-index` CLI
- `GET /api/datasets/pennsieve/index`
- dataset-page subject/trial index panel

Completion criteria:

- unit tests with synthetic HDF5/XLSX/CSV fixtures pass
- real cached metadata can be indexed locally (validated with the cached public subject-2 file)
- index generation does not require large payload conversion

## Phase 2 — Long-running job runner

Status: complete.

Deliverables:

- SQLite job store
- background worker thread
- import-job API endpoints
- job cancellation for queued work
- startup recovery for interrupted running jobs
- dataset-page job launcher/monitor

Completion criteria:

- small-fixture job passes end-to-end API tests
- API remains responsive during a running job
- failures preserve actionable error messages

## Phase 3 — Interactive signal inspection

Status: complete.

Deliverables:

- uPlot dependency and typed wrapper
- synchronized ECG/neural zoom state
- stimulation-onset and R-peak overlays
- reset interaction
- updated signals page and screenshots

Completion criteria:

- Vitest coverage for data preparation/mounting
- Playwright desktop and mobile captures show interactive traces
- no regression in API-unavailable behavior

## Phase 4 — Three-dimensional response surfaces

Status: complete.

Deliverables:

- Plotly dependency and typed wrapper
- 3D GP mean surface
- 3D posterior-uncertainty surface
- observed-grid overlay or equivalent visual distinction
- fallback/error state

Completion criteria:

- production build succeeds with acceptable documented bundle cost
- deterministic screenshots capture 3D surfaces
- uncertainty remains visibly separated from observed evidence

## Phase 5 — Reports and OpenPlotters-compatible artifacts

Status: complete.

Deliverables:

- report chart-spec builder
- self-contained SVG report export
- optional OpenPlotters renderer integration when locally installed
- deterministic built-in SVG fallback
- local PDF export path
- API endpoints and UI download controls

Completion criteria:

- same input produces byte-identical SVG
- PDF export exists using the pinned local ReportLab dependency without a browser or cloud print service
- report includes provenance and safety boundary

## Phase 6 — Educational anatomy layer

Status: complete.

Deliverables:

- offline SVG vagus–heart schematic
- methods interpretation panel
- links from relevant workbench views
- landing/readme screenshot coverage

Completion criteria:

- anatomy is educational and species/provenance-aware
- no unsupported anatomical or clinical claims

## Phase 7 — Integration hardening and demo completion

Status: complete.

Deliverables:

- expanded API/unit tests
- deterministic fixtures for every new endpoint
- desktop/mobile screenshots for every major new view/state
- README screenshot table update
- full documentation refresh
- complete validation gate
- final Tauri desktop bundle

Completion criteria:

- all Python, TypeScript, Rust, screenshot, and packaging checks pass
- repository working tree is clean
- final commit is pushed with the user's author identity and no AI attribution

Completion evidence:

- fixture generation was run twice and produced byte-identical fixture hashes
- `pnpm lint`, `pnpm typecheck`, `pnpm test`, and `pnpm build` pass
- `make python-test` passes: 12 bioscore tests, 23 biosdata tests, and 27 API tests
- `pnpm screenshots` regenerated 41 deterministic workbench captures, split into desktop/mobile directories, and 3 landing captures
- `cargo fmt --check` and `cargo clippy --all-targets -- -D warnings` pass
- `pnpm exec tauri build --bundles app` produced `BIOS Companion.app`

## Implementation notes

- Features must remain local-first.
- Tests must not require the multi-gigabyte dataset.
- Real-data smoke tests may use user-local caches but must never be required by CI.
- Derived caches are regenerable; source data is immutable.
