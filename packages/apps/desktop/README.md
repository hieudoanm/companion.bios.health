# BIOS Companion desktop shell

Tauri packaging scaffold for the React workbench. The active application code currently lives in
`packages/apps/web`; this directory will become the desktop shell once the web workbench stabilizes.

Planned command layout:

```bash
cd packages/apps/web && pnpm build
cd packages/apps/desktop/src-tauri && cargo run
```
