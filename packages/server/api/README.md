# bios-api

Local FastAPI adapter over `bioscore` and `biosdata`.

The service is intentionally local-first. It exposes deterministic demo data without requiring the
multi-gigabyte external dataset, while keeping dataset provenance explicit.

Useful endpoints include trial summaries/details, dose-response matrices,
Bayesian-optimization proposals, deterministic single- and multi-seed search benchmarks,
Pennsieve cache status, `/api/export/trials.csv`, `/api/export/benchmarks.csv`,
and `/api/export/report.json`. Set
`BIOS_HDF5_TRIAL_STORE` to load a schema-versioned local HDF5 trial store;
otherwise deterministic synthetic trials are generated in-process.
