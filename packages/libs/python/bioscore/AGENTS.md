# AGENTS.md — bioscore

Pure NumPy physiological signal-processing and dose-response primitives for
BIOS Companion. This library is the scientific core of the product: everything
here is deterministic, dependency-light, and independent of any application
shell or transport layer.

## Modules

| Module           | Contents                                                                                          |
| ---------------- | ------------------------------------------------------------------------------------------------- |
| `ecg.py`         | ECG R-peak detection, instantaneous heart rate, and stimulation-response analysis (`ECGAnalysis`, `analyze_ecg_response`). |
| `neural.py`      | Evoked neural response analysis (`NeuralResponse`, `analyze_evoked_response`).                    |
| `dosing.py`      | Dose-response matrix construction (`ResponseObservation`, `build_response_matrix`).               |
| `optimization.py`| Gaussian-process dose optimization episodes (`GaussianProcessSurrogate`, `run_gp_optimization_episode`). |
| `benchmark.py`   | Strategy benchmarking across seeds (`run_search_benchmarks`, `run_multiseed_benchmarks`).         |
| `experiment.py`  | Experiment/episode structures shared across the analysis pipeline.                                |

## Conventions

- **Pure and deterministic** — NumPy signal logic only; no I/O, no network, no
  wall-clock dependence. Seeded behavior must be reproducible; tests rely on it.
- **No application dependencies** — nothing here imports from the API service,
  the workbench, or `biosdata`. Data reaches these functions as plain arrays
  and typed structures.
- **Explicit types everywhere** — strict annotations; the package passes
  `pyright` and `ruff` cleanly.
- **Honest-science boundary** — outputs are exploratory analysis artifacts.
  No medical, diagnostic, therapeutic, or clinical dosing language in names,
  docstrings, or result fields.
- Exact-pinned dependencies with a committed `uv.lock`.

## Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff format --check . && uv run ruff check .
uv run pyright
```
