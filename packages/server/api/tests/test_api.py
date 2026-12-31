import threading
import time
import xml.etree.ElementTree as ET

import h5py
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


def test_dose_response_endpoint_serializes_sparse_grid_null(monkeypatch) -> None:
    import bios_api.app as app_module

    def sparse_matrix():
        return {
            "frequencies_hz": [2.0, 10.0],
            "currents_ma": [0.25, 1.0],
            "cardiac_response_bpm": [[-1.0, None], [None, -4.0]],
            "neural_response": [[0.1, None], [None, 0.4]],
            "trial_counts": [[1, 0], [0, 1]],
        }

    monkeypatch.setattr(app_module, "dose_response_matrix", sparse_matrix)
    response = client().get("/api/datasets/demo/dose-response")
    assert response.status_code == 200
    body = response.json()
    assert body["cardiac_response_bpm"] == [[-1.0, None], [None, -4.0]]
    assert body["neural_response"] == [[0.1, None], [None, 0.4]]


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
    grid = body["strategies"][0]
    gp = body["strategies"][2]
    assert len(gp["steps"]) == 8
    assert grid["final_regret_bpm"] > 0.0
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
    assert body["trial_source"]["kind"] == "synthetic-generator"
    assert "not experimental evidence" in body["evidence_boundary"]
    assert body["parameter_ranges"]["frequency_hz"] == {"min": 2.0, "max": 30.0}
    assert body["offline_optimizer"]["method"] == "gp-expected-improvement"
    assert body["offline_optimizer"]["seed"] == 42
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


def test_response_surface_endpoint() -> None:
    response = client().get("/api/datasets/demo/response-surface")
    assert response.status_code == 200
    body = response.json()
    assert body["schema_version"] == "bioscompanion.response-surface.v1"
    assert len(body["frequencies_hz"]) == 29
    assert len(body["currents_ma"]) == 25
    assert len(body["gp_mean_bpm"]) == 29
    assert len(body["gp_mean_bpm"][0]) == 25
    assert min(min(row) for row in body["gp_std_bpm"]) >= 0.0
    assert min(min(row) for row in body["acquisition"]) >= 0.0


