# AGENTS.md — companion.bios.health

Independent open-source local-first workbench for vagus nerve stimulation data,
cardiac response analysis, neural biomarkers, and dose-response optimization.

## Structure

- `packages/apps/cross/tauri` — React + strict TypeScript + Vite scientific workbench in a thin Tauri shell.
- `packages/server/api` — FastAPI + Pydantic local analysis, report-export, experiment-journal, and background-job service.
- `packages/libs/python/bioscore` — pure signal-processing and dose-response logic.
- `packages/libs/python/biosdata` — dataset manifests, Pennsieve inventory/cache/index tooling, source-HDF5 normalization, HDF5 exchange stores, and deterministic demo data.
- `packages/landing` — Next.js static-export landing site.
- `assets/` — canonical branding sources and generated package assets.
- `scripts/` — curl/local installation entry points.
- `docs/` — numbered product/engineering documentation.

## Commands

```bash
pnpm install
pnpm dev              # turbo dev
pnpm lint && pnpm typecheck && pnpm test && pnpm build
pnpm screenshots      # deterministic landing + workbench captures
pnpm --filter @companion.bios.health/tauri e2e:fixtures  # regenerate committed API fixtures

cd packages/libs/python/bioscore && uv sync --group dev && uv run pytest
cd packages/server/api && uv sync --group dev && uv run pytest && uv run bios-api
cd packages/apps/cross/tauri && pnpm dev    # workbench on :1420
```

## Conventions

- pnpm workspace + Turborepo; TypeScript strict mode.
- Python uses uv, hatchling, ruff, pytest, and explicit type annotations.
- Keep scientific logic in `bioscore`; API code must remain a thin adapter except for explicit persistence/job orchestration boundaries.
- Keep rendering components separate from API transport code.
- The Tauri shell stays thin; no scientific logic belongs in Rust host code.
- Generated branding, icons, screenshots, and exported static assets must be regenerated rather than hand-edited.
- Do not add cloud authentication, telemetry, or account requirements to the local-first product.
- Raw source datasets are immutable. Derived caches must be regenerable.
- No medical, diagnostic, therapeutic, clinical dosing, or human personalization claims.
- No stimulation hardware control.
- Conventional Commits. Do not add AI attribution or co-author trailers.

## Validation

- Python: `uv run pytest`, `uv run ruff check .`, `uv run pyright` where configured.
- App/landing: `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`.
- Full local gate: `pnpm check` (or `make python-test` plus the pnpm checks).
