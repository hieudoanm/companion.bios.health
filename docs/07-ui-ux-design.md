# 07 — UI/UX design

The workbench is a compact scientific instrument rather than a consumer health app.

## Views

1. **Dataset** — provenance, license, subject/trial counts, acquisition cache, shallow Pennsieve index, background import-job launcher/monitor, source status, and CSV/JSON/SVG/PDF exports.
2. **Signals** — trial selector, stimulation/provenance metadata, synchronized interactive uPlot neural/ECG traces, x-axis zoom, stimulation onset, R peaks, and extracted metrics.
3. **Dose response** — observed cardiac/neural heatmaps, dense GP mean/uncertainty/acquisition heatmaps, and lazy-loaded Plotly 3D GP mean/uncertainty surfaces with explicit observed-versus-model labeling.
4. **Optimizer** — observed samples, predicted next-dose proposal, persistent offline episode summary, oracle/best-so-far chart, prediction trace, experiment-journal list, and CSV step export.
5. **Benchmarks** — offline search-strategy comparison, multi-seed robustness cards, mean/simple-regret charts, evaluation traces, and CSV/JSON export links.
6. **Methods** — educational porcine vagus–heart schematic, interpretation cautions, stimulation-artifact guidance, uncertainty explanation, and safety boundary.

## Visual system

The interface follows a monochrome black-and-white instrument aesthetic. Text,
panels, controls, heatmaps, curves, and scientific surfaces use grayscale only;
when several data series must be distinguished, line width, dash pattern, marker
shape, labels, and intensity carry the difference instead of categorical hues.
Chromatic color is reserved for semantic status:

- `info` — informational annotations such as stimulation onset and in-progress states.
- `success` — completed operations.
- `warning` — methodological cautions, unavailable renderers, and interrupted states.
- `error` — failures and unavailable local services.

Heatmaps use white intensity for magnitude. Sign is printed explicitly in each
cell rather than encoded by hue, keeping diverging cardiac-response surfaces
monochrome and print-safe.

## Principles

- Dense but legible scientific layout.
- Explicit units on every axis and metric.
- Uncertainty is shown adjacent to surrogate-model output rather than hidden in prose.
- Observed experimental measurements are visually distinguished from model-interpolated surfaces.
- Signal quality and methodological warnings visible next to measurements.
- No health-score gamification or patient-facing language.
