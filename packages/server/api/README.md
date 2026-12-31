# bios-api

Local FastAPI adapter over `bioscore` and `biosdata`.

The service is intentionally local-first. It exposes deterministic demo data without requiring the
multi-gigabyte external dataset, while keeping dataset provenance explicit.

Useful endpoints include trial summaries/details, observed dose-response matrices,
GP-interpolated response surfaces, Bayesian-optimization proposals, persistent
optimization-experiment journal entries, deterministic single- and multi-seed
search benchmarks, Pennsieve cache/index/file discovery, long-running import-job
creation/monitoring/cancellation, `/api/export/trials.csv`,
`/api/export/benchmarks.csv`, and JSON/SVG/PDF report exports. Set
`BIOS_HDF5_TRIAL_STORE` to load a schema-versioned local HDF5 trial store;
otherwise deterministic synthetic trials are generated in-process. Set
`BIOS_EXPERIMENT_DB` to isolate the SQLite experiment journal and `BIOS_JOB_DB`
to isolate the SQLite background-job database. SVG reports use a locally installed
`plotters` package when available; set `BIOS_REPORT_RENDERER=builtin` to force the
deterministic built-in renderer (the screenshot-fixture generator does this).
