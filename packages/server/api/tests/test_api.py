import numpy as np
from biosdata.hdf5 import write_trials_hdf5
from biosdata.pennsieve import cache_layout
from biosdata.synthetic import generate_demo_trials
from fastapi.testclient import TestClient

from bios_api.app import create_app
from bios_api.demo import source_trials, trial_summaries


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


def test_benchmark_report_endpoint() -> None:
    response = client().get("/api/datasets/demo/benchmarks")
    assert response.status_code == 200
    body = response.json()
    assert body["schema_version"] == "bioscompanion.benchmark.v1"
    assert body["budget"] == 8
    assert [strategy["strategy"] for strategy in body["strategies"]] == [
        "grid",
        "random",
        "gp-expected-improvement",
    ]
    gp = body["strategies"][2]
    assert len(gp["steps"]) == 8
    assert gp["final_regret_bpm"] == 0.0


def test_source_endpoint() -> None:
    response = client().get("/api/datasets/demo/source")
    assert response.status_code == 200
    assert response.json() == {
        "kind": "synthetic-generator",
        "detail": "deterministic in-process demo trials",
        "trial_count": 24,
    }


def test_trials_csv_export() -> None:
    response = client().get("/api/export/trials.csv")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert "bios-companion-trials.csv" in response.headers["content-disposition"]
    lines = response.text.strip().splitlines()
    assert len(lines) == 25
    assert lines[0].startswith("subject_id,trial_id,frequency_hz")


def test_json_report_export() -> None:
    response = client().get("/api/export/report.json")
    assert response.status_code == 200
    assert "bios-companion-report.json" in response.headers["content-disposition"]
    body = response.json()
    assert body["schema_version"] == "bioscompanion.report.v1"
    assert body["trial_count"] == 24
    assert "benchmarks" in body
    assert "not a medical device" in body["safety_boundary"]


def test_hdf5_trial_store_source(monkeypatch, tmp_path) -> None:
    store = write_trials_hdf5(tmp_path / "trials.h5", generate_demo_trials()[:2])
    monkeypatch.setenv("BIOS_HDF5_TRIAL_STORE", str(store))
    source_trials.cache_clear()
    trial_summaries.cache_clear()
    try:
        response = client().get("/api/datasets/demo/source")
        assert response.status_code == 200
        assert response.json() == {"kind": "hdf5", "detail": str(store), "trial_count": 2}
        assert len(client().get("/api/datasets/demo/trials").json()) == 2
    finally:
        monkeypatch.delenv("BIOS_HDF5_TRIAL_STORE", raising=False)
        source_trials.cache_clear()
        trial_summaries.cache_clear()


def test_multiseed_benchmark_endpoint() -> None:
    response = client().get("/api/datasets/demo/benchmarks/multiseed")
    assert response.status_code == 200
    body = response.json()
    assert body["schema_version"] == "bioscompanion.multiseed-benchmark.v1"
    assert body["seeds"] == [11, 23, 37, 42, 73, 101]
    assert len(body["strategies"]) == 3
    gp = next(item for item in body["strategies"] if item["strategy"] == "gp-expected-improvement")
    assert gp["success_count"] == 6
    assert gp["mean_final_regret_bpm"] == 0.0
    assert len(gp["mean_regret_curve_bpm"]) == 8
    assert gp["episodes"][0]["seed"] in body["seeds"]


def test_benchmarks_csv_export() -> None:
    response = client().get("/api/export/benchmarks.csv")
    assert response.status_code == 200
    assert "bios-companion-benchmarks.csv" in response.headers["content-disposition"]
    lines = response.text.strip().splitlines()
    assert lines[0].startswith("strategy,seed,step")
    # 3 strategies × 6 seeds × 8 evaluations + header
    assert len(lines) == 145


def test_pennsieve_cache_endpoint(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BIOS_PENNSIEVE_CACHE", str(tmp_path))
    empty = client().get("/api/datasets/pennsieve/cache")
    assert empty.status_code == 200
    assert empty.json()["populated"] is False

    _, metadata = cache_layout(tmp_path)
    metadata.mkdir(parents=True)
    (metadata / "cache-manifest.json").write_text(
        '{"schema_version":"bioscompanion.pennsieve-cache.v1","file_count":20,"total_bytes":158228}'
    )
    populated = client().get("/api/datasets/pennsieve/cache")
    assert populated.status_code == 200
    assert populated.json()["populated"] is True
    assert populated.json()["file_count"] == 20
