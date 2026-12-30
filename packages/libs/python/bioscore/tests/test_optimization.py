import numpy as np
import pytest

from bioscore.optimization import GaussianProcessSurrogate, propose_expected_improvement


def test_gaussian_process_surrogate_predicts_training_region() -> None:
    x = np.array([[2.0, 0.5], [10.0, 1.0], [20.0, 1.5], [30.0, 2.5]])
    y = np.array([-2.0, -12.0, -20.0, -6.0])
    surrogate = GaussianProcessSurrogate().fit(x, y)
    mean, std = surrogate.predict(np.array([[10.0, 1.0], [20.0, 1.5]]))
    assert mean.shape == (2,)
    assert std.shape == (2,)
    assert mean[0] == pytest.approx(-12.0, abs=3.0)


def test_expected_improvement_proposal() -> None:
    x = np.array([[2.0, 0.5], [10.0, 1.0], [20.0, 1.5], [30.0, 2.5]])
    y = np.array([-2.0, -12.0, -20.0, -6.0])
    surrogate = GaussianProcessSurrogate().fit(x, y)
    proposal = propose_expected_improvement(surrogate, x, y, maximize=False)
    assert len(proposal["candidate"]) == 2
    assert len(proposal["scores"]) == 4
