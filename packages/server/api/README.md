# bios-api

Local FastAPI adapter over `bioscore` and `biosdata`.

The service is intentionally local-first. It exposes deterministic demo data without requiring the
multi-gigabyte external dataset, while keeping dataset provenance explicit.

Useful endpoints include trial summaries/details, dose-response matrices,
Bayesian-optimization proposals, deterministic search benchmarks,
`/api/export/trials.csv`, and `/api/export/report.json`. Set
`BIOS_HDF5_TRIAL_STORE` to load a schema-versioned local HDF5 trial store;
otherwise deterministic synthetic trials are generated in-process.
