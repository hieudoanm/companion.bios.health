"""Benchmark report construction for deterministic demo response surfaces."""

from functools import lru_cache

import numpy as np
from bioscore.benchmark import run_multiseed_benchmarks, run_search_benchmarks

from bios_api.demo import dose_response_matrix
from bios_api.models import (
    BenchmarkEpisodeModel,
    BenchmarkReportModel,
    BenchmarkStepModel,
    BenchmarkStrategyModel,
    MultiSeedBenchmarkModel,
    MultiSeedStrategySummaryModel,
)

SCHEMA_VERSION = "bioscompanion.benchmark.v1"
MULTISEED_SCHEMA_VERSION = "bioscompanion.multiseed-benchmark.v1"
BENCHMARK_BUDGET = 8
MULTISEED_SEEDS = (11, 23, 37, 42, 73, 101)


def _response_oracle() -> tuple[np.ndarray, np.ndarray]:
    matrix = dose_response_matrix()
    parameters: list[list[float]] = []
    responses: list[float] = []
    for row, frequency in enumerate(matrix["frequencies_hz"]):
        for column, current in enumerate(matrix["currents_ma"]):
            value = matrix["cardiac_response_bpm"][row][column]
            if np.isfinite(value):
                parameters.append([frequency, current])
                responses.append(float(value))
    return np.asarray(parameters, dtype=np.float64), np.asarray(responses, dtype=np.float64)


def _strategy_model(result) -> BenchmarkStrategyModel:
    return BenchmarkStrategyModel(
        strategy=result.strategy,
        evaluations=result.evaluations,
        best_response_bpm=result.best_response_bpm,
        best_frequency_hz=result.best_frequency_hz,
        best_current_ma=result.best_current_ma,
        evaluations_to_best=result.evaluations_to_best,
        final_regret_bpm=result.final_regret_bpm,
        steps=[BenchmarkStepModel(**step.__dict__) for step in result.steps],
    )


def _episode_model(result) -> BenchmarkEpisodeModel:
    if result.seed is None:
        raise ValueError("multi-seed benchmark episode is missing its seed")
    return BenchmarkEpisodeModel(**_strategy_model(result).model_dump(), seed=result.seed)


@lru_cache(maxsize=1)
def benchmark_report() -> BenchmarkReportModel:
    """Run grid/random/GP-guided search comparison over the mean response grid."""

    x, y = _response_oracle()
    optimum_index = int(np.argmin(y))
    results = run_search_benchmarks(
        x,
        y,
        budget=BENCHMARK_BUDGET,
        maximize=False,
        random_seed=42,
    )
    return BenchmarkReportModel(
        schema_version=SCHEMA_VERSION,
        objective="minimize cardiac_response_bpm on the subject-averaged demo surface",
        budget=BENCHMARK_BUDGET,
        optimum_response_bpm=float(y[optimum_index]),
        optimum_frequency_hz=float(x[optimum_index, 0]),
        optimum_current_ma=float(x[optimum_index, 1]),
        strategies=[_strategy_model(result) for result in results],
    )


@lru_cache(maxsize=1)
def multiseed_benchmark_report() -> MultiSeedBenchmarkModel:
    """Run repeated seeded benchmark episodes and aggregate regret performance."""

    x, y = _response_oracle()
    report = run_multiseed_benchmarks(
        x,
        y,
        seeds=MULTISEED_SEEDS,
        budget=BENCHMARK_BUDGET,
        maximize=False,
    )
    return MultiSeedBenchmarkModel(
        schema_version=MULTISEED_SCHEMA_VERSION,
        budget=report.budget,
        seeds=list(report.seeds),
        regret_tolerance_bpm=report.regret_tolerance_bpm,
        strategies=[
            MultiSeedStrategySummaryModel(
                strategy=strategy.strategy,
                seed_count=strategy.seed_count,
                success_count=strategy.success_count,
                success_rate=strategy.success_rate,
                mean_final_regret_bpm=strategy.mean_final_regret_bpm,
                mean_evaluations_to_optimum=strategy.mean_evaluations_to_optimum,
                mean_regret_curve_bpm=list(strategy.mean_regret_curve_bpm),
                episodes=[_episode_model(result) for result in strategy.episodes],
            )
            for strategy in report.strategies
        ],
    )
