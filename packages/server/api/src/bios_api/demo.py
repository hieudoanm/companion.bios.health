"""Demo dataset analysis helpers."""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from bioscore.dosing import ResponseMatrix, ResponseObservation, build_response_matrix
from bioscore.ecg import analyze_ecg_response
from bioscore.neural import analyze_evoked_response
from biosdata.hdf5 import read_trials_hdf5
from biosdata.synthetic import SyntheticTrial, generate_demo_trials

from bios_api.models import ECGAnalysisModel, NeuralResponseModel, TrialSummary


def analyze_trial(trial: SyntheticTrial) -> TrialSummary:
    ecg = analyze_ecg_response(
        trial.ecg,
        trial.sample_rate_hz,
        trial.stimulation_onset_s,
    )
    neural = analyze_evoked_response(
        trial.neural,
        trial.sample_rate_hz,
        trial.stimulation_onset_s,
    )
    return TrialSummary(
        subject_id=trial.subject_id,
        trial_id=trial.trial_id,
        frequency_hz=trial.frequency_hz,
        current_ma=trial.current_ma,
        sample_rate_hz=trial.sample_rate_hz,
        stimulation_onset_s=trial.stimulation_onset_s,
        ecg_analysis=ECGAnalysisModel(
            r_peaks=ecg.r_peaks,
            instantaneous_rate_bpm=ecg.instantaneous_rate_bpm,
            pre_rate_bpm=ecg.pre_rate_bpm,
            post_rate_bpm=ecg.post_rate_bpm,
            delta_bpm=ecg.delta_bpm,
            relative_delta=ecg.relative_delta,
            minimum_rate_bpm=ecg.minimum_rate_bpm,
            maximum_rate_bpm=ecg.maximum_rate_bpm,
            peak_count=ecg.peak_count,
        ),
        neural_analysis=NeuralResponseModel(
            amplitude=neural.amplitude,
            latency_ms=neural.latency_ms,
            baseline_mean=neural.baseline_mean,
            baseline_std=neural.baseline_std,
            signal_to_baseline=neural.signal_to_baseline,
            window_start_ms=neural.window_start_ms,
            window_end_ms=neural.window_end_ms,
        ),
        stimulation_duration_s=trial.stimulation_duration_s,
        pulse_width_us=trial.pulse_width_us,
        polarity=trial.polarity,
        stim_shape=trial.stim_shape,
        neural_channel=trial.neural_channel,
        ecg_column=trial.ecg_column,
        source_trial_id=trial.source_trial_id,
        source_path=trial.source_path,
        source_ecg_sample_rate_hz=trial.source_ecg_sample_rate_hz,
        source_neural_sample_rate_hz=trial.source_neural_sample_rate_hz,
    )


@lru_cache(maxsize=1)
def source_trials() -> tuple[SyntheticTrial, ...]:
    """Load trials from BIOS_HDF5_TRIAL_STORE when configured, otherwise demo trials."""

    configured = os.environ.get("BIOS_HDF5_TRIAL_STORE", "").strip()
    if configured:
        return read_trials_hdf5(Path(configured))
    return generate_demo_trials()


def trial_source() -> tuple[str, str, int]:
    configured = os.environ.get("BIOS_HDF5_TRIAL_STORE", "").strip()
    if configured:
        return ("hdf5", configured, len(source_trials()))
    return ("synthetic-generator", "deterministic in-process demo trials", len(source_trials()))


@lru_cache(maxsize=1)
def trial_summaries() -> tuple[TrialSummary, ...]:
    return tuple(analyze_trial(trial) for trial in source_trials())


def find_trial(trial_id: str) -> SyntheticTrial | None:
    for trial in source_trials():
        if trial.trial_id == trial_id:
            return trial
    return None


def find_summary(trial_id: str) -> TrialSummary | None:
    for summary in trial_summaries():
        if summary.trial_id == trial_id:
            return summary
    return None


def dose_response_matrix() -> ResponseMatrix:
    observations = [
        ResponseObservation(
            frequency_hz=summary.frequency_hz,
            current_ma=summary.current_ma,
            cardiac_response_bpm=summary.ecg_analysis.delta_bpm,
            neural_response=summary.neural_analysis.amplitude,
            subject_id=summary.subject_id,
            trial_id=summary.trial_id,
        )
        for summary in trial_summaries()
    ]
    return build_response_matrix(observations)


def response_oracle() -> tuple[np.ndarray, np.ndarray]:
    """Return finite mean cardiac-response grid cells as optimization oracle arrays."""

    matrix = dose_response_matrix()
    parameters: list[list[float]] = []
    responses: list[float] = []
    for row, frequency in enumerate(matrix["frequencies_hz"]):
        for column, current in enumerate(matrix["currents_ma"]):
            value = matrix["cardiac_response_bpm"][row][column]
            if isinstance(value, (int, float)) and np.isfinite(value):
                parameters.append([frequency, current])
                responses.append(float(value))
    return np.asarray(parameters, dtype=np.float64), np.asarray(responses, dtype=np.float64)


def downsample(values: np.ndarray, maximum_points: int = 1_500) -> tuple[np.ndarray, bool]:
    if values.size <= maximum_points:
        return values, False
    stride = int(np.ceil(values.size / maximum_points))
    return values[::stride], True
