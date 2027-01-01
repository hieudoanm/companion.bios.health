# @companion.bios.health/tauri

React 19 + Vite + TypeScript scientific workbench wrapped in a thin Tauri v2
shell. This package is the single cross-platform application target for the
project; there is no separate desktop or web app package.

## Commands

```bash
pnpm dev                  # Vite dev server on :1420
pnpm build                # typecheck + production Vite build
pnpm lint && pnpm typecheck && pnpm test
pnpm tauri:dev            # desktop shell
pnpm e2e:fixtures          # regenerate API fixtures through the real service
pnpm e2e:screenshots      # deterministic production screenshots
```

The UI expects the local FastAPI service on `http://127.0.0.1:8000` unless
`VITE_BIOS_API_URL` overrides it. It includes dataset, signals, dose-response,
optimizer, benchmark, and methods views with acquisition-cache status, shallow
Pennsieve indexing, background import-job controls, interactive synchronized
uPlot traces, dense GP mean/uncertainty/acquisition heatmaps, lazy-loaded Plotly
3D surfaces, persistent experiment evidence, educational anatomy, and
CSV/JSON/SVG/PDF export links. Screenshot captures intercept API requests with
committed fixtures, so they do not require the Python service. Generated images
are split into `screenshots/desktop/` and `screenshots/mobile/`; the
`-desktop`/`-mobile` suffix is intentionally omitted inside those directories.

The interface is intentionally monochrome. Grayscale intensity, dash patterns,
markers, labels, and typography distinguish scientific data; chromatic color is
reserved for semantic `info`, `success`, `warning`, and `error` states.

Desktop screenshot filenames are numbered sequentially `00`–`24`; mobile images
are numbered `00`–`15`. The screenshot script removes stale generated PNGs in
those two output directories before recapturing.

Mobile initialization commands follow the fleet-wide `cross/tauri` convention,
but mobile packaging is not yet a supported product surface.
