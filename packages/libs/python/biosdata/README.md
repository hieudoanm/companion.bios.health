# biosdata

Dataset manifests, source metadata, and deterministic synthetic data used by BIOS Companion.

External datasets are never vendored into this repository. This package records provenance and
provides small reproducible development fixtures instead.

## HDF5 demo export

```bash
uv sync --group dev
uv run biosdata-export-demo data/derived/demo-trials.h5 --force
```

The generated store uses schema `bioscompanion.trials.v1` and can be served by
the API with `BIOS_HDF5_TRIAL_STORE=/absolute/path/to/demo-trials.h5`.

## Pennsieve inventory and cache

```bash
uv sync --group dev
uv run biosdata-pennsieve inventory
uv run biosdata-pennsieve download          # metadata/docs only
uv run biosdata-pennsieve download --include-large  # explicit 2.18 GB opt-in
```

The shared cache root defaults to `~/.cache/bios-companion` and can be overridden
with `BIOS_PENNSIEVE_CACHE`. Downloads are atomic, SHA-256-verified, and the
cache manifest never stores presigned URLs.
