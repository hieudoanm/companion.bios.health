"""Discrete-response-surface search benchmarks.

The benchmark treats an observed response grid as an offline oracle. Search
strategies may only reveal a parameter cell once, which makes their sample
efficiency comparable without connecting to stimulation hardware.
"""

from dataclasses import dataclass

import numpy as np

from bioscore.optimization import GaussianProcessSurrogate, propose_expected_improvement


@dataclass(frozen=True)
class BenchmarkStep:
    """One oracle evaluation in a search episode."""

    step: int
    frequency_hz: float
    current_ma: float
    response_bpm: float
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    simple_regret_bpm: float


@dataclass(frozen=True)
class BenchmarkResult:
    """Summary and trace for one search strategy."""

    strategy: str
    evaluations: int
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    evaluations_to_best: int
    final_regret_bpm: float
    steps: tuple[BenchmarkStep, ...]


def _is_better(value: float, best: float, *, maximize: bool) -> bool:
    return value > best if maximize else value < best


def _initial_best(*, maximize: bool) -> float:
    return float(-np.inf) if maximize else float(np.inf)


def _trace_order(
    parameters: np.ndarray,
    responses: np.ndarray,
    order: list[int],
    *,
    maximize: bool,
) -> tuple[BenchmarkStep, ...]:
    true_best = float(np.max(responses) if maximize else np.min(responses))
    best = _initial_best(maximize=maximize)
    best_index = 0
    steps: list[BenchmarkStep] = []
    for step_number, index in enumerate(order, start=1):
        response = float(responses[index])
        if not steps or _is_better(response, best, maximize=maximize):
            best = response
            best_index = index
        best_so_far = best
        regret = best_so_far - true_best if maximize is False else true_best - best_so_far
        steps.append(
            BenchmarkStep(
                step=step_number,
                frequency_hz=float(parameters[index, 0]),
                current_ma=float(parameters[index, 1]),
                response_bpm=response,
                best_response_bpm=float(best_so_far),
                best_frequency_hz=float(parameters[best_index, 0]),
                best_current_ma=float(parameters[best_index, 1]),
                simple_regret_bpm=float(max(regret, 0.0)),
            )
        )
    return tuple(steps)


def _result(
    strategy: str,
    parameters: np.ndarray,
    responses: np.ndarray,
    order: list[int],
    *,
    maximize: bool,
) -> BenchmarkResult:
    steps = _trace_order(parameters, responses, order, maximize=maximize)
    final = steps[-1]
    final_best = float(final.best_response_bpm)
    evaluations_to_best = next(step.step for step in steps if step.best_response_bpm == final_best)
    return BenchmarkResult(
        strategy=strategy,
        evaluations=len(steps),
        best_response_bpm=final_best,
        best_frequency_hz=float(final.best_frequency_hz),
        best_current_ma=float(final.best_current_ma),
        evaluations_to_best=int(evaluations_to_best),
        final_regret_bpm=float(final.simple_regret_bpm),
        steps=steps,
    )


def _gp_order(
    parameters: np.ndarray,
    responses: np.ndarray,
    budget: int,
    *,
    maximize: bool,
) -> list[int]:
    initial = [0, len(parameters) - 1]
    selected = initial[:]
    remaining = [index for index in range(len(parameters)) if index not in selected]
    while len(selected) < min(budget, len(parameters)) and remaining:
        observed_x = parameters[selected]
        observed_y = responses[selected]
        candidate_indexes = np.asarray(remaining, dtype=int)
        candidate_x = parameters[candidate_indexes]
        surrogate = GaussianProcessSurrogate().fit(observed_x, observed_y)
        proposal = propose_expected_improvement(
            surrogate,
            candidate_x,
            observed_y,
            maximize=maximize,
        )
        acquisition = np.asarray(proposal["scores"], dtype=float)
        next_local = 0 if float(np.max(acquisition)) <= 1e-15 else int(np.argmax(acquisition))
        next_index = int(candidate_indexes[next_local])
        selected.append(next_index)
        remaining.remove(next_index)
    return selected


def run_search_benchmarks(
    parameters: np.ndarray,
    responses: np.ndarray,
    *,
    budget: int = 8,
    maximize: bool = False,
    random_seed: int = 42,
) -> tuple[BenchmarkResult, ...]:
    """Compare grid, random, and GP-guided search on a discrete response oracle."""

    x = np.asarray(parameters, dtype=np.float64)
    y = np.asarray(responses, dtype=np.float64)
    if x.ndim != 2 or x.shape[1] != 2 or x.shape[0] != y.size or x.shape[0] < 3:
        raise ValueError("parameters must have shape (n>=3, 2) matching responses")
    if budget < 2:
        raise ValueError("budget must be at least 2")
    budget = min(int(budget), x.shape[0])

    rng = np.random.default_rng(random_seed)
    random_order = rng.permutation(x.shape[0])[:budget].astype(int).tolist()
    orders = {
        "grid": list(range(budget)),
        "random": random_order,
        "gp-expected-improvement": _gp_order(x, y, budget, maximize=maximize),
    }
    return tuple(
        _result(strategy, x, y, order, maximize=maximize) for strategy, order in orders.items()
    )
