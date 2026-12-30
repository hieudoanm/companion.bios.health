# 02 — Features

## Implemented foundation

- ECG R-peak detection and heart-rate response metrics.
- Evoked neural-response amplitude/latency measurement.
- Frequency × current dose-response matrix construction.
- Deterministic synthetic VNS trials for development and tests.
- Gaussian-process response-surface model and expected-improvement optimizer primitives.
- FastAPI local service with health, dataset, trial, dose-response, and optimizer endpoints.
- React workbench with dataset, signals, dose-response, and optimizer views.
- Thin Tauri v2 shell around the same workbench in `packages/apps/cross/tauri`.
- Canonical branding pipeline, generated application icons, deterministic production screenshots, and local/curl installation scripts.
- Static landing page.

## Planned

- Pennsieve dataset download/cache/import tooling.
- HDF5 trial browser and metadata normalization.
- Interactive uPlot time-series viewer.
- Plotly response surfaces with uncertainty.
- Bayesian optimization experiment runner and benchmark reports.
- SVG/PDF report export through open.plotters.
