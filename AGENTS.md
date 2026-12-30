# AGENTS.md — companion.bios.health

Independent open-source local-first workbench for vagus nerve stimulation data,
cardiac response analysis, neural biomarkers, and dose-response optimization.

## Structure

- `packages/apps/web` — React + strict TypeScript + Vite scientific workbench.
- `packages/apps/desktop` — Tauri desktop shell scaffold.
- `packages/server/api` — FastAPI + Pydantic local analysis service.
- `packages/libs/python/bioscore` — pure signal-processing and dose-response logic.
- `packages/libs/python/biosdata` — dataset manifests and deterministic demo data.
- `packages/landing` — Next.js static-export landing site.
- `docs/` — numbered product/engineering documentation.

## Commands

```bash
pnpm install
pnpm dev              # turbo dev
pnpm lint && pnpm typecheck && pnpm test && pnpm build

cd packages/libs/python/bioscore && uv sync --group dev && uv run pytest
cd packages/server/api && uv sync --group dev && uv run pytest && uv run bios-api
```

## Conventions

- pnpm workspace + Turborepo; TypeScript strict mode.
- Python uses uv, hatchling, ruff, pytest, and explicit type annotations.
- Keep scientific logic in `bioscore`; API code must remain a thin adapter.
- Keep rendering components separate from API transport code.
- Do not add cloud authentication, telemetry, or account requirements to the local-first product.
- Raw source datasets are immutable. Derived caches must be regenerable.
- No medical, diagnostic, therapeutic, clinical dosing, or human personalization claims.
- No stimulation hardware control.
- Conventional Commits. Do not add AI attribution or co-author trailers.

## Validation

- Python: `uv run pytest`, `uv run ruff check .`, `uv run pyright` where configured.
- Web/landing: `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`.
