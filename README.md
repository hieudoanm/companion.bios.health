# BIOS Companion

**BIOS Companion** is an independent, open-source, local-first workbench for exploring vagus nerve stimulation (VNS), cardiac responses, neural biomarkers, and dose-response optimization.

The initial product focus is the public CC-BY-4.0 BIOS/SPARC/Pennsieve dataset [Influence of vagus nerve stimulation on cardiac activity in pigs](https://discover.pennsieve.io/datasets/349) and the related [VNS calibrator simulation](https://sparc.science/datasets/325).

BIOS Companion is independent community software. It is not affiliated with or endorsed by BIOS Health, does not control stimulation hardware, and does not provide medical, diagnostic, therapeutic, or clinical dosing recommendations.

## Screenshots

### Scientific workbench

| Dataset and provenance                                                        | Synchronized ECG + nerve signals                                              |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| ![Dataset view](packages/apps/cross/tauri/screenshots/00-dataset-desktop.png) | ![Signals view](packages/apps/cross/tauri/screenshots/01-signals-desktop.png) |

| Frequency × current response surface                                                      | Bayesian optimization proposal                                                                 |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| ![Dose-response view](packages/apps/cross/tauri/screenshots/02-dose-response-desktop.png) | ![Optimizer proposal](packages/apps/cross/tauri/screenshots/04-optimizer-proposal-desktop.png) |

| Search-strategy benchmark                                                          | Pennsieve acquisition cache                                                                       |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| ![Benchmark view](packages/apps/cross/tauri/screenshots/05-benchmarks-desktop.png) | ![Pennsieve cache view](packages/apps/cross/tauri/screenshots/09-dataset-acquisition-desktop.png) |

| Mobile dataset view                                                                 | Mobile signal review                                                                |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| ![Mobile dataset view](packages/apps/cross/tauri/screenshots/10-dataset-mobile.png) | ![Mobile signals view](packages/apps/cross/tauri/screenshots/11-signals-mobile.png) |

Additional deterministic captures live in [`packages/apps/cross/tauri/screenshots/`](packages/apps/cross/tauri/screenshots/).

### Landing site

![BIOS Companion landing site](packages/landing/screenshots/00-home-desktop.png)

Mobile and full-page landing captures live in [`packages/landing/screenshots/`](packages/landing/screenshots/). Screenshots are generated from production builds with deterministic API fixtures using `pnpm screenshots`; they are not hand-edited mockups.

## Product surfaces

- **Cross-platform workbench** — one React + TypeScript + Vite scientific UI in a thin Tauri shell for trial inspection, synchronized signal review, dose-response surfaces, optimizer experiments, and search-strategy benchmarks.
- **Local analysis service** — FastAPI + Pydantic service exposing dataset, signal-analysis, optimization, benchmark, CSV export, and JSON report endpoints.
- **Python scientific core** — inspectable NumPy/SciPy signal-processing, dose-response, Gaussian-process optimization, multi-seed benchmark, HDF5 exchange, and Pennsieve acquisition libraries.
- **Landing site** — static Next.js site explaining scope, data provenance, methods, and guardrails.

## Repository layout

```text
packages/
  apps/
    cross/
      tauri/       # React workbench + thin Tauri desktop/mobile shell
  server/
    api/           # FastAPI local service
  libs/
    python/
      bioscore/    # signal processing, dose response, optimization, benchmarks
      biosdata/    # manifests, Pennsieve cache, HDF5 stores, synthetic/demo data
  landing/         # Next.js static-export landing site
assets/            # canonical branding sources and generated rasters/icons
docs/              # numbered product and engineering specification
scripts/           # curl and local installation entry points
```

## Quick start

```bash
pnpm install

# Terminal 1: local analysis API on http://127.0.0.1:8000
cd packages/server/api
uv sync --group dev
uv run bios-api

# Terminal 2: scientific workbench on http://127.0.0.1:1420
cd packages/apps/cross/tauri
pnpm dev
```

The workbench expects the API at `http://127.0.0.1:8000` by default and can be configured with `VITE_BIOS_API_URL`.

### Pennsieve metadata cache

```bash
cd packages/libs/python/biosdata
uv sync --group dev
uv run biosdata-pennsieve inventory
uv run biosdata-pennsieve download
```

The conservative default downloads metadata and documentation only (~160 KiB). Use `--include-large` only when intentionally downloading the multi-gigabyte neural data payloads. The cache defaults to `~/.cache/bios-companion` and can be redirected with `BIOS_PENNSIEVE_CACHE`.

### HDF5 trial-store smoke test

```bash
cd packages/libs/python/biosdata
uv sync --group dev
uv run biosdata-export-demo /tmp/bios-demo-trials.h5 --force

cd ../../../server/api
BIOS_HDF5_TRIAL_STORE=/tmp/bios-demo-trials.h5 uv run bios-api
```

The exported HDF5 file is a regenerable development artifact and should not be committed.

### Desktop shell

```bash
cd packages/apps/cross/tauri
pnpm tauri:dev
```

### Installation scripts

```bash
./scripts/install-local.sh --desktop   # build the Tauri desktop bundle
./scripts/install-local.sh --dev       # run API + workbench from source
./scripts/install-local.sh --api       # install a bios-companion-api launcher
```

See [`scripts/README.md`](scripts/README.md) for the curl installer and mode details.

## Validation

```bash
pnpm lint
pnpm typecheck
pnpm test
pnpm build
make python-test
pnpm screenshots
```

## Data and safety boundary

The public source dataset contains porcine experimental data. BIOS Companion is a research and education tool for inspecting that data and algorithms derived from it. It must not be presented as a human clinical tool, a medical device, or a system for selecting patient stimulation parameters.

The current workbench uses deterministic synthetic demo trials while the real Pennsieve HDF5 import/cache/indexing pipeline remains a future milestone. Screenshots therefore demonstrate the analysis path, not experimental evidence.

## License

MIT. Third-party datasets retain their original licenses and attribution requirements.
