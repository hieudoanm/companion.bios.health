# 08 — Tech stack

## Application

- Thin Tauri v2 shell around one shared React, strict TypeScript, Vite workbench in `packages/apps/cross/tauri`.
- Tailwind CSS utility styling.
- uPlot canvas rendering for dense interactive physiological time series.
- Plotly.js lazy-loaded only for three-dimensional surrogate surfaces.
- SVG-first scientific components for heatmaps, episode charts, benchmark charts, anatomy, and report fallback rendering.
- FastAPI, Pydantic, uvicorn.
- NumPy, SciPy, h5py, openpyxl, scikit-learn.
- SQLite local persistence for experiment journals and background jobs.
- ReportLab for local PDF generation; optional OpenPlotters Python rendering when available in the local environment.

## Repository tooling

- pnpm workspace + Turborepo.
- uv + hatchling for Python packages.
- pytest + hypothesis for Python behavior.
- Vitest + Testing Library for TypeScript units.
- Playwright for deterministic production screenshot captures.
- ruff + pyright for Python quality.
- eslint + TypeScript strict mode for TypeScript quality.

## Infrastructure

The v1 product is local-first. PostgreSQL, OAuth/JWT, Terraform, and GCP are intentionally deferred unless a collaborative hosted edition is explicitly introduced.
