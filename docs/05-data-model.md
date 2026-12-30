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
