# AGENTS.md — biosdata

Dataset manifests, Pennsieve inventory/cache tooling, HDF5 exchange stores,
source normalization, and deterministic demo data for BIOS Companion. This
library owns everything about *where data comes from and how it is stored* —
never what it means scientifically.

## Modules

| Module                | Contents                                                                                  |
| --------------------- | ----------------------------------------------------------------------------------------- |
| `manifest.py`         | `DatasetManifest` (Pydantic) and the SPARC VNS dataset manifest definition.               |
| `pennsieve.py`        | Pennsieve API inventory: browse directories, select files, SHA-256-verified caching.      |
| `pennsieve_index.py`  | Index-level operations over the Pennsieve dataset tree.                                   |
| `pennsieve_hdf5.py`   | Normalization of source Pennsieve files into the HDF5 exchange format.                    |
| `hdf5.py`             | `write_trials_hdf5` / `read_trials_hdf5` — the typed exchange-store boundary.             |
| `synthetic.py`        | Deterministic demo data generation for offline development and tests.                     |

## Conventions

- **Raw sources are immutable** — downloaded/cache content is never mutated;
  derived stores must be regenerable from source plus committed code.
- **Integrity is verified** — cached files are validated by SHA-256 digest
  against the manifest (`sha256_digest_matches`); never trust presence alone.
- **Cache layout is safe** — paths are built through `safe_cache_path` so
  remote path parts can never escape the cache root.
- **Deterministic demo data** — synthetic fixtures are seeded and stable;
  tests and screenshots depend on byte-level reproducibility.
- **No scientific logic** — analysis belongs to `bioscore`; this library
  moves and shapes bytes, nothing more.
- Exact-pinned dependencies with a committed `uv.lock`.

## Commands

```bash
uv sync --group dev
uv run pytest
uv run ruff format --check . && uv run ruff check .
uv run pyright
```
