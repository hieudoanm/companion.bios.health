# BIOS Companion

**BIOS Companion** is an independent, open-source, local-first workbench for exploring vagus nerve stimulation (VNS), cardiac responses, neural biomarkers, and dose-response optimization.

The initial product focus is the public CC-BY-4.0 BIOS/SPARC/Pennsieve dataset [Influence of vagus nerve stimulation on cardiac activity in pigs](https://discover.pennsieve.io/datasets/349) and the related [VNS calibrator simulation](https://sparc.science/datasets/325).

BIOS Companion is independent community software. It is not affiliated with or endorsed by BIOS Health, does not control stimulation hardware, and does not provide medical, diagnostic, therapeutic, or clinical dosing recommendations.

## Product surfaces

- **Scientific workbench** — React + TypeScript local web UI for trial inspection, synchronized signal review, dose-response surfaces, and optimizer experiments.
- **Local analysis service** — FastAPI + Pydantic service exposing dataset, signal-analysis, and optimization endpoints.
- **Python scientific core** — inspectable NumPy/SciPy signal-processing and dose-response libraries.
- **Desktop shell** — Tauri scaffold for packaging the local workbench as a desktop application.
- **Landing site** — static Next.js site explaining scope, data provenance, methods, and guardrails.

## Repository layout

```text
packages/
  apps/
    desktop/       # Tauri desktop shell scaffold
    web/           # React + Vite scientific workbench
  server/
    api/           # FastAPI local service
  libs/
    python/
      bioscore/    # pure signal-processing and dose-response logic
      biosdata/    # dataset manifests and synthetic/demo data
  landing/         # Next.js static-export landing site
assets/            # branding sources
docs/              # numbered product and engineering specification
```

## Quick start

```bash
pnpm install

# Python scientific core tests
cd packages/libs/python/bioscore
uv sync --group dev
uv run pytest

# Local API
cd ../../../../packages/server/api
uv sync --group dev
uv run pytest
uv run bios-api

# Scientific workbench
cd ../../apps/web
pnpm dev
```

The web app expects the API at `http://127.0.0.1:8000` by default and can be configured with `VITE_BIOS_API_URL`.

## Data and safety boundary

The public source dataset contains porcine experimental data. BIOS Companion is a research and education tool for inspecting that data and algorithms derived from it. It must not be presented as a human clinical tool, a medical device, or a system for selecting patient stimulation parameters.

## License

MIT. Third-party datasets retain their original licenses and attribution requirements.
