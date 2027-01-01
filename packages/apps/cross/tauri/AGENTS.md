# AGENTS.md — @companion.bios.health/tauri

React 19 + Vite + TypeScript scientific workbench wrapped in a thin Tauri v2
shell. This is the only application package; browser and desktop builds share
`src/`.

## Structure

- `src/App.tsx` — top-level navigation and page composition.
- `src/pages/` — dataset, signals, dose-response, optimizer, benchmark, and methods screens.
- `src/components/` — reusable visual components; keep rendering declarative.
- `src/lib/` — API access and formatting helpers.
- `src-tauri/` — thin Tauri host; generated `gen/` and `target/` are ignored.
- `scripts/tauri-mobile-orient.mjs` — post-init mobile orientation patch.
- `e2e/` — deterministic Playwright production screenshot capture.
- `screenshots/desktop/` and `screenshots/mobile/` — generated screenshots
  split by form factor; do not hand-edit.
- `public/` — generated branding copies synced by `assets/sync-assets.sh`.

## Commands

```bash
pnpm dev                  # Vite dev server on :1420
pnpm build                # tsc + vite production build -> dist/
pnpm test                 # Vitest unit tests
pnpm lint && pnpm typecheck
pnpm e2e:screenshots      # after pnpm build
pnpm tauri:dev            # Tauri desktop shell
```

## Conventions

- Keep the shell thin; scientific logic belongs in the Python `bioscore` and
  `biosdata` libraries, not in Rust or QML-like host code.
- UI state should remain transparent and local. Do not add accounts,
  analytics, telemetry, or cloud dependencies.
- Dense interactive traces use uPlot. Plotly is reserved for lazily loaded 3D
  surrogate surfaces; observed evidence remains distinguishable and lightweight
  SVG is preferred for static charts/reports.
- API reads must tolerate an unavailable local service and keep the interface
  understandable rather than crashing.
- Screenshot captures must remain deterministic by routing API requests to
  committed fixtures.

## Validation

`pnpm lint`, `pnpm typecheck`, `pnpm test`, and `pnpm build` from this package.
Rust shell changes also need `cargo fmt --check` and `cargo clippy` in
`src-tauri` when a Rust toolchain is available.
