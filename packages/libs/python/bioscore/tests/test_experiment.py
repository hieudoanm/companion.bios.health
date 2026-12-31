import numpy as np
import pytest

from bioscore.experiment import run_gp_optimization_episode


def grid() -> tuple[np.ndarray, np.ndarray]:
    frequencies = np.asarray([2.0, 10.0, 20.0, 30.0])
    currents = np.asarray([0.25, 1.0, 2.5])
    parameters = np.asarray(
        [[frequency, current] for frequency in frequencies for current in currents]
    )
    responses = []
    for frequency, current in parameters:
        responses.append(-25.0 * np.exp(-0.5 * ((frequency - 20.0) / 8.0) ** 2) * (current / 2.5))
    return parameters, np.asarray(responses)


def test_gp_episode_records_predictions_and_finds_optimum() -> None:
    parameters, responses = grid()
    result = run_gp_optimization_episode(parameters, responses, budget=8, maximize=False)

    assert len(result.steps) == 8
    assert result.steps[0].predicted_mean_bpm is None
    assert result.steps[1].predicted_std_bpm is None
    assert result.steps[2].predicted_mean_bpm is not None
    assert result.steps[2].predicted_std_bpm is not None
    assert result.steps[2].acquisition is not None
    assert result.best_response_bpm == pytest.approx(np.min(responses))
    assert result.final_regret_bpm == pytest.approx(0.0)
    assert result.evaluations_to_best <= 8
    assert len({(step.frequency_hz, step.current_ma) for step in result.steps}) == 8


def test_seeded_episode_is_deterministic() -> None:
    parameters, responses = grid()
    first = run_gp_optimization_episode(parameters, responses, budget=6, seed=37)
    second = run_gp_optimization_episode(parameters, responses, budget=6, seed=37)

    assert first.seed == 37
    assert [(step.frequency_hz, step.current_ma) for step in first.steps] == [
        (step.frequency_hz, step.current_ma) for step in second.steps
    ]


def test_episode_rejects_invalid_grid_or_initialization() -> None:
    parameters, responses = grid()
    with pytest.raises(ValueError, match="budget"):
        run_gp_optimization_episode(parameters, responses, budget=1)
    with pytest.raises(ValueError, match="distinct"):
        run_gp_optimization_episode(parameters, responses, initial_indices=(0, 0))
    with pytest.raises(ValueError, match="outside"):
        run_gp_optimization_episode(parameters, responses, initial_indices=(0, 99))