def test_optimization_experiment_journal_and_csv(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BIOS_EXPERIMENT_DB", str(tmp_path / "experiments.sqlite3"))
    created = client().post(
        "/api/experiments/optimization",
        json={"budget": 6, "seed": 42, "maximize": False},
    )
    assert created.status_code == 200
    experiment = created.json()
    assert experiment["schema_version"] == "bioscompanion.optimization-episode.v1"
    assert experiment["status"] == "completed"
    assert experiment["seed"] == 42
    assert len(experiment["steps"]) == 6
    assert experiment["steps"][0]["predicted_mean_bpm"] is None
    assert experiment["steps"][2]["predicted_mean_bpm"] is not None

    listed = client().get("/api/experiments")
    assert listed.status_code == 200
    assert listed.json()[0]["experiment_id"] == experiment["experiment_id"]
    assert "steps" not in listed.json()[0]

    detail = client().get(f"/api/experiments/{experiment['experiment_id']}")
    assert detail.status_code == 200
    assert detail.json()["experiment_id"] == experiment["experiment_id"]

    csv_response = client().get(f"/api/experiments/{experiment['experiment_id']}/steps.csv")
    assert csv_response.status_code == 200
    lines = csv_response.text.strip().splitlines()
    assert len(lines) == 7
    assert lines[0].startswith("experiment_id,step,frequency_hz")
    assert experiment["experiment_id"] in lines[1]

    missing = client().get("/api/experiments/missing-experiment")
    assert missing.status_code == 404


def test_trials_include_optional_provenance_fields() -> None:
    response = client().get("/api/datasets/demo/trials")
    assert response.status_code == 200
    first = response.json()[0]
    assert "stimulation_duration_s" in first
    assert "neural_channel" in first
    assert "source_trial_id" in first


def test_json_report_export_converts_sparse_grid_nan_to_null(monkeypatch) -> None:
    import bios_api.exports as exports

    original = exports.dose_response_matrix

    def sparse_matrix():
        return {
            "frequencies_hz": [2.0, 10.0],
            "currents_ma": [0.25, 1.0],
            "cardiac_response_bpm": [[-1.0, np.nan], [np.nan, -4.0]],
            "neural_response": [[0.1, np.nan], [np.nan, 0.4]],
            "trial_counts": [[1, 0], [0, 1]],
        }

    monkeypatch.setattr(exports, "dose_response_matrix", sparse_matrix)
    try:
        response = client().get("/api/export/report.json")
        assert response.status_code == 200
        body = response.json()
        assert body["dose_response"]["cardiac_response_bpm"] == [[-1.0, None], [None, -4.0]]
    finally:
        monkeypatch.setattr(exports, "dose_response_matrix", original)


def test_pennsieve_index_endpoints(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BIOS_PENNSIEVE_CACHE", str(tmp_path))
    missing = client().get("/api/datasets/pennsieve/index")
    assert missing.status_code == 404

    rebuilt = client().post("/api/datasets/pennsieve/index")
    assert rebuilt.status_code == 200
    body = rebuilt.json()
    assert body["schema_version"] == "bioscompanion.pennsieve-index.v1"
    assert body["subject_count"] == 0
    assert body["index_path"].endswith("pennsieve-index.json")

    loaded = client().get("/api/datasets/pennsieve/index")
    assert loaded.status_code == 200
    assert loaded.json()["schema_version"] == "bioscompanion.pennsieve-index.v1"


def _write_import_job_source(path) -> None:
    with h5py.File(path, "w") as store:
        subject = store.create_group("subject-1")
        stimulation = subject.create_group("stim-001")
        ecg_rate = 100.0
        neural_rate = 200.0
        ecg_count = 200
        neural_count = 400
        ecg_time = 1_000.0 + np.arange(ecg_count) / ecg_rate
        neural_time = 1_000.0 + np.arange(neural_count) / neural_rate
        stim_timing = np.full(neural_count, -1.0)
        stim_timing[100:104] = 1.0
        ecg = stimulation.create_dataset(
            "ecg",
            data=np.column_stack([ecg_time, np.sin(ecg_time), np.cos(ecg_time)]),
        )
        ecg.attrs["_column_names"] = np.asarray(
            ["timestamps", "raw_ecg", "processed_ecg"], dtype=object
        )
        ecg.attrs["frequency_hz"] = ecg_rate
        neural = stimulation.create_dataset(
            "neural",
            data=np.column_stack(
                [neural_time, np.sin(neural_time), np.cos(neural_time), stim_timing]
            ),
        )
        neural.attrs["_column_names"] = np.asarray(
            ["timestamps", "record1", "record2", "stim_timing"], dtype=object
        )
        neural.attrs["frequency_hz"] = neural_rate
        stimulation.attrs["frequency_Hz"] = 10.0
        stimulation.attrs["current_uA"] = 500.0


def test_pennsieve_import_job_lifecycle(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BIOS_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    source = tmp_path / "subject-1.hdf5"
    output = tmp_path / "canonical.h5"
    _write_import_job_source(source)

    api = client()
    created = api.post(
        "/api/jobs/pennsieve-import",
        json={
            "input_path": str(source),
            "output_path": str(output),
            "target_rate_hz": 100.0,
            "max_trials": 1,
            "force": False,
        },
    )
    assert created.status_code == 200
    job = created.json()
    assert job["kind"] == "pennsieve-import"
    assert job["progress_total"] == 1

    final = job
    for _ in range(100):
        response = api.get(f"/api/jobs/{job['job_id']}")
        assert response.status_code == 200
        final = response.json()
        if final["status"] in {"completed", "failed", "canceled"}:
            break
        time.sleep(0.05)
    assert final["status"] == "completed"
    assert final["progress_completed"] == 1
    assert final["result"]["trial_count"] == 1
    assert output.is_file()

    listed = api.get("/api/jobs")
    assert listed.status_code == 200
    assert listed.json()[0]["job_id"] == job["job_id"]

    cancel = api.post(f"/api/jobs/{job['job_id']}/cancel")
    assert cancel.status_code == 409

    duplicate = api.post(
        "/api/jobs/pennsieve-import",
        json={"input_path": str(source), "output_path": str(output), "target_rate_hz": 100.0},
    )
    assert duplicate.status_code == 422


def test_api_remains_responsive_during_import_and_cancels_queued_job(monkeypatch, tmp_path) -> None:
    import bios_api.jobs as jobs_module

    monkeypatch.setenv("BIOS_JOB_DB", str(tmp_path / "jobs.sqlite3"))
    source = tmp_path / "subject-1.hdf5"
    _write_import_job_source(source)
    started = threading.Event()
    release = threading.Event()
    original_import = jobs_module.import_pennsieve_hdf5

    def blocking_import(*args, **kwargs):
        started.set()
        if not release.wait(timeout=5.0):
            raise RuntimeError("test release timed out")
        return original_import(*args, **kwargs)

    monkeypatch.setattr(jobs_module, "import_pennsieve_hdf5", blocking_import)
    api = client()
    first = api.post(
        "/api/jobs/pennsieve-import",
        json={
            "input_path": str(source),
            "output_path": str(tmp_path / "first.h5"),
            "target_rate_hz": 100.0,
            "max_trials": 1,
        },
    )
    assert first.status_code == 200
    assert started.wait(timeout=2.0)

    before = time.perf_counter()
    health = api.get("/api/health")
    elapsed = time.perf_counter() - before
    assert health.status_code == 200
    assert elapsed < 1.0

    second = api.post(
        "/api/jobs/pennsieve-import",
        json={
            "input_path": str(source),
            "output_path": str(tmp_path / "second.h5"),
            "target_rate_hz": 100.0,
            "max_trials": 1,
        },
    )
    assert second.status_code == 200
    canceled = api.post(f"/api/jobs/{second.json()['job_id']}/cancel")
    assert canceled.status_code == 200
    assert canceled.json()["status"] == "canceled"

    release.set()
    final = first.json()
    for _ in range(100):
        final = api.get(f"/api/jobs/{first.json()['job_id']}").json()
        if final["status"] in {"completed", "failed", "canceled"}:
            break
        time.sleep(0.05)
    assert final["status"] == "completed"


def test_pennsieve_hdf5_files_endpoint(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BIOS_PENNSIEVE_CACHE", str(tmp_path))
    raw_root, _ = cache_layout(tmp_path)
    source = raw_root / "files" / "primary" / "sub-1" / "subject-1.hdf5"
    source.parent.mkdir(parents=True)
    source.write_bytes(b"not-validated-here")
    response = client().get("/api/datasets/pennsieve/hdf5-files")
    assert response.status_code == 200
    body = response.json()
    assert body[0]["path"] == str(source)
    assert body[0]["relative_path"] == "files/primary/sub-1/subject-1.hdf5"
    assert body[0]["file_size_bytes"] == source.stat().st_size


def test_visual_svg_and_pdf_report_exports() -> None:
    svg_response = client().get("/api/export/report.svg")
    assert svg_response.status_code == 200
    assert svg_response.headers["content-type"].startswith("image/svg+xml")
    assert "bios-companion-report.svg" in svg_response.headers["content-disposition"]
    assert svg_response.text.startswith("<svg")
    assert "bioscompanion.visual-report.v1" in svg_response.text
    assert "offline GP optimizer seed 42" in svg_response.text
    assert "source synthetic-generator" in svg_response.text
    assert "not experimental evidence" in svg_response.text
    opening = svg_response.text.split("</svg>", 1)[0]
    nested_start = opening.find("<svg", 1)
    assert nested_start > 0
    nested_opening = opening[nested_start : opening.find(">", nested_start)]
    assert nested_opening.count("width=") == 1
    assert nested_opening.count("height=") == 1
    ET.fromstring(svg_response.text)
    assert "not a medical device" in svg_response.text

    pdf_response = client().get("/api/export/report.pdf")
    assert pdf_response.status_code == 200
    assert pdf_response.headers["content-type"] == "application/pdf"
    assert pdf_response.content.startswith(b"%PDF")
    assert len(pdf_response.content) > 1000


def test_visual_svg_report_is_byte_deterministic() -> None:
    first = client().get("/api/export/report.svg")
    second = client().get("/api/export/report.svg")
    assert first.status_code == second.status_code == 200
    assert first.content == second.content


def test_visual_report_renderer_can_be_forced_to_builtin(monkeypatch) -> None:
    monkeypatch.setenv("BIOS_REPORT_RENDERER", "builtin")
    from bios_api.reports import visual_report_svg

    svg, renderer = visual_report_svg()
    assert renderer == "builtin-deterministic-svg"
    assert svg.startswith("<svg")


def test_visual_pdf_report_is_byte_deterministic() -> None:
    first = client().get("/api/export/report.pdf")
    second = client().get("/api/export/report.pdf")
    assert first.status_code == second.status_code == 200
    assert first.content == second.content
