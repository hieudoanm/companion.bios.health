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
    seed: int | None = None


@dataclass(frozen=True)
class MultiSeedStrategySummary:
    """Aggregate performance for one strategy across benchmark seeds."""

    strategy: str
    seed_count: int
    success_count: int
    success_rate: float
    mean_final_regret_bpm: float
    mean_evaluations_to_optimum: float | None
    mean_regret_curve_bpm: tuple[float, ...]
    episodes: tuple[BenchmarkResult, ...]


@dataclass(frozen=True)
class MultiSeedBenchmark:
    """Multi-seed offline-oracle benchmark report."""

    budget: int
    seeds: tuple[int, ...]
    regret_tolerance_bpm: float
    strategies: tuple[MultiSeedStrategySummary, ...]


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
    seed: int | None = None,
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
        seed=seed,
    )


def _gp_order(
    parameters: np.ndarray,
    responses: np.ndarray,
    budget: int,
    *,
    maximize: bool,
    initial_indices: tuple[int, int] | None = None,
) -> list[int]:
    initial = list(initial_indices) if initial_indices is not None else [0, len(parameters) - 1]
    if len(initial) != 2 or initial[0] == initial[1]:
        raise ValueError("GP initial indices must contain two distinct cells")
    if min(initial) < 0 or max(initial) >= len(parameters):
        raise ValueError("GP initial indices are outside the parameter grid")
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
    gp_initial_indices: tuple[int, int] | None = None,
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
        "gp-expected-improvement": _gp_order(
            x,
            y,
            budget,
            maximize=maximize,
            initial_indices=gp_initial_indices,
        ),
    }
    return tuple(
        _result(strategy, x, y, order, maximize=maximize, seed=random_seed)
        for strategy, order in orders.items()
    )


def _seeded_initial_indices(count: int, seed: int) -> tuple[int, int]:
    rng = np.random.default_rng(seed)
    values = rng.choice(count, size=2, replace=False)
    return int(values[0]), int(values[1])


def _strategy_summaries(
    episodes: list[BenchmarkResult],
    *,
    regret_tolerance: float,
) -> tuple[MultiSeedStrategySummary, ...]:
    grouped: dict[str, list[BenchmarkResult]] = {}
    for episode in episodes:
        grouped.setdefault(episode.strategy, []).append(episode)
    summaries: list[MultiSeedStrategySummary] = []
    for strategy, results in grouped.items():
        successes = [result for result in results if result.final_regret_bpm <= regret_tolerance]
        curve_length = max(len(result.steps) for result in results)
        mean_curve = tuple(
            float(
                np.mean(
                    [
                        result.steps[min(step_index, len(result.steps) - 1)].simple_regret_bpm
                        for result in results
                    ]
                )
            )
            for step_index in range(curve_length)
        )
        evaluations = [result.evaluations_to_best for result in successes]
        summaries.append(
            MultiSeedStrategySummary(
                strategy=strategy,
                seed_count=len(results),
                success_count=len(successes),
                success_rate=float(len(successes) / len(results)),
                mean_final_regret_bpm=float(
                    np.mean([result.final_regret_bpm for result in results])
                ),
                mean_evaluations_to_optimum=(float(np.mean(evaluations)) if evaluations else None),
                mean_regret_curve_bpm=mean_curve,
                episodes=tuple(results),
            )
        )
    return tuple(summaries)


def run_multiseed_benchmarks(
    parameters: np.ndarray,
    responses: np.ndarray,
    *,
    seeds: tuple[int, ...] = (11, 23, 37, 42, 73, 101),
    budget: int = 8,
    maximize: bool = False,
    regret_tolerance: float = 1e-9,
) -> MultiSeedBenchmark:
    """Run repeated offline-oracle episodes with seeded random and GP initialization."""

    if not seeds:
        raise ValueError("at least one benchmark seed is required")
    x = np.asarray(parameters, dtype=np.float64)
    episodes: list[BenchmarkResult] = []
    for seed in seeds:
        episodes.extend(
            run_search_benchmarks(
                x,
                responses,
                budget=budget,
                maximize=maximize,
                random_seed=seed,
                gp_initial_indices=_seeded_initial_indices(x.shape[0], seed),
            )
        )
    return MultiSeedBenchmark(
        budget=min(int(budget), x.shape[0]),
        seeds=tuple(int(seed) for seed in seeds),
        regret_tolerance_bpm=float(regret_tolerance),
        strategies=_strategy_summaries(episodes, regret_tolerance=regret_tolerance),
    )
