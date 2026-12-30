"""Evoked neural-response measurements."""

from dataclasses import asdict, dataclass

import numpy as np


@dataclass(frozen=True)
class NeuralResponse:
    """Simple evoked-response amplitude and latency summary."""

    amplitude: float
    latency_ms: float
    baseline_mean: float
    baseline_std: float
    signal_to_baseline: float
    window_start_ms: float
    window_end_ms: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def analyze_evoked_response(
    samples: np.ndarray,
    sample_rate_hz: float,
    stimulation_onset_s: float,
    *,
    response_window_ms: tuple[float, float] = (2.0, 15.0),
    baseline_window_ms: float = 5.0,
) -> NeuralResponse:
    """Measure peak absolute evoked response in a post-stimulation window.

    The method deliberately returns descriptive features rather than claiming fiber-type
    identification. Stimulation artifacts and electrode geometry must be considered separately.
    """

    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("samples must be a non-empty one-dimensional array")
    if sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be positive")

    onset = int(round(stimulation_onset_s * sample_rate_hz))
    start_ms, end_ms = response_window_ms
    start_offset = max(0, int(round(start_ms * sample_rate_hz / 1000.0)))
    end_offset = max(start_offset + 1, int(round(end_ms * sample_rate_hz / 1000.0)))
    start = onset + start_offset
    end = onset + end_offset
    baseline_start = max(0, onset - int(round(baseline_window_ms * sample_rate_hz / 1000.0)))

    baseline = values[baseline_start:onset]
    if baseline.size == 0:
        raise ValueError("baseline window is empty")
    window = values[min(start, values.size) : min(end, values.size)]
    if window.size == 0:
        raise ValueError("response window is empty")

    baseline_mean = float(np.mean(baseline))
    baseline_std = max(float(np.std(baseline)), 1e-12)
    centered = window - baseline_mean
    peak_index = int(np.argmax(np.abs(centered)))
    amplitude = float(centered[peak_index])
    latency_ms = start_ms + peak_index * 1000.0 / sample_rate_hz

    return NeuralResponse(
        amplitude=amplitude,
        latency_ms=float(latency_ms),
        baseline_mean=baseline_mean,
        baseline_std=baseline_std,
        signal_to_baseline=float(abs(amplitude) / baseline_std),
        window_start_ms=float(start_ms),
        window_end_ms=float(end_ms),
    )
