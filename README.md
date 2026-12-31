# BIOS Companion

**BIOS Companion** is an independent, open-source, local-first workbench for exploring vagus nerve stimulation (VNS), cardiac responses, neural biomarkers, and dose-response optimization.

The initial product focus is the public CC-BY-4.0 BIOS/SPARC/Pennsieve dataset [Influence of vagus nerve stimulation on cardiac activity in pigs](https://discover.pennsieve.io/datasets/349) and the related [VNS calibrator simulation](https://sparc.science/datasets/325).

BIOS Companion is independent community software. It is not affiliated with or endorsed by BIOS Health, does not control stimulation hardware, and does not provide medical, diagnostic, therapeutic, or clinical dosing recommendations.

The v1 feature set described in [`docs/09-full-feature-specification.md`](docs/09-full-feature-specification.md) is implemented and validated; completion evidence is recorded in [`docs/10-roadmap.md`](docs/10-roadmap.md).

## Screenshots

### Scientific workbench

| Dataset and provenance                                                        | Synchronized ECG + nerve signals                                              |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| ![Dataset view](packages/apps/cross/tauri/screenshots/desktop/00-dataset.png) | ![Signals view](packages/apps/cross/tauri/screenshots/desktop/05-signals.png) |

| Frequency × current response surface                                                      | Bayesian optimization proposal                                                                 |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| ![Dose-response view](packages/apps/cross/tauri/screenshots/desktop/07-dose-response.png) | ![Optimizer proposal](packages/apps/cross/tauri/screenshots/desktop/15-optimizer-proposal.png) |

| GP posterior uncertainty                                                                      | Expected-improvement acquisition                                                              |
| --------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| ![Uncertainty surface](packages/apps/cross/tauri/screenshots/desktop/10-dose-uncertainty.png) | ![Acquisition surface](packages/apps/cross/tauri/screenshots/desktop/11-dose-acquisition.png) |

| Offline optimization episode                                                                                | Persistent experiment journal                                                                 |
| ----------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| ![Optimization episode chart](packages/apps/cross/tauri/screenshots/desktop/16-optimizer-episode-chart.png) | ![Experiment journal](packages/apps/cross/tauri/screenshots/desktop/18-optimizer-journal.png) |

| Search-strategy benchmark                                                          | Pennsieve index and import jobs                                                            |
| ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| ![Benchmark view](packages/apps/cross/tauri/screenshots/desktop/19-benchmarks.png) | ![Pennsieve jobs](packages/apps/cross/tauri/screenshots/desktop/03-dataset-index-jobs.png) |

| 3D Gaussian-process surface                                                       | Educational anatomy and methods                                                          |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| ![3D GP surface](packages/apps/cross/tauri/screenshots/desktop/12-dose-gp-3d.png) | ![Methods anatomy](packages/apps/cross/tauri/screenshots/desktop/23-methods-anatomy.png) |

| Mobile dataset view                                                                 | Mobile signal review                                                                |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| ![Mobile dataset view](packages/apps/cross/tauri/screenshots/mobile/00-dataset.png) | ![Mobile signals view](packages/apps/cross/tauri/screenshots/mobile/04-signals.png) |

| Mobile dose response                                                                       | Mobile optimizer                                                                   |
| ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------- |
| ![Mobile dose response](packages/apps/cross/tauri/screenshots/mobile/06-dose-response.png) | ![Mobile optimizer](packages/apps/cross/tauri/screenshots/mobile/09-optimizer.png) |

The full capture set includes 41 deterministic workbench images covering full-page, interactive signal, 2D/3D dose-surface, optimizer-evidence, benchmark, Pennsieve-index/job, report-export, and anatomy/methods states. Files are split by form factor in [`packages/apps/cross/tauri/screenshots/desktop/`](packages/apps/cross/tauri/screenshots/desktop/) and [`packages/apps/cross/tauri/screenshots/mobile/`](packages/apps/cross/tauri/screenshots/mobile/).

### Landing site

![BIOS Companion landing site](packages/landing/screenshots/00-home-desktop.png)

Mobile and full-page landing captures live in [`packages/landing/screenshots/`](packages/landing/screenshots/). Screenshots are generated from production builds with deterministic API fixtures using `pnpm screenshots`; they are not hand-edited mockups.

## Product surfaces

- **Cross-platform workbench** — one React + TypeScript + Vite scientific UI in a thin Tauri shell for trial inspection, synchronized interactive uPlot signal review, observed/GP heatmaps, lazy-loaded Plotly 3D surrogate surfaces, persistent optimizer experiments, search-strategy benchmarks, background import jobs, and educational anatomy/methods guidance.
- **Local analysis service** — FastAPI + Pydantic service exposing dataset, signal-analysis, response-surface, experiment-journal, optimization, benchmark, Pennsieve-index, background-job, CSV export, JSON/SVG visual report, and PDF report endpoints.
- **Python scientific core** — inspectable NumPy/SciPy signal-processing, dose-response, Gaussian-process optimization, multi-seed benchmark, HDF5 exchange, Pennsieve acquisition, shallow metadata indexing, and source-HDF5 normalization libraries.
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
      biosdata/    # manifests, Pennsieve cache/import, HDF5 stores, synthetic/demo data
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

### Real Pennsieve HDF5 normalization

After downloading large source payloads with `uv run biosdata-pennsieve download --include-large`, convert a subject-level source file into the canonical local store:

```bash
cd packages/libs/python/biosdata
uv run biosdata-import-pennsieve \
  ~/.cache/bios-companion/pennsieve-349/version-1/raw/files/primary/sub-2/subject-2.hdf5 \
  /tmp/bios-pennsieve-subject-2-5khz.h5 --force
```

The importer extracts named ECG/neural matrix columns, detects stimulation onset from `stim_timing`, resamples both channels to a shared 5 kHz default representation, and preserves protocol/provenance metadata. Use `--max-trials 2 --dry-run` for a fast structural smoke test before converting a large file.

For a shallow multi-subject structural index that does not load large arrays:

```bash
uv run biosdata-pennsieve-index
```

The workbench Dataset view can rebuild this index, list cached source HDF5 files, and start/monitor background normalization jobs through the local API. Job state persists in `~/.cache/bios-companion/jobs.sqlite3` unless `BIOS_JOB_DB` is set.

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

By default the workbench uses deterministic synthetic demo trials so screenshots and tests remain small and reproducible. The Pennsieve acquisition and HDF5 normalization pipeline can produce a compatible local trial store, but those large derived artifacts are user-local caches and are not committed. Workbench screenshots therefore demonstrate the analysis path with fixtures, not experimental evidence.

## License

MIT. Third-party datasets retain their original licenses and attribution requirements.
