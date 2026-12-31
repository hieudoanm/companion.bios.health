"""SQLite-backed local long-running import job runner."""

import json
import os
import sqlite3
import threading
import traceback
import uuid
from collections import deque
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from biosdata.hdf5 import write_trials_hdf5
from biosdata.pennsieve_hdf5 import import_pennsieve_hdf5
from biosdata.pennsieve_index import scan_subject_hdf5

JOB_SCHEMA_VERSION = "bioscompanion.jobs.v1"


def default_job_db() -> Path:
    configured = os.environ.get("BIOS_JOB_DB", "").strip()
    if configured:
        return Path(configured)
    return Path.home() / ".cache" / "bios-companion" / "jobs.sqlite3"


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


class JobStore:
    """Persistent job metadata plus one in-process background worker."""

    def __init__(self, path: str | Path | None = None) -> None:
        self.path = Path(path) if path is not None else default_job_db()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._condition = threading.Condition()
        self._queued: deque[str] = deque()
        self._write_lock = threading.Lock()
        self._initialize()
        self._recover_interrupted()
        for row in self._fetch_all(
            "SELECT job_id FROM jobs WHERE status = 'queued' ORDER BY created_at"
        ):
            self._queued.append(str(row["job_id"]))
        self._worker = threading.Thread(
            target=self._worker_loop,
            name="bios-companion-job-worker",
            daemon=True,
        )
        self._worker.start()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=30.0)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._write_lock, self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    schema_version TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    finished_at TEXT,
                    input_path TEXT NOT NULL,
                    output_path TEXT NOT NULL,
                    target_rate_hz REAL NOT NULL,
                    neural_channel TEXT NOT NULL,
                    ecg_column TEXT NOT NULL,
                    max_trials INTEGER,
                    force INTEGER NOT NULL,
                    progress_total INTEGER NOT NULL,
                    progress_completed INTEGER NOT NULL,
                    message TEXT NOT NULL,
                    error TEXT,
                    result_json TEXT
                )
                """
            )
            connection.commit()

    def _recover_interrupted(self) -> None:
        with self._write_lock, self._connect() as connection:
            connection.execute(
                """
                UPDATE jobs
                SET status = 'failed', finished_at = ?, error = ?
                WHERE status = 'running'
                """,
                (_utc_now(), "worker interrupted before completion"),
            )
            connection.commit()

    def _fetch_all(self, query: str, parameters: tuple[object, ...] = ()) -> list[sqlite3.Row]:
        with self._connect() as connection:
            return list(connection.execute(query, parameters).fetchall())

    def _fetch_one(self, query: str, parameters: tuple[object, ...] = ()) -> sqlite3.Row | None:
        rows = self._fetch_all(query, parameters)
        return rows[0] if rows else None

    @staticmethod
    def _serialize(row: sqlite3.Row) -> dict[str, Any]:
        result = json.loads(row["result_json"]) if row["result_json"] else None
        return {
            "schema_version": row["schema_version"],
            "job_id": row["job_id"],
            "kind": row["kind"],
            "status": row["status"],
            "created_at": row["created_at"],
            "started_at": row["started_at"],
            "finished_at": row["finished_at"],
            "input_path": row["input_path"],
            "output_path": row["output_path"],
            "target_rate_hz": row["target_rate_hz"],
            "neural_channel": row["neural_channel"],
            "ecg_column": row["ecg_column"],
            "max_trials": row["max_trials"],
            "force": bool(row["force"]),
            "progress_total": row["progress_total"],
            "progress_completed": row["progress_completed"],
            "message": row["message"],
            "error": row["error"],
            "result": result,
        }

    def create_pennsieve_import(
        self,
        *,
        input_path: str,
        output_path: str,
        target_rate_hz: float,
        neural_channel: str,
        ecg_column: str,
        max_trials: int | None,
        force: bool,
    ) -> dict[str, Any]:
        source = Path(input_path)
        if not source.is_file():
            raise ValueError(f"input HDF5 file does not exist: {source}")
        destination = Path(output_path)
        if destination.exists() and not force:
            raise ValueError(f"output HDF5 file already exists: {destination}")
        try:
            scanned = scan_subject_hdf5(source)
            scanned_subjects = scanned.get("subjects", [])
            total = (
                sum(
                    int(subject.get("stimulation_count", 0))
                    for subject in scanned_subjects
                    if isinstance(subject, dict)
                )
                if isinstance(scanned_subjects, list)
                else 0
            )
        except (OSError, ValueError):
            total = 0
        if max_trials is not None:
            total = min(total, max_trials)
        job_id = uuid.uuid4().hex
        with self._write_lock, self._connect() as connection:
            connection.execute(
                """
                INSERT INTO jobs (
                    job_id, schema_version, kind, status, created_at, input_path, output_path,
                    target_rate_hz, neural_channel, ecg_column, max_trials, force,
                    progress_total, progress_completed, message
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_id,
                    JOB_SCHEMA_VERSION,
                    "pennsieve-import",
                    "queued",
                    _utc_now(),
                    str(source),
                    str(destination),
                    float(target_rate_hz),
                    neural_channel,
                    ecg_column,
                    max_trials,
                    int(force),
                    total,
                    0,
                    "queued",
                ),
            )
            connection.commit()
        with self._condition:
            self._queued.append(job_id)
            self._condition.notify()
        job = self.get(job_id)
        if job is None:
            raise RuntimeError("created job could not be loaded")
        return job

    def list(self, *, limit: int = 30) -> list[dict[str, Any]]:
        rows = self._fetch_all(
            "SELECT * FROM jobs ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        return [self._serialize(row) for row in rows]

    def get(self, job_id: str) -> dict[str, Any] | None:
        row = self._fetch_one("SELECT * FROM jobs WHERE job_id = ?", (job_id,))
        return self._serialize(row) if row is not None else None

    def cancel(self, job_id: str) -> dict[str, Any] | None:
        with self._write_lock, self._connect() as connection:
            row = connection.execute(
                "SELECT status FROM jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
            if row is None:
                return None
            if row["status"] != "queued":
                raise ValueError("only queued jobs can be canceled")
            connection.execute(
                """
                UPDATE jobs SET status = 'canceled', finished_at = ?, message = ?
                WHERE job_id = ?
                """,
                (_utc_now(), "canceled before worker startup", job_id),
            )
            connection.commit()
        return self.get(job_id)

    def _update(self, job_id: str, **fields: object) -> None:
        assignments = ", ".join(f"{name} = ?" for name in fields)
        values = tuple(fields.values()) + (job_id,)
        with self._write_lock, self._connect() as connection:
            connection.execute(f"UPDATE jobs SET {assignments} WHERE job_id = ?", values)
            connection.commit()

    def _claim_running(self, job_id: str) -> bool:
        """Atomically transition one queued job to running."""

        with self._write_lock, self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE jobs
                SET status = 'running', started_at = ?, message = ?
                WHERE job_id = ? AND status = 'queued'
                """,
                (_utc_now(), "import started", job_id),
            )
            connection.commit()
            return cursor.rowcount == 1

    def _worker_loop(self) -> None:
        while True:
            with self._condition:
                while not self._queued:
                    self._condition.wait()
                job_id = self._queued.popleft()
            job = self.get(job_id)
            if job is None or job["status"] != "queued":
                continue
            self._run_import(job)

    def _progress_callback(self, job_id: str) -> Any:
        def update(completed: int, total: int) -> None:
            self._update(
                job_id,
                progress_completed=completed,
                progress_total=total,
                message=f"normalized {completed}/{total} stimulations",
            )

        return update

    def _run_import(self, job: dict[str, Any]) -> None:
        job_id = str(job["job_id"])
        if not self._claim_running(job_id):
            return
        try:
            destination = Path(str(job["output_path"]))
            if destination.exists() and not bool(job["force"]):
                raise ValueError(f"output HDF5 file already exists: {destination}")
            trials = import_pennsieve_hdf5(
                str(job["input_path"]),
                target_rate_hz=float(job["target_rate_hz"]),
                neural_channel=str(job["neural_channel"]),
                ecg_column=str(job["ecg_column"]),
                max_trials=job["max_trials"],
                progress_callback=self._progress_callback(job_id),
            )
            output = write_trials_hdf5(destination, trials)
            result = {
                "trial_count": len(trials),
                "subjects": sorted({trial.subject_id for trial in trials}),
                "samples_per_trial": min(len(trial.ecg) for trial in trials),
                "output_path": str(output),
            }
            self._update(
                job_id,
                status="completed",
                finished_at=_utc_now(),
                progress_completed=len(trials),
                progress_total=len(trials),
                message="import completed",
                result_json=json.dumps(result, sort_keys=True),
            )
        except Exception as error:
            self._update(
                job_id,
                status="failed",
                finished_at=_utc_now(),
                error=f"{error}\n{traceback.format_exc(limit=5)}",
                message="import failed",
            )
