# 09 — Full feature specification

This document is the complete v1 feature inventory for BIOS Companion. All v1 feature groups are implemented; the post-v1 exclusions below remain outside the completion promise.

## Feature groups

### 1. Dataset provenance and acquisition

**Purpose:** make the public BIOS/SPARC/Pennsieve dataset inspectable and reproducible without vendoring large data into the repository.

Features:

- Public dataset manifest with title, DOI, license, citation, species, modalities, and source URL.
- Recursive Pennsieve Discover inventory.
- Conservative metadata/documentation download mode.
- Explicit opt-in for multi-gigabyte primary/source neural recordings.
- Atomic `.part` downloads.
- SHA-256 verification, including Pennsieve digest encodings.
- Cache traversal protection.
- URL-free cache manifests.
- Cache status surfaced in the workbench.
- Cache location configurable through `BIOS_PENNSIEVE_CACHE`.

Acceptance criteria:

- Inventory and small metadata downloads work without large-data download.
- Large files are never downloaded accidentally.
- Interrupted downloads do not produce silent partial final files.
- The UI explains exactly which commands acquire metadata and large source data.

### 2. Pennsieve metadata normalization and indexing

**Purpose:** convert the cached public file tree into a local, queryable experiment index without loading multi-gigabyte neural arrays unnecessarily.

Features:

- Scan cached `files/primary/sub-*/subject-*.hdf5` files.
- Enumerate stimulation groups per subject without reading full signal arrays.
- Extract frequency, current, duration, pulse width, polarity, stimulation shape, array shapes, sample rates, and column names from HDF5 attrs/datasets.
- Normalize SPARC/Pennsieve tabular metadata from CSV records and XLSX workbook files where present.
- Produce a schema-versioned JSON index with source file size, SHA-256 where already known from cache inventory, trial counts, parameter ranges, metadata tables, and generation version.
- Persist the index under the Pennsieve cache metadata directory.
- Rebuild or inspect the index through a CLI and API endpoint.
- Expose subject and stimulation summaries in the workbench before any large conversion job is run.

Acceptance criteria:

- Indexing a large HDF5 file does not load full signal matrices into memory.
- Missing optional metadata degrades gracefully with explicit empty/unknown fields.
- Index output is deterministic apart from generation timestamps.
- Unit tests use small synthetic HDF5/XLSX/CSV fixtures and do not require the real dataset.

### 3. Canonical HDF5 trial-store exchange

**Purpose:** provide one immutable local representation for synthetic and normalized real trials.

Features:

- Schema-versioned HDF5 writer/reader.
- Compressed ECG and neural arrays.
- Required timing and stimulation fields.
- Optional protocol/provenance attrs.
- Deterministic demo export CLI.
- Explicit validation errors for missing files, unsupported schemas, missing groups, and empty stores.
- API loading through `BIOS_HDF5_TRIAL_STORE`.

Acceptance criteria:

- Round-trip tests preserve arrays and metadata.
- Invalid stores fail closed.
- The same API and UI operate on synthetic or normalized real stores.

### 4. Real source-HDF5 normalization

**Purpose:** convert public experiment-layout HDF5 files into canonical synchronized trials.

Features:

- Subject-layout and direct stimulation-layout discovery.
- Named matrix-column extraction.
- ECG column selection with `processed_ecg` preferred and `raw_ecg` fallback.
- Neural channel selection, default `record1`.
- Stimulation-onset detection from `stim_timing`.
- Polyphase resampling to a configurable shared target rate.
- Protocol/provenance attr preservation.
- Dry-run, trial-limit, overwrite-protection, and machine-readable CLI summary.

Acceptance criteria:

- Real subject files can be converted locally.
- Importer errors identify missing channels/columns explicitly.
- Resampling preserves expected sample counts within documented tolerance.
- Converted output loads through the canonical HDF5 boundary.

### 5. Long-running local job runner

**Purpose:** make multi-minute import/analysis operations visible and recoverable instead of blocking API requests.

Features:

- SQLite-backed local job table.
- Job kinds initially focused on `pennsieve-import`.
- States: queued, running, completed, failed, canceled.
- Created/started/finished timestamps.
- Input/output paths, target rate, channel selection, progress counters, error messages, and machine-readable result payload.
- Background worker thread inside the local API process.
- Endpoints to create, list, inspect, and cancel queued jobs.
- Dataset-page UI for selecting cached subject HDF5 files, starting imports, and monitoring job state.

Acceptance criteria:

- API remains responsive while a conversion is running.
- Job state survives process restart for queued/finished jobs; interrupted running jobs are marked failed on startup.
- Tests use small HDF5 fixtures and complete quickly.
- No cloud queue, account, or external worker is required.

### 6. Interactive synchronized signal inspection

**Purpose:** inspect dense physiological recordings efficiently.

Features:

