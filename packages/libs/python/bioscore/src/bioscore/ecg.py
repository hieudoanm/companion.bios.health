"""ECG peak detection and stimulation-response metrics."""

from dataclasses import asdict, dataclass

import numpy as np
from scipy.signal import find_peaks


@dataclass(frozen=True)
class ECGAnalysis:
    """Summary of ECG response around a stimulation event."""

    r_peaks: list[int]
    instantaneous_rate_bpm: list[float]
    pre_rate_bpm: float
    post_rate_bpm: float
    delta_bpm: float
    relative_delta: float
    minimum_rate_bpm: float
    maximum_rate_bpm: float
    peak_count: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def detect_r_peaks(
    samples: np.ndarray,
    sample_rate_hz: float,
    *,
    min_peak_distance_s: float = 0.35,
    prominence: float | None = None,
) -> np.ndarray:
    """Detect positive R peaks using conservative distance and prominence constraints.

    This is intentionally transparent and lightweight. It is suitable for clean research ECG
    snippets and synthetic development data, not as a validated clinical arrhythmia detector.
    """

    values = np.asarray(samples, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("samples must be a non-empty one-dimensional array")
    if sample_rate_hz <= 0:
        raise ValueError("sample_rate_hz must be positive")

    distance = max(1, int(round(min_peak_distance_s * sample_rate_hz)))
    if prominence is None:
        prominence = max(float(np.std(values)) * 2.0, 1e-9)
    peaks, _ = find_peaks(values, distance=distance, prominence=prominence)
    return peaks.astype(int)


def instantaneous_rate_bpm(peaks: np.ndarray, sample_rate_hz: float) -> np.ndarray:
    """Convert R-peak sample indices to instantaneous rates at each interval boundary."""

    indices = np.asarray(peaks, dtype=np.float64)
    if indices.size < 2:
        return np.array([], dtype=np.float64)
    intervals_s = np.diff(indices) / sample_rate_hz
    valid = intervals_s > 0
    return np.where(valid, 60.0 / np.where(valid, intervals_s, 1.0), np.nan)


def _window_mean_rate(
    peaks_s: np.ndarray,
    rates: np.ndarray,
    start_s: float,
    end_s: float,
) -> float:
    """Estimate mean rate from RR intervals whose midpoint falls in the window."""

    if end_s <= start_s:
        return float("nan")
    if peaks_s.size >= 2 and rates.size:
        midpoints = (peaks_s[:-1] + peaks_s[1:]) / 2.0
        selected = rates[(midpoints >= start_s) & (midpoints < end_s)]
        if selected.size:
            return float(np.nanmean(selected))
    duration = end_s - start_s
    count = int(np.count_nonzero((peaks_s >= start_s) & (peaks_s < end_s)))
    if count == 0:
        return float("nan")
    return count * 60.0 / duration


def analyze_ecg_response(
    samples: np.ndarray,
    sample_rate_hz: float,
    stimulation_onset_s: float,
    *,
    pre_window_s: float = 5.0,
    post_window_s: float = 10.0,
) -> ECGAnalysis:
    """Analyze heart-rate response around a stimulation onset."""

    peaks = detect_r_peaks(samples, sample_rate_hz)
    if peaks.size < 2:
        raise ValueError("at least two R peaks are required")
    rates = instantaneous_rate_bpm(peaks, sample_rate_hz)
    peaks_s = peaks / sample_rate_hz

    pre_start = max(0.0, stimulation_onset_s - pre_window_s)
    post_end = min(len(samples) / sample_rate_hz, stimulation_onset_s + post_window_s)
    pre = _window_mean_rate(peaks_s, rates, pre_start, stimulation_onset_s)
    post = _window_mean_rate(peaks_s, rates, stimulation_onset_s, post_end)
    delta = post - pre
    relative = delta / pre if pre and not np.isnan(pre) else float("nan")

    return ECGAnalysis(
        r_peaks=peaks.tolist(),
        instantaneous_rate_bpm=[float(x) for x in rates],
        pre_rate_bpm=float(pre),
        post_rate_bpm=float(post),
        delta_bpm=float(delta),
        relative_delta=float(relative),
        minimum_rate_bpm=float(np.nanmin(rates)),
        maximum_rate_bpm=float(np.nanmax(rates)),
        peak_count=int(peaks.size),
    )
