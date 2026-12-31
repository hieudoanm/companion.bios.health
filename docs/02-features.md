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
- FastAPI local service with health, dataset, trial, dose-response, response-surface, optimizer, experiment-journal, benchmark, CSV, and JSON report endpoints.
- React workbench with dataset, signals, dose-response, optimizer, and benchmark views plus acquisition-cache status, GP surface modes, experiment charts/traces, and export controls.
- Thin Tauri v2 shell around the same workbench in `packages/apps/cross/tauri`.
- Canonical branding pipeline, generated application icons, deterministic production screenshots, and local/curl installation scripts.
- Static landing page.

## Planned

- Full multi-subject Pennsieve index with external metadata normalization and incremental derived-cache invalidation.
- Interactive uPlot time-series viewer with zoom, brushing, and synchronized trial navigation.
- Plotly three-dimensional response surfaces and richer uncertainty visualization.
- Long-running import/analysis job runner for multi-gigabyte source files.
- SVG/PDF report export through open.plotters.
