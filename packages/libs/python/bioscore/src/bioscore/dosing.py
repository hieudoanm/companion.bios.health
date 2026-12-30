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
    cardiac_response_bpm: list[list[float]]
    neural_response: list[list[float]]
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
        buckets[row][column].append(float(item.cardiac_response_bpm))
        if item.neural_response is not None:
            neural_buckets[row][column].append(float(item.neural_response))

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

    return {
        "frequencies_hz": frequencies,
        "currents_ma": currents,
        "cardiac_response_bpm": values.tolist(),
        "neural_response": neural.tolist(),
        "trial_counts": counts.tolist(),
    }
