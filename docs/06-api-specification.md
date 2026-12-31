# 06 — API specification

The local service is exposed at `http://127.0.0.1:8000` by default.

## Endpoints

- `GET /api/health` — service status.
- `GET /api/datasets` — dataset manifests.
- `GET /api/datasets/demo/trials` — deterministic demo or configured HDF5 trial summaries.
- `GET /api/datasets/demo/trials/{trial_id}` — trial summary plus downsampled signals.
- `GET /api/datasets/demo/dose-response` — observed frequency × current response matrix.
- `GET /api/datasets/demo/response-surface` — dense GP mean, uncertainty, and acquisition surface.
- `GET /api/datasets/demo/source` — active trial-source kind, detail, and count.
- `GET /api/datasets/demo/benchmarks` — deterministic grid/random/GP search comparison with evaluation traces.
- `GET /api/datasets/demo/benchmarks/multiseed` — seeded robustness aggregates and per-episode benchmark traces.
- `GET /api/datasets/pennsieve/cache` — local Pennsieve acquisition-cache status.
- `GET /api/experiments` — recent persistent optimization-experiment summaries, newest first.
- `POST /api/experiments/optimization` — run and persist a seeded offline GP optimization episode.
- `GET /api/experiments/{experiment_id}` — complete immutable optimization-episode payload.
- `GET /api/experiments/{experiment_id}/steps.csv` — step-level episode export as CSV.
- `GET /api/export/trials.csv` — trial-level biomarker export as CSV.
- `GET /api/export/benchmarks.csv` — every multi-seed benchmark oracle evaluation as CSV.
- `GET /api/export/report.json` — deterministic machine-readable dataset, dose-response, benchmark, and trial report.
- `POST /api/analysis/ecg` — R-peak and heart-rate analysis for posted samples.
- `POST /api/optimization/bayesian` — fit a Gaussian-process response model and propose candidate stimulation parameters.

Most API responses are JSON. CSV endpoints intentionally use `text/csv` and
include attachment filenames. Future large-array endpoints may use Arrow IPC or
range responses.

## Trial-source configuration

Without configuration the API uses deterministic synthetic trials. Setting
`BIOS_HDF5_TRIAL_STORE` to a schema `bioscompanion.trials.v1` file makes the
same trial, dose-response, benchmark, surface, export, and experiment endpoints
operate on that local store. Invalid or incompatible stores fail closed during
startup/access rather than silently mixing synthetic and real data.

## Experiment journal configuration

The journal defaults to `~/.cache/bios-companion/experiments.sqlite3`. Set
`BIOS_EXPERIMENT_DB` to isolate tests, fixture generation, or parallel local
environments.
