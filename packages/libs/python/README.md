# packages/libs/python — Python libraries

| Library                 | Purpose                                                                                                                      |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| [`bioscore`](bioscore/) | Pure NumPy signal-processing and dose-response primitives — ECG/neural analysis, response matrices, GP optimization, benchmarking. |
| [`biosdata`](biosdata/) | Dataset manifests, Pennsieve inventory/cache tooling, HDF5 exchange stores, and deterministic demo data.                          |

## Tooling

Every library here uses the same toolchain, configured per-package:

- **uv** for environment and dependency management (`uv sync --group dev`),
  with exact-pinned dependencies and a committed `uv.lock`.
- **hatchling** build backend, `src/` layout.
- **pytest** for tests, **ruff** for lint + format, **pyright** for types.

```bash
cd bioscore   # or biosdata
uv sync --group dev
uv run pytest && uv run ruff check . && uv run pyright
```

## Boundary between the two

`biosdata` knows where data comes from and how it is stored; `bioscore` knows
what the data means. Analysis code must never appear in `biosdata`, and
acquisition/cache code must never appear in `bioscore`. The API service
(`packages/server/api`) is a thin adapter over both.
