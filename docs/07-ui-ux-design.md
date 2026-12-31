# 07 — UI/UX design

The workbench is a compact scientific instrument rather than a consumer health app.

## Views

1. **Dataset** — provenance, license, subject/trial counts, parameter ranges, Pennsieve acquisition-cache status, cache path, and acquisition commands.
2. **Signals** — trial selector, stimulation/provenance metadata, synchronized neural/ECG traces, R peaks, and extracted metrics.
3. **Dose response** — observed cardiac and neural frequency × current heatmaps plus dense GP mean, posterior-uncertainty, and expected-improvement acquisition surfaces with selected-cell drill-down.
4. **Optimizer** — observed samples, predicted next-dose proposal, persistent offline episode summary, oracle/best-so-far chart, prediction trace, experiment-journal list, and CSV step export.
5. **Benchmarks** — offline search-strategy comparison, multi-seed robustness cards, mean/simple-regret charts, evaluation traces, and CSV/JSON export links.

## Principles

- Dense but legible scientific layout.
- Explicit units on every axis and metric.
- Uncertainty is shown adjacent to surrogate-model output rather than hidden in prose.
- Observed experimental measurements are visually distinguished from model-interpolated surfaces.
- Signal quality and methodological warnings visible next to measurements.
- No health-score gamification or patient-facing language.
