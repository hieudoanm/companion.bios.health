"""Persistent local optimization-experiment journal."""

import json
import os
import sqlite3
import uuid
from datetime import UTC, datetime
from pathlib import Path

from bioscore.experiment import OptimizationEpisodeResult, run_gp_optimization_episode

from bios_api.demo import response_oracle
from bios_api.models import (
    ExperimentSummaryModel,
    OptimizationEpisodeModel,
    OptimizationExperimentRequest,
    OptimizationStepModel,
)

EXPERIMENT_SCHEMA_VERSION = "bioscompanion.optimization-episode.v1"
OBJECTIVE = "minimize cardiac_response_bpm on the local offline response oracle"


def experiment_database_path() -> Path:
    """Return the configured local experiment journal path."""

    configured = os.environ.get("BIOS_EXPERIMENT_DB", "").strip()
    if configured:
        return Path(configured)
    return Path.home() / ".cache" / "bios-companion" / "experiments.sqlite3"


def _connect() -> sqlite3.Connection:
    path = experiment_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS experiments (
            experiment_id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL,
            kind TEXT NOT NULL,
            status TEXT NOT NULL,
            budget INTEGER NOT NULL,
            seed INTEGER,
            best_response_bpm REAL NOT NULL,
            best_frequency_hz REAL NOT NULL,
            best_current_ma REAL NOT NULL,
            final_regret_bpm REAL NOT NULL,
            payload_json TEXT NOT NULL
        )
        """
    )
    return connection


def _step_models(result: OptimizationEpisodeResult) -> list[OptimizationStepModel]:
    return [OptimizationStepModel(**step.__dict__) for step in result.steps]


def run_optimization_experiment(
    request: OptimizationExperimentRequest,
) -> OptimizationEpisodeModel:
    """Run a fast offline episode synchronously and persist its immutable payload."""

    x, y = response_oracle()
    result = run_gp_optimization_episode(
        x,
        y,
        budget=request.budget,
        maximize=request.maximize,
        seed=request.seed,
    )
    created = datetime.now(UTC).isoformat().replace("+00:00", "Z")
    experiment_id = f"opt-{created.replace(':', '').replace('.', '')}-{uuid.uuid4().hex[:8]}"
    model = OptimizationEpisodeModel(
        schema_version=EXPERIMENT_SCHEMA_VERSION,
        experiment_id=experiment_id,
        created_at=created,
        status="completed",
        objective=(
            "maximize cardiac_response_bpm on the local offline response oracle"
            if request.maximize
            else OBJECTIVE
        ),
        budget=result.budget,
        maximize=result.maximize,
        seed=result.seed,
        best_response_bpm=result.best_response_bpm,
        best_frequency_hz=result.best_frequency_hz,
        best_current_ma=result.best_current_ma,
        evaluations_to_best=result.evaluations_to_best,
        final_regret_bpm=result.final_regret_bpm,
        steps=_step_models(result),
    )
    with _connect() as connection:
        connection.execute(
            """
            INSERT INTO experiments (
                experiment_id, created_at, kind, status, budget, seed,
                best_response_bpm, best_frequency_hz, best_current_ma,
                final_regret_bpm, payload_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                experiment_id,
                created,
                "gp-expected-improvement",
                "completed",
                result.budget,
                result.seed,
                result.best_response_bpm,
                result.best_frequency_hz,
                result.best_current_ma,
                result.final_regret_bpm,
                model.model_dump_json(),
            ),
        )
    return model


def list_experiments(limit: int = 100) -> list[ExperimentSummaryModel]:
    """List recent experiment metadata newest-first without payload steps."""

    with _connect() as connection:
        rows = connection.execute(
            """
            SELECT experiment_id, created_at, kind, status, budget, seed,
                   best_response_bpm, best_frequency_hz, best_current_ma, final_regret_bpm
            FROM experiments
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (int(limit),),
        ).fetchall()
    return [
        ExperimentSummaryModel(
            experiment_id=str(row["experiment_id"]),
            created_at=str(row["created_at"]),
            kind=str(row["kind"]),
            status=str(row["status"]),
            budget=int(row["budget"]),
            seed=None if row["seed"] is None else int(row["seed"]),
            best_response_bpm=float(row["best_response_bpm"]),
            best_frequency_hz=float(row["best_frequency_hz"]),
            best_current_ma=float(row["best_current_ma"]),
            final_regret_bpm=float(row["final_regret_bpm"]),
        )
        for row in rows
    ]


def get_experiment(experiment_id: str) -> OptimizationEpisodeModel | None:
    """Load one immutable experiment payload by identifier."""

    with _connect() as connection:
        row = connection.execute(
            "SELECT payload_json FROM experiments WHERE experiment_id = ?",
            (experiment_id,),
        ).fetchone()
    if row is None:
        return None
    payload = json.loads(str(row["payload_json"]))
    return OptimizationEpisodeModel.model_validate(payload)
