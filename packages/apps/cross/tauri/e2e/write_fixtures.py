"""Regenerate deterministic API fixtures used by screenshot capture.

The script starts the real FastAPI application against an isolated temporary
experiment journal, downloads the public endpoint payloads used by the
workbench, and writes them into e2e/fixtures/. It intentionally uses the same
parameterization as the interactive screenshot flow so visual captures remain
representative of the application rather than hand-authored mock data.
"""

from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[3]
API_DIR = REPO_ROOT / "packages" / "server" / "api"
FIXTURES = ROOT / "e2e" / "fixtures"
PORT = 8765
BASE = f"http://127.0.0.1:{PORT}"
FIXED_EXPERIMENT_ID = "fixture-optimization-run"
FIXED_EXPERIMENT_TIME = "2026-01-01T00:00:00+00:00"


def request(path: str, body: dict[str, Any] | None = None) -> bytes:
    data = None if body is None else json.dumps(body).encode()
    headers = {"content-type": "application/json"} if body is not None else {}
    req = urllib.request.Request(
        f"{BASE}{path}", data=data, headers=headers, method="POST" if body is not None else "GET"
    )
    with urllib.request.urlopen(req, timeout=20) as response:  # noqa: S310 - local ephemeral service
        return response.read()


def json_request(path: str, body: dict[str, Any] | None = None) -> Any:
    return json.loads(request(path, body).decode())


def write_bytes(name: str, payload: bytes) -> None:
    (FIXTURES / name).write_bytes(payload)


def write_json(name: str, payload: Any) -> None:
    write_bytes(
        name, json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
    )


def replace_strings(value: Any, replacements: dict[str, str]) -> Any:
    if isinstance(value, str):
        for old, new in replacements.items():
            value = value.replace(old, new)
        return value
    if isinstance(value, list):
        return [replace_strings(item, replacements) for item in value]
    if isinstance(value, dict):
        return {key: replace_strings(item, replacements) for key, item in value.items()}
    return value


def freeze_experiment(payload: Any) -> Any:
    if isinstance(payload, dict):
        payload = dict(payload)
        payload["experiment_id"] = FIXED_EXPERIMENT_ID
        payload["created_at"] = FIXED_EXPERIMENT_TIME
        return payload
    return payload


def create_fixture_source(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    helper = """
import sys
import h5py
import numpy as np
path = sys.argv[1]
with h5py.File(path, 'w') as store:
    subject = store.create_group('subject-1')
    stimulation = subject.create_group('stim-001')
    ecg_rate = 100.0
    neural_rate = 200.0
    ecg_count = 200
    neural_count = 400
    ecg_time = 1000.0 + np.arange(ecg_count) / ecg_rate
    neural_time = 1000.0 + np.arange(neural_count) / neural_rate
    stim_timing = np.full(neural_count, -1.0)
    stim_timing[100:104] = 1.0
    ecg_data = np.column_stack([ecg_time, np.sin(ecg_time), np.cos(ecg_time)])
    ecg = stimulation.create_dataset('ecg', data=ecg_data)
    ecg_columns = ['timestamps', 'raw_ecg', 'processed_ecg']
    ecg.attrs['_column_names'] = np.asarray(ecg_columns, dtype=object)
    ecg.attrs['frequency_hz'] = ecg_rate
    neural_data = np.column_stack(
        [neural_time, np.sin(neural_time), np.cos(neural_time), stim_timing]
    )
    neural = stimulation.create_dataset('neural', data=neural_data)
    neural_columns = ['timestamps', 'record1', 'record2', 'stim_timing']
    neural.attrs['_column_names'] = np.asarray(neural_columns, dtype=object)
    neural.attrs['frequency_hz'] = neural_rate
    stimulation.attrs['frequency_Hz'] = 20.0
    stimulation.attrs['current_uA'] = 1000.0
    stimulation.attrs['duration_s'] = 5.0
    stimulation.attrs['pulse_width_us'] = 500.0
"""
    subprocess.run(
        ["uv", "run", "python", "-c", helper, str(path)],
        cwd=API_DIR,
        check=True,
        capture_output=True,
    )


def wait_for_api(process: subprocess.Popen[bytes]) -> None:
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"API exited during startup with status {process.returncode}")
        try:
            json_request("/api/health")
            return
        except (OSError, urllib.error.URLError):
            time.sleep(0.2)
    raise TimeoutError("API did not become healthy within 30 seconds")


