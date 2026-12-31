"""Offline Gaussian-process optimization episode simulation."""

from dataclasses import dataclass

import numpy as np

from bioscore.optimization import GaussianProcessSurrogate, propose_expected_improvement


@dataclass(frozen=True)
class OptimizationStep:
    """One oracle evaluation in an offline optimization episode."""

    step: int
    frequency_hz: float
    current_ma: float
    response_bpm: float
    predicted_mean_bpm: float | None
    predicted_std_bpm: float | None
    acquisition: float | None
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    simple_regret_bpm: float


@dataclass(frozen=True)
class OptimizationEpisodeResult:
    """Completed offline optimization episode."""

    budget: int
    maximize: bool
    seed: int | None
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    evaluations_to_best: int
    final_regret_bpm: float
    steps: tuple[OptimizationStep, ...]


def _seeded_initial_indices(count: int, seed: int) -> tuple[int, int]:
    rng = np.random.default_rng(seed)
    values = rng.choice(count, size=2, replace=False)
    return int(values[0]), int(values[1])


def run_gp_optimization_episode(
    parameters: np.ndarray,
    responses: np.ndarray,
    *,
    budget: int = 8,
    maximize: bool = False,
    seed: int | None = None,
    initial_indices: tuple[int, int] | None = None,
) -> OptimizationEpisodeResult:
    """Simulate a no-duplicate expected-improvement episode against an oracle.

    The response vector is treated as an offline experimental oracle. Predicted
    mean, uncertainty, and acquisition values are recorded before the selected
    oracle cell is revealed.
    """

    x = np.asarray(parameters, dtype=np.float64)
    y = np.asarray(responses, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 2 or x.shape[0] != y.size or x.shape[0] < 3:
        raise ValueError("parameters must have shape (n>=3, 2) matching responses")
    if budget < 2:
        raise ValueError("budget must be at least 2")
    budget = min(int(budget), x.shape[0])

    if initial_indices is None:
        initial = (
            _seeded_initial_indices(x.shape[0], seed) if seed is not None else (0, x.shape[0] - 1)
        )
    else:
        initial = (int(initial_indices[0]), int(initial_indices[1]))
    if len(initial) != 2 or initial[0] == initial[1]:
        raise ValueError("initial indices must contain two distinct cells")
    if min(initial) < 0 or max(initial) >= x.shape[0]:
        raise ValueError("initial indices are outside the parameter grid")

    selected = list(initial)
    prediction_metadata: list[tuple[float | None, float | None, float | None]] = [
        (None, None, None),
        (None, None, None),
    ]

    while len(selected) < budget:
        observed_x = x[selected]
        observed_y = y[selected]
        remaining = [index for index in range(x.shape[0]) if index not in selected]
        candidate_indexes = np.asarray(remaining, dtype=int)
        candidate_x = x[candidate_indexes]
        surrogate = GaussianProcessSurrogate().fit(observed_x, observed_y)
        proposal = propose_expected_improvement(
            surrogate,
            candidate_x,
            observed_y,
            maximize=maximize,
        )
        acquisition = np.asarray(proposal["scores"], dtype=np.float64)
        local_index = 0 if float(np.max(acquisition)) <= 1e-15 else int(np.argmax(acquisition))
        mean, std = surrogate.predict(candidate_x[[local_index]])
        next_index = int(candidate_indexes[local_index])
        selected.append(next_index)
        prediction_metadata.append((float(mean[0]), float(std[0]), float(acquisition[local_index])))

    true_best = float(np.max(y) if maximize else np.min(y))
    best = float(-np.inf) if maximize else float(np.inf)
    best_index = selected[0]
    steps: list[OptimizationStep] = []
    for step_number, index in enumerate(selected, start=1):
        response = float(y[index])
        if not steps or (response > best if maximize else response < best):
            best = response
            best_index = index
        regret = true_best - best if maximize else best - true_best
        predicted_mean, predicted_std, acquisition_value = prediction_metadata[step_number - 1]
        steps.append(
            OptimizationStep(
                step=step_number,
                frequency_hz=float(x[index, 0]),
                current_ma=float(x[index, 1]),
                response_bpm=response,
                predicted_mean_bpm=predicted_mean,
                predicted_std_bpm=predicted_std,
                acquisition=acquisition_value,
                best_response_bpm=float(best),
                best_frequency_hz=float(x[best_index, 0]),
                best_current_ma=float(x[best_index, 1]),
                simple_regret_bpm=float(max(regret, 0.0)),
            )
        )

    final = steps[-1]
    evaluations_to_best = next(
        step.step for step in steps if step.best_response_bpm == final.best_response_bpm
    )
    return OptimizationEpisodeResult(
        budget=budget,
        maximize=maximize,
        seed=seed,
        best_response_bpm=float(final.best_response_bpm),
        best_frequency_hz=float(final.best_frequency_hz),
        best_current_ma=float(final.best_current_ma),
        evaluations_to_best=int(evaluations_to_best),
        final_regret_bpm=float(final.simple_regret_bpm),
        steps=tuple(steps),
    )
