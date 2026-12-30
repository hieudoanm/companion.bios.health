# 01 — Requirements

## v0.1 requirements

- Load deterministic demo trials without external data.
- Provide a manifest model for external HDF5/SPARC datasets.
- Detect ECG R peaks and derive heart-rate response metrics.
- Extract simple evoked neural-response amplitude/latency features.
- Render dose-response matrices by stimulation frequency and current.
- Expose trial, analysis, and optimization endpoints through FastAPI.
- Display dataset, signal, dose-response, and optimizer pages in the React workbench.
- Package the shared React workbench in a thin Tauri desktop shell under `packages/apps/cross/tauri`.

## Non-functional requirements

- Strict TypeScript and typed Python.
- Scientific logic isolated from UI and API transport.
- Tests must not require the external 2.18 GB dataset.
- No network dependency for core demo operation.
