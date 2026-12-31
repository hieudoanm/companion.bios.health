"""Gaussian-process response-surface interpolation for local visualization."""

from functools import lru_cache

import numpy as np
from bioscore.optimization import GaussianProcessSurrogate, expected_improvement

from bios_api.demo import response_oracle
from bios_api.models import ResponseSurfaceModel

SCHEMA_VERSION = "bioscompanion.response-surface.v1"


def _axis(minimum: float, maximum: float, count: int) -> np.ndarray:
    if abs(maximum - minimum) < 1e-12:
        return np.asarray([minimum], dtype=np.float64)
    return np.linspace(minimum, maximum, count, dtype=np.float64)


@lru_cache(maxsize=1)
def response_surface() -> ResponseSurfaceModel:
    """Interpolate mean cardiac response and model uncertainty on a dense local grid."""

    x, y = response_oracle()
    frequencies = _axis(float(np.min(x[:, 0])), float(np.max(x[:, 0])), 29)
    currents = _axis(float(np.min(x[:, 1])), float(np.max(x[:, 1])), 25)
    mesh = np.asarray(
        [[frequency, current] for frequency in frequencies for current in currents],
        dtype=np.float64,
    )
    surrogate = GaussianProcessSurrogate().fit(x, y)
    mean, std = surrogate.predict(mesh)
    best = float(np.min(y))
    acquisition = expected_improvement(mean, std, best, maximize=False)

    def rows(values: np.ndarray) -> list[list[float]]:
        return [
            [float(value) for value in values[row * len(currents) : (row + 1) * len(currents)]]
            for row in range(len(frequencies))
        ]

    return ResponseSurfaceModel(
        schema_version=SCHEMA_VERSION,
        objective="minimize cardiac_response_bpm using a Gaussian-process surrogate",
        frequencies_hz=[float(value) for value in frequencies],
        currents_ma=[float(value) for value in currents],
        gp_mean_bpm=rows(mean),
        gp_std_bpm=rows(std),
        acquisition=rows(acquisition),
    )
