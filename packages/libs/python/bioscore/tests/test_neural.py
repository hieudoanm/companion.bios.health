import numpy as np
import pytest

from bioscore.neural import analyze_evoked_response


def test_analyze_evoked_response_finds_peak() -> None:
    sample_rate = 10_000.0
    samples = np.random.default_rng(2).normal(0, 0.01, 20_000)
    onset_s = 1.0
    latency_s = 0.006
    onset_index = int(onset_s * sample_rate)
    peak_index = onset_index + int(latency_s * sample_rate)
    samples[peak_index] += 1.2

    result = analyze_evoked_response(samples, sample_rate, onset_s)

    assert result.amplitude == pytest.approx(1.2, abs=0.03)
    assert result.latency_ms == pytest.approx(6.0, abs=0.2)
    assert result.signal_to_baseline > 10
