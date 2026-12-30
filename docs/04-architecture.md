# 04 — Architecture

## Layers

```text
React/Tauri workbench ──► API client ──► FastAPI adapters ──► bioscore/biosdata
       │                                    │
       └── deterministic screenshot fixtures └── immutable HDF5 / derived caches
```

## Application package

`packages/apps/cross/tauri` is the single cross-platform application package.
It contains the shared React/Vite workbench under `src/` and the thin Tauri v2
host under `src-tauri/`; there are no separate `apps/web` or `apps/desktop`
implementations. Browser development uses port 1420, while `tauri dev` loads the
same dev server in the desktop shell.

## Python layering

- `bioscore` contains pure numerical logic: signal metrics, response matrices, Gaussian-process models, and optimization.
- `biosdata` contains dataset manifests and deterministic demo-data generation.
- `api` translates HTTP requests into `bioscore`/`biosdata` calls and serializes Pydantic response models.

## TypeScript layering

- `lib/api.ts` owns transport.
- `pages/` owns view composition.
- `components/` owns rendering.
- `App.tsx` owns page state and initial data loading.

## Generated artifacts

Canonical SVG branding lives in `assets/branding/svg/`. Raster icons, package
copies, Tauri icons, and screenshots are generated artifacts. Production
screenshots are captured by Playwright scripts from built artifacts; workbench
API traffic is routed to committed deterministic fixtures so captures do not
depend on a running Python service.

## Data policy

Source HDF5 files remain immutable. Derived representations must carry enough metadata to regenerate or invalidate them when source manifests change.
