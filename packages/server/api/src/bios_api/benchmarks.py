"""Benchmark report construction for the deterministic demo response surface."""

import numpy as np
from bioscore.benchmark import run_search_benchmarks

from bios_api.demo import dose_response_matrix
from bios_api.models import BenchmarkReportModel, BenchmarkStepModel, BenchmarkStrategyModel

SCHEMA_VERSION = "bioscompanion.benchmark.v1"
BENCHMARK_BUDGET = 8


def benchmark_report() -> BenchmarkReportModel:
    """Run grid/random/GP-guided search comparison over the mean response grid."""

    matrix = dose_response_matrix()
    parameters: list[list[float]] = []
    responses: list[float] = []
    for row, frequency in enumerate(matrix["frequencies_hz"]):
        for column, current in enumerate(matrix["currents_ma"]):
            value = matrix["cardiac_response_bpm"][row][column]
            if np.isfinite(value):
                parameters.append([frequency, current])
                responses.append(float(value))
    x = np.asarray(parameters, dtype=np.float64)
    y = np.asarray(responses, dtype=np.float64)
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
        strategies=[
            BenchmarkStrategyModel(
                strategy=result.strategy,
                evaluations=result.evaluations,
                best_response_bpm=result.best_response_bpm,
                best_frequency_hz=result.best_frequency_hz,
                best_current_ma=result.best_current_ma,
                evaluations_to_best=result.evaluations_to_best,
                final_regret_bpm=result.final_regret_bpm,
                steps=[BenchmarkStepModel(**step.__dict__) for step in result.steps],
            )
            for result in results
        ],
    )
