# 04 — Architecture

## Layers

```text
React workbench ──► API client ──► FastAPI adapters ──► bioscore/biosdata
       │                                    │
       └── static demo fallback             └── immutable HDF5 / derived caches
```

## Python layering

- `bioscore` contains pure numerical logic: signal metrics, response matrices, Gaussian-process models, and optimization.
- `biosdata` contains dataset manifests and deterministic demo-data generation.
- `api` translates HTTP requests into `bioscore`/`biosdata` calls and serializes Pydantic response models.

## TypeScript layering

- `lib/api.ts` owns transport.
- `lib/demo.ts` owns small browser-only fallback data.
- `components/` owns rendering.
- `App.tsx` owns page state.

## Data policy

Source HDF5 files remain immutable. Derived representations must carry enough metadata to regenerate or invalidate them when source manifests change.
