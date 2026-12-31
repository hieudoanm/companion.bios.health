# packages/libs — libraries

Shared libraries that carry the product's scientific and data logic. Application
packages (`apps/`, `server/`) compose these libraries; they never reimplement
them, and libraries never depend on applications.

| Path                 | Language | Purpose                                                       |
| -------------------- | -------- | ------------------------------------------------------------- |
| [`python/`](python/) | Python   | Scientific core (`bioscore`) and dataset tooling (`biosdata`) |

## Rules for every library here

- **No dependencies on application packages** — the dependency arrow points
  strictly downward: apps → server → libs.
- **Deterministic and inspectable** — seeded behavior is reproducible; outputs
  are plain typed structures that tests and reviewers can reason about.
- **Honest science** — no medical, diagnostic, therapeutic, clinical dosing,
  or human personalization claims in any API surface or documentation.
- **Immutable sources, regenerable caches** — raw datasets are never mutated;
  anything derived can be rebuilt.