def main() -> int:
    FIXTURES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="bios-fixture-journal-") as temporary:
        temporary_root = Path(temporary)
        cache_root = temporary_root / "pennsieve-cache"
        cache_metadata = cache_root / "pennsieve-349" / "version-1" / "metadata"
        cache_metadata.mkdir(parents=True)
        (cache_metadata / "cache-manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": "bioscompanion.pennsieve-cache.v1",
                    "dataset_id": 349,
                    "version_id": 1,
                    "file_count": 20,
                    "total_bytes": 158228,
                    "files": [],
                }
            )
        )
        fixture_source = (
            cache_root
            / "pennsieve-349"
            / "version-1"
            / "raw"
            / "files"
            / "primary"
            / "sub-1"
            / "subject-1.hdf5"
        )
        create_fixture_source(fixture_source)
        fixture_output = temporary_root / "fixture-canonical.h5"
        env = os.environ.copy()
        env["BIOS_EXPERIMENT_DB"] = str(temporary_root / "experiments.sqlite3")
        env["BIOS_JOB_DB"] = str(temporary_root / "jobs.sqlite3")
        env["BIOS_PENNSIEVE_CACHE"] = str(cache_root)
        env["BIOS_REPORT_RENDERER"] = "builtin"
        process = subprocess.Popen(
            [
                "uv",
                "run",
                "uvicorn",
                "bios_api.app:create_app",
                "--factory",
                "--host",
                "127.0.0.1",
                "--port",
                str(PORT),
            ],
            cwd=API_DIR,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        try:
            wait_for_api(process)

            for name, path in {
                "datasets.json": "/api/datasets",
                "trials.json": "/api/datasets/demo/trials",
                "dose-response.json": "/api/datasets/demo/dose-response",
                "response-surface.json": "/api/datasets/demo/response-surface",
                "source.json": "/api/datasets/demo/source",
                "benchmarks.json": "/api/datasets/demo/benchmarks",
                "benchmarks-multiseed.json": "/api/datasets/demo/benchmarks/multiseed",
                "report.json": "/api/export/report.json",
                "trials.csv": "/api/export/trials.csv",
                "benchmarks.csv": "/api/export/benchmarks.csv",
                "report.svg": "/api/export/report.svg",
                "report.pdf": "/api/export/report.pdf",
            }.items():
                write_bytes(name, request(path))

            pennsieve_cache = json_request("/api/datasets/pennsieve/cache")
            pennsieve_cache["cache_dir"] = (
                "/tmp/bios-companion-fixture-cache/pennsieve-349/version-1/raw"
            )
            write_json("pennsieve-cache.json", pennsieve_cache)

            replacements = {
                str(cache_root): "/tmp/bios-companion-fixture-cache",
                str(temporary_root): "/tmp/bios-companion-fixture-work",
                "/private/tmp/bios-companion-fixture-cache": "/tmp/bios-companion-fixture-cache",
                "/private/tmp/bios-companion-fixture-work": "/tmp/bios-companion-fixture-work",
            }
            pennsieve_index = json_request("/api/datasets/pennsieve/index", {})
            pennsieve_index["generated_at"] = "2026-01-01T00:00:00+00:00"
            write_json(
                "pennsieve-index.json",
                replace_strings(pennsieve_index, replacements),
            )
            hdf5_files = json_request("/api/datasets/pennsieve/hdf5-files")
            write_json(
                "pennsieve-hdf5-files.json",
                replace_strings(hdf5_files, replacements),
            )

            created_job = json_request(
                "/api/jobs/pennsieve-import",
                {
                    "input_path": str(fixture_source),
                    "output_path": str(fixture_output),
                    "target_rate_hz": 100.0,
                    "max_trials": 1,
                    "force": True,
                },
            )
            final_job = created_job
            for _ in range(100):
                final_job = json_request(f"/api/jobs/{created_job['job_id']}")
                if final_job["status"] in {"completed", "failed", "canceled"}:
                    break
                time.sleep(0.05)
            if final_job["status"] != "completed":
                raise RuntimeError(f"fixture import job did not complete: {final_job}")
            jobs = json_request("/api/jobs")
            for job in jobs:
                job["job_id"] = "import-job"
                job["created_at"] = "2026-01-01T00:00:00+00:00"
                job["started_at"] = "2026-01-01T00:00:01+00:00"
                job["finished_at"] = "2026-01-01T00:00:02+00:00"
            write_json("jobs.json", replace_strings(jobs, replacements))

            trials = json.loads((FIXTURES / "trials.json").read_text())
            first_trial = trials[0]["trial_id"]
            write_bytes("trial-default.json", request(f"/api/datasets/demo/trials/{first_trial}"))

            matrix = json.loads((FIXTURES / "dose-response.json").read_text())
            parameters: list[list[float]] = []
            responses: list[float] = []
            for row, frequency in enumerate(matrix["frequencies_hz"]):
                for column, current in enumerate(matrix["currents_ma"]):
                    value = matrix["cardiac_response_bpm"][row][column]
                    if isinstance(value, (int, float)) and math.isfinite(value):
                        parameters.append([frequency, current])
                        responses.append(value)
            optimization = json_request(
                "/api/optimization/bayesian",
                {
                    "parameters": parameters,
                    "responses": responses,
                    "candidates": parameters,
                    "maximize": False,
                },
            )
            write_json("optimization.json", optimization)

            experiment = json_request(
                "/api/experiments/optimization",
                {"budget": 8, "seed": 42, "maximize": False},
            )
            write_json("experiment.json", freeze_experiment(experiment))
            experiments = [freeze_experiment(item) for item in json_request("/api/experiments")]
            write_json("experiments.json", experiments)
            experiment_id = experiment["experiment_id"]
            steps_csv = request(f"/api/experiments/{experiment_id}/steps.csv").decode()
            write_bytes(
                "experiment-steps.csv",
                steps_csv.replace(experiment_id, FIXED_EXPERIMENT_ID).encode(),
            )
        finally:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)

    print(f"wrote fixtures to {FIXTURES}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
