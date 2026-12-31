# bios-api

Local FastAPI adapter over `bioscore` and `biosdata`.

The service is intentionally local-first. It exposes deterministic demo data without requiring the
multi-gigabyte external dataset, while keeping dataset provenance explicit.

Useful endpoints include trial summaries/details, observed dose-response matrices,
GP-interpolated response surfaces, Bayesian-optimization proposals, persistent
optimization-experiment journal entries, deterministic single- and multi-seed
search benchmarks, Pennsieve cache status, `/api/export/trials.csv`,
`/api/export/benchmarks.csv`, and `/api/export/report.json`. Set
`BIOS_HDF5_TRIAL_STORE` to load a schema-versioned local HDF5 trial store;
otherwise deterministic synthetic trials are generated in-process. Set
`BIOS_EXPERIMENT_DB` to isolate the SQLite experiment journal.
