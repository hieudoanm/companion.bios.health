"""Deterministic synthetic VNS trials for development and tests."""

from dataclasses import dataclass
from functools import lru_cache

import numpy as np


@dataclass(frozen=True)
class TrialRecording:
    """Canonical local synchronized trial representation.

    The arrays share one derived sample rate and time origin. Optional source
    metadata preserves provenance and stimulation parameters without making the
    local schema specific to one external archive layout.
    """

    subject_id: str
    trial_id: str
    frequency_hz: float
    current_ma: float
    sample_rate_hz: float
    stimulation_onset_s: float
    neural: np.ndarray
    ecg: np.ndarray
    stimulation_duration_s: float | None = None
    pulse_width_us: float | None = None
    polarity: str | None = None
    stim_shape: str | None = None
    neural_channel: str | None = None
    ecg_column: str | None = None
    source_trial_id: str | None = None
    source_path: str | None = None
    source_ecg_sample_rate_hz: float | None = None
    source_neural_sample_rate_hz: float | None = None


SyntheticTrial = TrialRecording


def _response_magnitude(frequency_hz: float, current_ma: float, subject_shift: float) -> float:
    frequency_response = np.exp(-0.5 * ((frequency_hz - 16.0) / 9.0) ** 2)
    current_response = 1.0 - np.exp(-max(current_ma, 0.0) / 0.8)
    return 34.0 * frequency_response * current_response + subject_shift


def _make_ecg(
    rng: np.random.Generator,
    sample_rate: float,
    duration_s: float,
    onset_s: float,
    magnitude_bpm: float,
) -> np.ndarray:
    baseline_bpm = 92.0 + rng.normal(0.0, 1.0)
    beat_times: list[float] = []
    t = 0.8
    while t < duration_s - 0.4:
        beat_times.append(t)
        if onset_s <= t < onset_s + 8.0:
            phase = min((t - onset_s) / 3.0, 1.0)
            rate = baseline_bpm - magnitude_bpm * phase
        elif onset_s + 8.0 <= t < onset_s + 15.0:
            recovery = (t - onset_s - 8.0) / 7.0
            rate = baseline_bpm - magnitude_bpm * (1.0 - recovery)
        else:
            rate = baseline_bpm
        t += 60.0 / max(rate, 35.0)

    time = np.arange(int(duration_s * sample_rate)) / sample_rate
    ecg = np.zeros_like(time)
    for beat in beat_times:
        ecg += 1.8 * np.exp(-0.5 * ((time - beat) / 0.012) ** 2)
        ecg += 0.24 * np.exp(-0.5 * ((time - beat - 0.24) / 0.055) ** 2)
        ecg -= 0.12 * np.exp(-0.5 * ((time - beat - 0.08) / 0.025) ** 2)
    ecg += rng.normal(0.0, 0.008, size=time.size)
    return ecg


def _make_neural(
    rng: np.random.Generator,
    sample_rate: float,
    duration_s: float,
    onset_s: float,
    frequency_hz: float,
    current_ma: float,
) -> np.ndarray:
    count = int(duration_s * sample_rate)
    neural = rng.normal(0.0, 0.018, size=count)
    onset_index = int(onset_s * sample_rate)
    train_end = onset_index + int(5.0 * sample_rate)
    period = max(1, int(sample_rate / frequency_hz))
    amplitude = 0.12 + 0.55 * (1.0 - np.exp(-current_ma / 0.8))
    for artifact in range(onset_index, min(train_end, count), period):
        neural[artifact] += 2.2 * amplitude
        evoked = artifact + int(0.006 * sample_rate)
        if evoked < count:
            width = max(1, int(0.0012 * sample_rate))
            indices = np.arange(max(0, evoked - width), min(count, evoked + width + 1))
            center = (indices - evoked) / max(width, 1)
            neural[indices] += amplitude * np.exp(-0.5 * center**2)
    return neural


def make_trial(
    subject_id: str,
    frequency_hz: float,
    current_ma: float,
    *,
    seed: int,
) -> SyntheticTrial:
    sample_rate = 1000.0
    duration_s = 30.0
    onset_s = 10.0
    rng = np.random.default_rng(seed)
    subject_shift = 2.5 if subject_id == "pig-b" else 0.0
    magnitude = _response_magnitude(frequency_hz, current_ma, subject_shift)
    trial_id = f"{subject_id}-{frequency_hz:g}hz-{current_ma:g}ma"
    return SyntheticTrial(
        subject_id=subject_id,
        trial_id=trial_id,
        frequency_hz=frequency_hz,
        current_ma=current_ma,
        sample_rate_hz=sample_rate,
        stimulation_onset_s=onset_s,
        neural=_make_neural(rng, sample_rate, duration_s, onset_s, frequency_hz, current_ma),
        ecg=_make_ecg(rng, sample_rate, duration_s, onset_s, magnitude),
    )


@lru_cache(maxsize=1)
def generate_demo_trials() -> tuple[SyntheticTrial, ...]:
    """Generate a deterministic frequency/current grid for two synthetic subjects."""

    trials: list[SyntheticTrial] = []
    frequencies = [2.0, 10.0, 20.0, 30.0]
    currents = [0.25, 1.0, 2.5]
    seed = 42
    for subject in ["pig-a", "pig-b"]:
        for frequency in frequencies:
            for current in currents:
                trials.append(make_trial(subject, frequency, current, seed=seed))
                seed += 1
    return tuple(trials)
