"""Gaussian-process response-surface modeling and acquisition utilities."""

from dataclasses import dataclass
from typing import TypedDict, cast

import numpy as np
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.preprocessing import StandardScaler


@dataclass
class GaussianProcessSurrogate:
    """Small wrapper around scikit-learn's Gaussian-process regressor."""

    length_scale: float = 1.0
    noise: float = 1e-5

    def __post_init__(self) -> None:
        kernel = ConstantKernel(1.0, (1e-3, 1e3)) * RBF(
            length_scale=self.length_scale,
            length_scale_bounds=(1e-2, 1e2),
        ) + WhiteKernel(noise_level=self.noise, noise_level_bounds=(1e-10, 1e1))
        self._x_scaler = StandardScaler()
        self._y_scaler = StandardScaler()
        self.model = GaussianProcessRegressor(kernel=kernel, normalize_y=False)
        self._fitted = False

    def fit(self, parameters: np.ndarray, responses: np.ndarray) -> "GaussianProcessSurrogate":
        x = np.asarray(parameters, dtype=np.float64)
        y = np.asarray(responses, dtype=np.float64).reshape(-1, 1)
        if x.ndim != 2 or x.shape[0] != y.shape[0] or x.shape[0] < 2:
            raise ValueError("parameters must have shape (n>=2, d) matching responses")
        x_scaled = self._x_scaler.fit_transform(x)
        y_scaled = self._y_scaler.fit_transform(y).ravel()
        self.model.fit(x_scaled, y_scaled)
        self._fitted = True
        return self

    def predict(self, parameters: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        if not self._fitted:
            raise ValueError("model is not fitted")
        x = np.asarray(parameters, dtype=np.float64)
        x_scaled = self._x_scaler.transform(x)
        mean_raw, std_raw = cast(
            tuple[np.ndarray, np.ndarray],
            self.model.predict(x_scaled, return_std=True),
        )
        mean_scaled = np.asarray(mean_raw, dtype=np.float64)
        std_scaled = np.asarray(std_raw, dtype=np.float64)
        y_scale = np.asarray(cast(np.ndarray, self._y_scaler.scale_), dtype=np.float64)
        mean = self._y_scaler.inverse_transform(mean_scaled.reshape(-1, 1)).ravel()
        std = std_scaled * float(y_scale[0])
        return mean, std


def _normal_pdf(x: np.ndarray) -> np.ndarray:
    return np.exp(-0.5 * x * x) / np.sqrt(2.0 * np.pi)


def _normal_cdf(x: np.ndarray) -> np.ndarray:
    # scipy.special.ndtr would also work; this keeps the implementation explicit.
    from scipy.special import ndtr

    return ndtr(x)


def expected_improvement(
    mean: np.ndarray,
    std: np.ndarray,
    best: float,
    *,
    maximize: bool = True,
    xi: float = 0.01,
) -> np.ndarray:
    """Compute expected improvement for minimization or maximization."""

    uncertainty = np.maximum(np.asarray(std, dtype=np.float64), 1e-12)
    improvement = np.asarray(mean) - best - xi if maximize else best - np.asarray(mean) - xi
    z = improvement / uncertainty
    return improvement * _normal_cdf(z) + uncertainty * _normal_pdf(z)


class ImprovementProposal(TypedDict):
    """Expected-improvement proposal and per-candidate scores."""

    candidate: list[float]
    acquisition: float
    predicted_mean: float
    predicted_std: float
    scores: list[float]


def propose_expected_improvement(
    surrogate: GaussianProcessSurrogate,
    candidates: np.ndarray,
    observed_responses: np.ndarray,
    *,
    maximize: bool = True,
) -> ImprovementProposal:
    """Score candidates by expected improvement and return the best candidate."""

    x = np.asarray(candidates, dtype=np.float64)
    y = np.asarray(observed_responses, dtype=np.float64)
    mean, std = surrogate.predict(x)
    best = float(np.max(y) if maximize else np.min(y))
    acquisition = expected_improvement(mean, std, best, maximize=maximize)
    index = int(np.argmax(acquisition))
    return {
        "candidate": x[index].tolist(),
        "acquisition": float(acquisition[index]),
        "predicted_mean": float(mean[index]),
        "predicted_std": float(std[index]),
        "scores": acquisition.tolist(),
    }
