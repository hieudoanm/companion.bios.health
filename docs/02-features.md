# 02 — Features

## Implemented foundation

- ECG R-peak detection and heart-rate response metrics.
- Evoked neural-response amplitude/latency measurement.
- Frequency × current dose-response matrix construction.
- Deterministic synthetic VNS trials for development and tests.
- Gaussian-process response-surface model and expected-improvement optimizer primitives.
- Dense GP-interpolated cardiac response, posterior-uncertainty, and expected-improvement acquisition surfaces for visualization.
- Offline grid/random/GP search-strategy benchmarks with simple-regret traces over the demo response oracle, including seeded multi-repetition robustness aggregates.
- Seeded offline GP optimization episodes that record oracle responses, incumbent best values, predictive mean/uncertainty, acquisition scores, and simple regret.
- Persistent local SQLite optimization-experiment journal with immutable JSON episode payloads and CSV step export.
- Versioned HDF5 trial-store writer/reader foundation with deterministic demo export CLI.
- Public Pennsieve subject HDF5 normalization: stimulation-group discovery, named matrix-column extraction, stimulation-onset detection, polyphase resampling to a shared target rate, optional provenance metadata, and canonical trial-store export.
- Pennsieve Discover recursive inventory and conservative atomic download/cache tooling with SHA-256 verification and explicit large-data opt-in.
- Shallow multi-subject Pennsieve indexing with HDF5 structure scanning, CSV/XLSX metadata normalization, schema-versioned persisted index output, CLI, API rebuild/inspect endpoints, and workbench subject summaries.
- SQLite-backed long-running Pennsieve import job runner with background execution, progress counters, persistent state, queued-job cancellation, startup recovery, API endpoints, and workbench launch/monitoring controls.
- Interactive uPlot ECG/neural inspection with synchronized cursors, x-axis zoom, double-click reset, stimulation-onset markers, and R-peak overlays.
- Plotly three-dimensional GP posterior mean and uncertainty surfaces with observed-cell overlays and explicit surrogate-model labeling.
- OpenPlotters-compatible visual-report specification, optional OpenPlotters rendering integration, deterministic built-in SVG fallback, and local PDF report export.
- Educational porcine vagus–heart anatomy/methods layer with signal-interpretation and safety guidance.
- FastAPI local service with health, dataset, trial, dose-response, response-surface, optimizer, experiment-journal, benchmark, Pennsieve-index, job, CSV, JSON, SVG, and PDF report endpoints.
- React workbench with dataset, signals, dose-response, optimizer, benchmark, and methods/anatomy views plus acquisition-cache status, GP surface modes, experiment charts/traces, and export controls.
- Thin Tauri v2 shell around the same workbench in `packages/apps/cross/tauri`.
- Canonical branding pipeline, generated application icons, deterministic production screenshots, and local/curl installation scripts.
- Static landing page.

## v1 completion scope

The authoritative full feature inventory and acceptance criteria live in [09-full-feature-specification](09-full-feature-specification.md); the implementation sequence and completion evidence live in [10-roadmap](10-roadmap.md). All v1 feature groups are implemented and validated. Real-signal physiological metric validation remains a research task rather than a completed correctness claim.
