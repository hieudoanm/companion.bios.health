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

## Real Pennsieve HDF5 import

After downloading the large primary source payloads, normalize one subject-level
source file into the canonical exchange schema:

```bash
uv run biosdata-import-pennsieve \
  ~/.cache/bios-companion/pennsieve-349/version-1/raw/files/primary/sub-2/subject-2.hdf5 \
  /tmp/bios-pennsieve-subject-2-5khz.h5 --force
```

The importer discovers stimulation groups containing `ecg` and `neural` datasets,
reads named matrix columns, selects `processed_ecg` with `raw_ecg` fallback,
detects onset from `stim_timing`, resamples to a shared target rate (5 kHz by
default), and preserves protocol/provenance attrs. Use `--dry-run --max-trials 2`
for validation without writing output.

## Shallow Pennsieve index

```bash
uv run biosdata-pennsieve-index
```

The index scans cached subject HDF5 structure without loading large signal arrays, normalizes cached CSV/XLSX metadata where present, and writes `pennsieve-index.json` under the cache metadata directory. It is intended for experiment discovery before running explicit background conversion jobs.
