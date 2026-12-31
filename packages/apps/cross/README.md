# packages/apps/cross — cross-platform applications

Applications that ship across desktop platforms from a single codebase.

| Path             | Framework                       | Application                              |
| ---------------- | ------------------------------- | ---------------------------------------- |
| [`tauri/`](tauri/) | React 19 + Vite + TypeScript in a thin Tauri v2 shell | BIOS Companion scientific workbench |

## tauri — scientific workbench

The Tauri application is the primary product surface: a React/strict-TypeScript
workbench for exploring vagus nerve stimulation datasets — dataset inventory
and Pennsieve operations, raw signal traces with episode annotations,
dose-response heatmaps and 3-D surfaces, the dose optimizer, benchmarking
tables and charts, and a methods transparency screen. Browser and desktop
builds share `src/`; the Rust host stays thin.

Key rules (see `tauri/AGENTS.md` for the full set):

- Keep rendering declarative: components visualize, `src/lib/` owns API
  transport, and no scientific logic enters the TypeScript layer or the Rust
  host.
- Generated screenshots in `tauri/screenshots/desktop/` and
  `tauri/screenshots/mobile/` are regenerated with `pnpm e2e:screenshots`
  (Playwright, deterministic), never hand-edited; committed API fixtures are
  refreshed with `pnpm e2e:fixtures`.
- Generated branding in `tauri/public/` comes from `assets/sync-assets.sh` —
  edit the masters in `assets/branding/svg/` instead.

```bash
cd tauri
pnpm dev                  # Vite dev server on :1420
pnpm test && pnpm lint && pnpm typecheck && pnpm build
pnpm tauri:dev            # desktop shell
```
