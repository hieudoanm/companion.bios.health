# 05 — Data model

## Trial

A stimulation trial is the core unit of analysis:

- subject identifier
- trial identifier
- stimulation frequency in Hz
- stimulation current in mA
- sample rate in Hz
- neural-channel samples
- ECG samples
- stimulation onset in samples or seconds

Optional normalized-provenance fields include stimulation duration, pulse width,
polarity, stimulation shape, selected neural channel, selected ECG column,
source trial identifier, source path, and original ECG/neural sampling rates.

## Biomarkers

Initial derived biomarkers:

- pre-stimulation heart rate
- post-stimulation heart rate
- absolute and relative heart-rate response
- minimum/maximum instantaneous heart rate
- evoked neural-response amplitude
- evoked neural-response latency

## Observed response grid

An observed response grid is indexed by stimulation frequency and current. Each
cell aggregates one or more trials and stores cardiac response, neural response,
trial count, and uncertainty where available.

## Gaussian-process response surface

The visualization surface schema is `bioscompanion.response-surface.v1`. It is
a dense frequency × current interpolation derived from the finite observed
oracle and stores row-major matrices for:

- GP posterior mean cardiac response in bpm
- GP posterior standard deviation in bpm
- expected-improvement acquisition value

This is a model visualization, not an observed experimental measurement grid.

## HDF5 trial store

The local exchange schema is `bioscompanion.trials.v1`. Each trial group stores
subject/trial identifiers, frequency, current, sample rate, stimulation onset,
optional protocol/provenance attrs, and compressed `ecg` and `neural` arrays.
Stores are validated on load and are intended to be regenerable derived
artifacts, not mutable databases.

## Benchmark episode

A benchmark episode treats the response grid as an offline oracle. Each step
records the selected frequency/current cell, observed response, best response
so far, best parameters so far, and simple regret relative to the true grid
optimum. Strategies never evaluate the same cell twice within an episode.
Multi-seed reports aggregate episodes by success rate, mean final regret,
mean evaluations to optimum among successful episodes, and mean regret curve.

## Optimization experiment episode

The persistent episode schema is `bioscompanion.optimization-episode.v1`. It
records the objective, budget, maximize direction, optional seed, final best
oracle response/parameters, evaluations-to-best, final simple regret, and every
step. Later steps include predictive mean, predictive standard deviation, and
acquisition value measured before the selected oracle cell is revealed. Initial
seed evaluations have no predictive metadata because no surrogate has yet been
fit.

## Experiment journal database

The SQLite journal stores experiment identifier, creation timestamp, kind,
status, budget, seed, best response/parameters, final regret, and immutable JSON
payload. It is local application state and can be deleted without affecting
source datasets; individual exported CSV/JSON artifacts are the durable sharing
format.

## Pennsieve cache manifest

The cache manifest schema is `bioscompanion.pennsieve-cache.v1`. It records
dataset/version identifiers, file count, total bytes, cache-relative local
paths, sizes, SHA-256 values, and reuse status. It intentionally excludes
presigned URLs. Raw files live under
`<cache>/pennsieve-349/version-1/raw/`; inventory and cache metadata live under
`<cache>/pennsieve-349/version-1/metadata/`.
