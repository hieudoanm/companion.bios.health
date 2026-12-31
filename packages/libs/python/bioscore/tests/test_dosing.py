import pytest

from bioscore.dosing import ResponseObservation, build_response_matrix


def test_build_response_matrix_aggregates_mean() -> None:
    matrix = build_response_matrix(
        [
            ResponseObservation(10.0, 1.0, -10.0),
            ResponseObservation(10.0, 1.0, -20.0),
            ResponseObservation(20.0, 1.0, -5.0),
            ResponseObservation(10.0, 2.0, -30.0),
        ]
    )
    assert matrix["frequencies_hz"] == [10.0, 20.0]
    assert matrix["currents_ma"] == [1.0, 2.0]
    assert matrix["cardiac_response_bpm"][0][0] == pytest.approx(-15.0)
    assert matrix["cardiac_response_bpm"][1][1] is None
    assert matrix["neural_response"][1][1] is None
    assert matrix["trial_counts"][0][0] == 2
