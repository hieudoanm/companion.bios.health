"""Dose-response observation types and grid aggregation."""

from dataclasses import dataclass
from typing import TypedDict

import numpy as np


@dataclass(frozen=True)
class ResponseObservation:
    """One stimulation-parameter response observation."""

    frequency_hz: float
    current_ma: float
    cardiac_response_bpm: float
    neural_response: float | None = None
    subject_id: str = "unknown"
    trial_id: str = "unknown"


class ResponseMatrix(TypedDict):
    """Aggregated frequency × current response matrix."""

    frequencies_hz: list[float]
    currents_ma: list[float]
    cardiac_response_bpm: list[list[float | None]]
    neural_response: list[list[float | None]]
    trial_counts: list[list[int]]


def build_response_matrix(
    observations: list[ResponseObservation],
) -> ResponseMatrix:
    """Aggregate observations into a frequency × current mean-response matrix."""

    if not observations:
        raise ValueError("at least one observation is required")
    frequencies = sorted({float(item.frequency_hz) for item in observations})
    currents = sorted({float(item.current_ma) for item in observations})
    frequency_index = {value: index for index, value in enumerate(frequencies)}
    current_index = {value: index for index, value in enumerate(currents)}

    buckets: list[list[list[float]]] = [[[] for _ in currents] for _ in frequencies]
    neural_buckets: list[list[list[float]]] = [[[] for _ in currents] for _ in frequencies]
    for item in observations:
        row = frequency_index[float(item.frequency_hz)]
        column = current_index[float(item.current_ma)]
        cardiac_response = float(item.cardiac_response_bpm)
        if np.isfinite(cardiac_response):
            buckets[row][column].append(cardiac_response)
        if item.neural_response is not None:
            neural_response = float(item.neural_response)
            if np.isfinite(neural_response):
                neural_buckets[row][column].append(neural_response)

    values = np.full((len(frequencies), len(currents)), np.nan)
    neural = np.full_like(values, np.nan)
    counts = np.zeros_like(values, dtype=int)
    for row in range(len(frequencies)):
        for column in range(len(currents)):
            counts[row, column] = len(buckets[row][column])
            if buckets[row][column]:
                values[row, column] = float(np.mean(buckets[row][column]))
            if neural_buckets[row][column]:
                neural[row, column] = float(np.mean(neural_buckets[row][column]))

    def nullable_rows(array: np.ndarray) -> list[list[float | None]]:
        return [
            [
                float(array[row, column]) if np.isfinite(array[row, column]) else None
                for column in range(array.shape[1])
            ]
            for row in range(array.shape[0])
        ]

    return {
        "frequencies_hz": frequencies,
        "currents_ma": currents,
        "cardiac_response_bpm": nullable_rows(values),
        "neural_response": nullable_rows(neural),
        "trial_counts": counts.tolist(),
    }
