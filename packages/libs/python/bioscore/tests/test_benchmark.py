import numpy as np

from bioscore.benchmark import run_search_benchmarks


def test_benchmark_strategies_use_budget_without_duplicate_cells() -> None:
    frequencies = [2.0, 10.0, 20.0, 30.0]
    currents = [0.25, 1.0, 2.5]
    parameters = np.asarray([(f, c) for f in frequencies for c in currents], dtype=float)
    responses = np.asarray(
        [
            -4.0 - 16.0 * np.exp(-0.5 * ((f - 18.0) / 7.0) ** 2) * (1.0 - np.exp(-c))
            for f, c in parameters
        ],
        dtype=float,
    )

    results = run_search_benchmarks(parameters, responses, budget=7, maximize=False)

    assert {result.strategy for result in results} == {
        "grid",
        "random",
        "gp-expected-improvement",
    }
    for result in results:
        assert result.evaluations == 7
        assert len(result.steps) == 7
        assert len({(step.frequency_hz, step.current_ma) for step in result.steps}) == 7
        assert 1 <= result.evaluations_to_best <= 7
        assert result.final_regret_bpm >= 0.0
        assert all(step.simple_regret_bpm >= 0.0 for step in result.steps)


def test_benchmark_rejects_mismatched_shapes() -> None:
    try:
        run_search_benchmarks(np.ones((2, 2)), np.ones(3))
    except ValueError as error:
        assert "matching responses" in str(error)
    else:
        raise AssertionError("expected ValueError")


def test_multiseed_benchmark_aggregates_deterministic_episodes() -> None:
    from bioscore.benchmark import run_multiseed_benchmarks

    frequencies = [2.0, 10.0, 20.0, 30.0]
    currents = [0.25, 1.0, 2.5]
    parameters = np.asarray([(f, c) for f in frequencies for c in currents], dtype=float)
    responses = np.asarray(
        [
            -4.0 - 16.0 * np.exp(-0.5 * ((f - 18.0) / 7.0) ** 2) * (1.0 - np.exp(-c))
            for f, c in parameters
        ],
        dtype=float,
    )

    report = run_multiseed_benchmarks(parameters, responses, seeds=(3, 5, 8), budget=6)
    again = run_multiseed_benchmarks(parameters, responses, seeds=(3, 5, 8), budget=6)

    assert report.seeds == (3, 5, 8)
    assert len(report.strategies) == 3
    for strategy in report.strategies:
        assert strategy.seed_count == 3
        assert len(strategy.mean_regret_curve_bpm) == 6
        assert 0.0 <= strategy.success_rate <= 1.0
        assert strategy.mean_final_regret_bpm >= 0.0
    gp = next(item for item in report.strategies if item.strategy == "gp-expected-improvement")
    assert gp.success_count > 0
    assert [item.simple_regret_bpm for item in gp.episodes[0].steps] == [
        item.simple_regret_bpm for item in again.strategies[2].episodes[0].steps
    ]
