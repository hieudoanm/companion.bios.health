# 05 — Data model

## Trial

A stimulation trial is the core unit of analysis:

- subject identifier
- trial identifier
- stimulation frequency in Hz
- stimulation current in mA
- pulse duration in microseconds
- sample rate in Hz
- neural-channel samples
- ECG samples
- stimulation onset in samples or seconds

## Biomarkers

Initial derived biomarkers:

- pre-stimulation heart rate
- post-stimulation heart rate
- absolute and relative heart-rate response
- minimum/maximum instantaneous heart rate
- evoked neural-response amplitude
- evoked neural-response latency

## Response surface

A response surface is a grid indexed by stimulation frequency and current. Each cell aggregates one or more trials and stores cardiac response, neural response, trial count, and uncertainty where available.

## HDF5 trial store

The local exchange schema is `bioscompanion.trials.v1`. Each trial group stores
subject/trial identifiers, frequency, current, sample rate, stimulation onset,
and compressed `ecg` and `neural` arrays. Stores are validated on load and are
intended to be regenerable derived artifacts, not mutable databases.

## Benchmark episode

A benchmark episode treats the response grid as an offline oracle. Each step
records the selected frequency/current cell, observed response, best response
so far, best parameters so far, and simple regret relative to the true grid
optimum. Strategies never evaluate the same cell twice within an episode.
Multi-seed reports aggregate episodes by success rate, mean final regret,
mean evaluations to optimum among successful episodes, and mean regret curve.

## Pennsieve cache manifest

The cache manifest schema is `bioscompanion.pennsieve-cache.v1`. It records
dataset/version identifiers, file count, total bytes, cache-relative local
paths, sizes, SHA-256 values, and reuse status. It intentionally excludes
presigned URLs. Raw files live under
`<cache>/pennsieve-349/version-1/raw/`; inventory and cache metadata live under
`<cache>/pennsieve-349/version-1/metadata/`.
