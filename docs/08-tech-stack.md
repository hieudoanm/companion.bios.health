# 08 — Tech stack

## Application

- Tauri desktop shell scaffold.
- React, strict TypeScript, Vite.
- Tailwind CSS utility styling.
- SVG-first scientific components; Plotly/uPlot integration planned.
- FastAPI, Pydantic, uvicorn.
- NumPy, SciPy, h5py, scikit-learn, DuckDB/polars as the data layer grows.

## Repository tooling

- pnpm workspace + Turborepo.
- uv + hatchling for Python packages.
- pytest + hypothesis for Python behavior.
- Vitest + Testing Library for TypeScript units.
- ruff + pyright for Python quality.
- eslint + TypeScript strict mode for web quality.

## Infrastructure

The v1 product is local-first. PostgreSQL, OAuth/JWT, Terraform, and GCP are intentionally deferred unless a collaborative hosted edition is explicitly introduced.
