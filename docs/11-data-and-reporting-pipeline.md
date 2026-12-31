# 11 — Data and reporting pipeline

## Pipeline overview

```text
Pennsieve Discover
  → immutable raw cache
  → shallow experiment index
  → explicit background normalization jobs
  → canonical bioscompanion.trials.v1 HDF5
  → signal/biomarker analysis
  → observed response grids
  → GP surfaces and offline optimization
  → CSV/JSON/SVG/PDF artifacts
```

## Stage responsibilities

### Raw cache

The raw cache is the only place where externally downloaded source files live. It is content-verified and immutable after download. Presigned URLs are never persisted.

### Shallow experiment index

The index reads HDF5 structure, attrs, shapes, column names, and small metadata tables without loading large arrays. It answers:

- which subjects are cached
- which stimulation groups exist
- which parameter combinations are represented
- which channels/columns are available
- whether source metadata is missing or malformed

### Normalization jobs

Normalization is potentially expensive and therefore runs as a background job. Jobs produce canonical trial-store HDF5 files and machine-readable result payloads. They never mutate source files.

### Canonical trial store

The trial store is the boundary consumed by analysis. It stores synchronized ECG/neural arrays at one derived sample rate plus required timing fields and optional provenance.

### Analysis

`bioscore` computes transparent ECG and neural-response metrics. The API is a thin adapter and must not hide scientific logic in HTTP code.

### Surfaces and optimization

Observed grids are built only from extracted measurements. Gaussian-process surfaces are model interpolations and must be labeled as such. Offline optimization treats a local grid as an oracle; it never controls hardware.

### Reports

Reports are derived artifacts. JSON and CSV are canonical machine-readable forms. SVG/PDF are presentation forms and must embed enough provenance and safety language to be interpreted outside the application.

## Index schema

Schema: `bioscompanion.pennsieve-index.v1`

Required top-level fields:

- `schema_version`
- `dataset_id`
- `version_id`
- `generated_at`
- `cache_root`
- `subjects`
- `metadata_tables`
- `warnings`

Subject entries contain:

- `subject_id`
- `source_path`
- `file_size_bytes`
- `sha256` when available from cache inventory
- `stimulation_count`
- frequency/current ranges
- stimulation entries with attrs, shapes, rates, and column names

## Report schema

Schema: `bioscompanion.visual-report.v1`

Required content:

- report title and source-report fingerprint
- dataset citation/license/provenance
- safety boundary and evidence/validation boundary
- active trial-source description
- trial counts and parameter ranges
- strongest observed response
- dose-response chart specification and rendered figure
- benchmark robustness summary
- deterministic offline GP optimizer summary

## OpenPlotters integration policy

OpenPlotters is the preferred deterministic SVG rendering model. Because the Python package is not yet a portable PyPI dependency of this repository, the report pipeline must:

1. build OpenPlotters-compatible JSON chart specifications;
2. use `plotters.render` when the local Python environment provides it and `BIOS_REPORT_RENDERER` is not forcing the built-in path;
3. otherwise use the built-in deterministic SVG renderer;
4. record which renderer produced each artifact.

This keeps the core product installable while preserving a direct integration path for OpenPlotters development builds. Setting `BIOS_REPORT_RENDERER=builtin` (or `fallback`/`deterministic`) forces the built-in renderer; deterministic screenshot fixtures use that setting so they do not depend on whether a development machine has OpenPlotters installed.
