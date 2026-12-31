# 02 — Features

## Implemented foundation

- ECG R-peak detection and heart-rate response metrics.
- Evoked neural-response amplitude/latency measurement.
- Frequency × current dose-response matrix construction.
- Deterministic synthetic VNS trials for development and tests.
- Gaussian-process response-surface model and expected-improvement optimizer primitives.
- Offline grid/random/GP search-strategy benchmarks with simple-regret traces over the demo response oracle, including seeded multi-repetition robustness aggregates.
- Versioned HDF5 trial-store writer/reader foundation with deterministic demo export CLI.
- Pennsieve Discover recursive inventory and conservative atomic download/cache tooling with SHA-256 verification and explicit large-data opt-in.
- FastAPI local service with health, dataset, trial, dose-response, optimizer, benchmark, CSV, and JSON report endpoints.
- React workbench with dataset, signals, dose-response, optimizer, and benchmark views plus acquisition-cache status and export controls.
- Thin Tauri v2 shell around the same workbench in `packages/apps/cross/tauri`.
- Canonical branding pipeline, generated application icons, deterministic production screenshots, and local/curl installation scripts.
- Static landing page.

## Planned

- Pennsieve primary HDF5 import and trial normalization tooling.
- Full HDF5 trial browser and external metadata normalization.
- Interactive uPlot time-series viewer.
- Plotly response surfaces with uncertainty.
- Long-running Bayesian optimization experiment runner with persistent job state.
- SVG/PDF report export through open.plotters.
