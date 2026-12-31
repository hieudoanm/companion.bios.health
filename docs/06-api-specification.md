# 06 — API specification

The local service is exposed at `http://127.0.0.1:8000` by default.

## Endpoints

- `GET /api/health` — service status.
- `GET /api/datasets` — dataset manifests.
- `GET /api/datasets/demo/trials` — deterministic demo trial summaries.
- `GET /api/datasets/demo/trials/{trial_id}` — trial summary plus downsampled signals.
- `GET /api/datasets/demo/dose-response` — frequency × current response matrix.
- `GET /api/datasets/demo/source` — active trial-source kind, detail, and count.
- `GET /api/datasets/demo/benchmarks` — deterministic grid/random/GP search comparison with evaluation traces.
- `GET /api/export/trials.csv` — trial-level biomarker export as CSV.
- `GET /api/export/report.json` — deterministic machine-readable dataset, dose-response, benchmark, and trial report.
- `POST /api/analysis/ecg` — R-peak and heart-rate analysis for posted samples.
- `POST /api/optimization/bayesian` — fit a Gaussian-process response model and propose candidate stimulation parameters.

Most API responses are JSON. `/api/export/trials.csv` intentionally uses `text/csv`; both export endpoints include attachment filenames. Future large-array endpoints may use Arrow IPC or range responses.