- uPlot-based ECG and neural time-series viewers.
- X-axis drag zoom and double-click reset.
- synchronized time-window selection between ECG and neural charts.
- stimulation-onset marker.
- R-peak markers on ECG.
- visible downsampling notice.
- trial metadata and provenance panel.
- keyboard-accessible trial selector and reset controls.

Acceptance criteria:

- Large downsampled display arrays render smoothly.
- Both charts remain aligned in time units and zoom window.
- UI remains understandable when the API is unavailable.
- Unit tests cover component mounting/data preparation; browser screenshots cover rendered output.

### 7. Dose-response visualization

**Purpose:** distinguish observed measurements from model-interpolated response structure.

Features:

- Observed frequency × current cardiac heatmap.
- Observed neural-amplitude heatmap.
- Dense GP mean heatmap.
- Dense GP posterior-uncertainty heatmap.
- Dense expected-improvement acquisition heatmap.
- Plotly three-dimensional GP mean surface.
- Plotly three-dimensional uncertainty surface.
- Observed-grid overlay markers on 3D surfaces where supported.
- selected-cell drill-down with explicit units and model/observation labeling.

Acceptance criteria:

- Dense axes remain legible on desktop and scroll horizontally on mobile.
- Model surfaces are never labeled as experimental evidence.
- Plotly fallback/error state appears if WebGL or the library fails.
- Screenshots capture heatmap and 3D modes deterministically.

### 8. Offline optimization and benchmarking

**Purpose:** provide a safe offline sandbox for neural-dosing optimization ideas.

Features:

- Gaussian-process surrogate.
- Expected-improvement candidate proposal.
- Grid, seeded random, and GP benchmark strategies.
- No-repeat oracle evaluation.
- Simple-regret traces.
- Multi-seed robustness summaries.
- Seeded persistent optimization episodes.
- SQLite experiment journal.
- Experiment step CSV export.
- Benchmark CSV export.

Acceptance criteria:

- Demo oracle results are deterministic.
- GP outperforming grid on the demo benchmark remains regression-tested.
- Experiment journal entries are immutable and independently exportable.
- UI explicitly states that proposals are not stimulation-hardware commands.

### 9. Reports and reproducible artifacts

**Purpose:** share inspection results in open formats.

Features:

- Machine-readable JSON report.
- Trial-level CSV export.
- Benchmark-step CSV export.
- Optimization-step CSV export.
- Schema-versioned SVG report generated from chart specifications compatible with the OpenPlotters rendering model.
- Optional OpenPlotters Python renderer integration when `open-plotters` is installed locally; deterministic built-in SVG fallback otherwise, with `BIOS_REPORT_RENDERER=builtin` available as an explicit renderer pin.
- PDF report export generated locally with ReportLab vector drawing primitives; no browser, print service, or cloud renderer is required.
- Report includes provenance, safety boundary, dataset summary, trial metrics, dose-response figure, benchmark summary, and deterministic offline GP optimizer summary.

Acceptance criteria:

- SVG is self-contained and deterministic for the same input and renderer configuration.
- PDF generation does not require a cloud service.
- Report artifacts state that screenshots/fixtures are not experimental evidence when generated from demo data.
- Export endpoints return correct content types and filenames.

### 10. Educational anatomy and methods layer

**Purpose:** explain what the signals represent without overstating physiological interpretation.

Features:

- Local SVG vagus–heart pathway schematic.
- cervical vagus nerve, stimulation cuff, recording cuff, afferent/efferent direction, cardiac branches, and heart labels.
- method notes explaining indirect cardiac biomarkers and stimulation artifacts.
- links from signal/dose-response pages to interpretation guidance.
- no false anatomical precision or patient-specific inference.

Acceptance criteria:

- Anatomy renders offline with no external image dependency.
- Copy explicitly says the source dataset is porcine.
- The schematic is educational rather than a validation of the extraction method.

### 11. Application shell and installation

**Purpose:** make the workbench easy to run locally.

Features:

- One React/TypeScript/Vite workbench.
- Thin Tauri v2 shell.
- Static Next.js landing page.
- curl/local install scripts.
- Canonical branding and generated icons.
- deterministic production screenshot pipeline.

Acceptance criteria:

- Browser dev server runs on port 1420.
- Desktop bundle builds locally.
- Screenshots do not require a running API.
- No telemetry, accounts, or cloud dependency.

### 12. Safety and scope controls

**Purpose:** keep the product clearly research-only.

Features:

- visible non-medical-device disclaimer.
- no stimulation-hardware control.
- no human dosing recommendation language.
- synthetic/demo data clearly labeled.
- porcine source-data provenance visible.
- uncertainty and surrogate-model limitations visible.

Acceptance criteria:

- Every optimization or surface interpretation view contains a research-only warning.
- README, landing page, reports, and API report payload repeat the boundary.

## Explicitly post-v1

The following are not part of the v1 completion promise:

- live hardware acquisition or stimulation control
- clinical validation or human personalization
- cloud collaboration, accounts, or telemetry
- automated peer-reviewed validation of neural biomarkers
- non-contact physiological measurement
- voice annotation
