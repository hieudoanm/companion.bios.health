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
