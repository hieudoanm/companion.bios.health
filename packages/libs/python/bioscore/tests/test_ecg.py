import numpy as np
import pytest

from bioscore.ecg import analyze_ecg_response, detect_r_peaks


def synthetic_ecg(rate_bpm: float = 90.0, duration_s: float = 20.0, sample_rate: float = 500.0):
    count = int(duration_s * sample_rate)
    samples = np.zeros(count)
    interval = 60.0 / rate_bpm
    beat_times = np.arange(1.0, duration_s - 1.0, interval)
    time = np.arange(count) / sample_rate
    for beat in beat_times:
        samples += 1.8 * np.exp(-0.5 * ((time - beat) / 0.012) ** 2)
        samples += 0.25 * np.exp(-0.5 * ((time - beat - 0.25) / 0.06) ** 2)
    samples += np.random.default_rng(1).normal(0, 0.01, count)
    return samples, sample_rate


def test_detect_r_peaks() -> None:
    samples, sample_rate = synthetic_ecg()
    peaks = detect_r_peaks(samples, sample_rate)
    assert peaks.size >= 20
    intervals = np.diff(peaks) / sample_rate
    assert np.mean(intervals) == pytest.approx(60.0 / 90.0, rel=0.1)


def test_analyze_ecg_response() -> None:
    samples, sample_rate = synthetic_ecg(duration_s=30.0)
    analysis = analyze_ecg_response(samples, sample_rate, 15.0)
    assert analysis.peak_count > 30
    assert analysis.pre_rate_bpm == pytest.approx(90.0, rel=0.1)
    assert analysis.post_rate_bpm == pytest.approx(90.0, rel=0.1)
