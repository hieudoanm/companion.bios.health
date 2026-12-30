import numpy as np
from fastapi.testclient import TestClient

from bios_api.app import create_app


def client() -> TestClient:
    return TestClient(create_app())


def test_health() -> None:
    response = client().get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_datasets_include_public_manifest() -> None:
    response = client().get("/api/datasets")
    assert response.status_code == 200
    assert response.json()[0]["license"] == "CC-BY-4.0"


def test_trials_and_detail() -> None:
    api = client()
    response = api.get("/api/datasets/demo/trials")
    assert response.status_code == 200
    trials = response.json()
    assert len(trials) == 24
    first = trials[0]
    assert first["ecg_analysis"]["peak_count"] > 20

    detail = api.get(f"/api/datasets/demo/trials/{first['trial_id']}")
    assert detail.status_code == 200
    body = detail.json()
    assert len(body["time_s"]) == len(body["ecg"]) == len(body["neural"])
    assert body["downsampled"] is True


def test_dose_response() -> None:
    response = client().get("/api/datasets/demo/dose-response")
    assert response.status_code == 200
    body = response.json()
    assert body["frequencies_hz"] == [2.0, 10.0, 20.0, 30.0]
    assert body["currents_ma"] == [0.25, 1.0, 2.5]
    assert len(body["cardiac_response_bpm"]) == 4


def test_ecg_analysis_endpoint() -> None:
    sample_rate = 500.0
    duration = 20.0
    count = int(sample_rate * duration)
    time = np.arange(count) / sample_rate
    samples = np.zeros(count)
    for beat in np.arange(1.0, duration - 1.0, 60.0 / 90.0):
        samples += np.exp(-0.5 * ((time - beat) / 0.012) ** 2)
    response = client().post(
        "/api/analysis/ecg",
        json={
            "samples": samples.tolist(),
            "sample_rate_hz": sample_rate,
            "stimulation_onset_s": 10.0,
        },
    )
    assert response.status_code == 200
    assert response.json()["peak_count"] > 15


def test_bayesian_optimization_endpoint() -> None:
    response = client().post(
        "/api/optimization/bayesian",
        json={
            "parameters": [[2.0, 0.5], [10.0, 1.0], [20.0, 1.5], [30.0, 2.5]],
            "responses": [-2.0, -12.0, -20.0, -6.0],
            "candidates": [[2.0, 0.5], [10.0, 1.0], [20.0, 1.5], [30.0, 2.5]],
            "maximize": False,
        },
    )
    assert response.status_code == 200
    assert len(response.json()["candidate"]) == 2
