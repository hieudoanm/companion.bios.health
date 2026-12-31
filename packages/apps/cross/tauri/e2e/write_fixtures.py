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


def request(path: str, body: dict[str, Any] | None = None) -> bytes:
    data = None if body is None else json.dumps(body).encode()
    headers = {"content-type": "application/json"} if body is not None else {}
    req = urllib.request.Request(
        f"{BASE}{path}", data=data, headers=headers, method="POST" if body else "GET"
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
        env = os.environ.copy()
        env["BIOS_EXPERIMENT_DB"] = str(temporary_root / "experiments.sqlite3")
        env["BIOS_PENNSIEVE_CACHE"] = str(cache_root)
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
            }.items():
                write_bytes(name, request(path))

            pennsieve_cache = json_request("/api/datasets/pennsieve/cache")
            pennsieve_cache["cache_dir"] = (
                "/tmp/bios-companion-fixture-cache/pennsieve-349/version-1/raw"
            )
            write_json("pennsieve-cache.json", pennsieve_cache)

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
            write_json("experiment.json", experiment)
            write_json("experiments.json", json_request("/api/experiments"))
            experiment_id = experiment["experiment_id"]
            write_bytes(
                "experiment-steps.csv",
                request(f"/api/experiments/{experiment_id}/steps.csv"),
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
