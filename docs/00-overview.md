# 00 — Overview

## Vision

BIOS Companion is an independent open-source workbench for exploring vagus nerve stimulation data, physiological responses, neural biomarkers, and dose-response optimization.

The first version is centered on the public CC-BY-4.0 BIOS/SPARC/Pennsieve porcine VNS dataset. It provides an inspectable local laboratory rather than a clinical product.

## Product principles

1. **Local-first.** Dataset indexing, analysis, visualization, reports, and optimization run locally.
2. **Immutable source data.** HDF5 source files are never modified; derived artifacts are regenerable.
3. **Transparent science.** Metrics and optimizer behavior are implemented in inspectable Python with references and limitations.
4. **Layered architecture.** Scientific logic, API transport, rendering, and desktop packaging are separate.
5. **Safety by scope.** No stimulation control, diagnosis, treatment recommendation, or human clinical claims.

## Target users

| Persona                    | Need                                                           |
| -------------------------- | -------------------------------------------------------------- |
| Neurotechnology researcher | Inspect VNS trials and dose-response structure                 |
| Biomedical data scientist  | Reproduce biomarker extraction and optimization experiments    |
| Student                    | Learn how stimulation parameters shape physiological responses |
| Open-source developer      | Build tools on open neural and physiological data              |

## Out of scope

- Medical device functionality
- Patient-specific dosing recommendations
- Control of stimulation hardware
- Diagnosis or treatment
- Claims of clinical validity
