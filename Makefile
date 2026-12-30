.PHONY: install dev lint typecheck test build python-test api app web screenshots

install:
	pnpm install

dev:
	pnpm dev

lint:
	pnpm lint

typecheck:
	pnpm typecheck

test:
	pnpm test

build:
	pnpm build

python-test:
	cd packages/libs/python/bioscore && uv sync --group dev && uv run ruff format --check . && uv run ruff check . && uv run pyright && uv run pytest
	cd packages/libs/python/biosdata && uv sync --group dev && uv run ruff format --check . && uv run ruff check . && uv run pyright && uv run pytest
	cd packages/server/api && uv sync --group dev && uv run ruff format --check . && uv run ruff check . && uv run pyright && uv run pytest

api:
	cd packages/server/api && uv run bios-api

app:
	cd packages/apps/cross/tauri && pnpm dev

web: app

screenshots:
	pnpm screenshots
