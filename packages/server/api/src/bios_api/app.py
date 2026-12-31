"""FastAPI application factory."""

import numpy as np
from bioscore.dosing import ResponseMatrix
from bioscore.ecg import analyze_ecg_response
from bioscore.optimization import GaussianProcessSurrogate, propose_expected_improvement
from biosdata.manifest import bios_sparc_vns_manifest
from biosdata.pennsieve import cache_status, default_cache_root
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from bios_api.benchmarks import benchmark_report, multiseed_benchmark_report
from bios_api.demo import (
    dose_response_matrix,
    downsample,
    find_summary,
    find_trial,
    trial_source,
    trial_summaries,
)
from bios_api.experiments import get_experiment, list_experiments, run_optimization_experiment
from bios_api.exports import benchmarks_csv, experiment_steps_csv, report_payload, trials_csv
from bios_api.models import (
    BayesianOptimizationRequest,
    BayesianOptimizationResponse,
    BenchmarkReportModel,
    DataSourceModel,
    DoseResponseMatrix,
    ECGAnalysisModel,
    ECGAnalysisRequest,
    ExperimentSummaryModel,
    HealthResponse,
    MultiSeedBenchmarkModel,
    OptimizationEpisodeModel,
    OptimizationExperimentRequest,
    PennsieveCacheStatusModel,
    ResponseSurfaceModel,
    TrialDetail,
    TrialSummary,
)
from bios_api.surface import response_surface


def create_app() -> FastAPI:
    app = FastAPI(
        title="BIOS Companion local API",
        version="0.0.1",
        description=(
            "Local-first research API for VNS dataset analysis and dose-response exploration."
        ),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:1420",
            "http://127.0.0.1:1420",
            "tauri://localhost",
        ],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    @app.get("/api/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok", service="bios-api", version="0.0.1")

    @app.get("/api/datasets")
    def datasets() -> list[dict[str, object]]:
        return [bios_sparc_vns_manifest().model_dump()]

    @app.get("/api/datasets/demo/trials", response_model=list[TrialSummary])
    def demo_trials() -> tuple[TrialSummary, ...]:
        return trial_summaries()

    @app.get("/api/datasets/demo/trials/{trial_id}", response_model=TrialDetail)
    def demo_trial_detail(trial_id: str) -> TrialDetail:
        trial = find_trial(trial_id)
        summary = find_summary(trial_id)
        if trial is None or summary is None:
            raise HTTPException(status_code=404, detail="trial not found")
        ecg, ecg_downsampled = downsample(trial.ecg)
        neural, neural_downsampled = downsample(trial.neural)
        stride = max(1, int(len(trial.ecg) / len(ecg)))
        time_s = (np.arange(len(ecg)) * stride / trial.sample_rate_hz).tolist()
        return TrialDetail(
            **summary.model_dump(),
            time_s=[float(value) for value in time_s],
            ecg=[float(value) for value in ecg],
            neural=[float(value) for value in neural],
            downsampled=ecg_downsampled or neural_downsampled,
        )

    @app.get("/api/datasets/demo/dose-response", response_model=DoseResponseMatrix)
    def demo_dose_response() -> ResponseMatrix:
        return dose_response_matrix()

    @app.get("/api/datasets/demo/source", response_model=DataSourceModel)
    def demo_source() -> DataSourceModel:
        kind, detail, count = trial_source()
        return DataSourceModel(kind=kind, detail=detail, trial_count=count)

    @app.get("/api/datasets/demo/response-surface", response_model=ResponseSurfaceModel)
    def demo_response_surface() -> ResponseSurfaceModel:
        try:
            return response_surface()
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.get("/api/datasets/demo/benchmarks", response_model=BenchmarkReportModel)
    def demo_benchmarks() -> BenchmarkReportModel:
        return benchmark_report()

    @app.get(
        "/api/datasets/demo/benchmarks/multiseed",
        response_model=MultiSeedBenchmarkModel,
    )
    def demo_multiseed_benchmarks() -> MultiSeedBenchmarkModel:
        return multiseed_benchmark_report()

    @app.get("/api/datasets/pennsieve/cache", response_model=PennsieveCacheStatusModel)
    def pennsieve_cache() -> PennsieveCacheStatusModel:
        return PennsieveCacheStatusModel.model_validate(cache_status(default_cache_root()))

    @app.get("/api/experiments", response_model=list[ExperimentSummaryModel])
    def experiments() -> list[ExperimentSummaryModel]:
        return list_experiments()

    @app.post("/api/experiments/optimization", response_model=OptimizationEpisodeModel)
    def create_optimization_experiment(
        request: OptimizationExperimentRequest,
    ) -> OptimizationEpisodeModel:
        try:
            return run_optimization_experiment(request)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.get("/api/experiments/{experiment_id}", response_model=OptimizationEpisodeModel)
    def experiment_detail(experiment_id: str) -> OptimizationEpisodeModel:
        experiment = get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=404, detail="experiment not found")
        return experiment

    @app.get("/api/experiments/{experiment_id}/steps.csv")
    def experiment_steps_export(experiment_id: str) -> Response:
        experiment = get_experiment(experiment_id)
        if experiment is None:
            raise HTTPException(status_code=404, detail="experiment not found")
        return Response(
            content=experiment_steps_csv(experiment),
            media_type="text/csv; charset=utf-8",
            headers={
                "content-disposition": (
                    f'attachment; filename="bios-companion-{experiment_id}-steps.csv"'
                )
            },
        )

    @app.get("/api/export/trials.csv")
    def export_trials_csv() -> Response:
        return Response(
            content=trials_csv(),
            media_type="text/csv; charset=utf-8",
            headers={"content-disposition": 'attachment; filename="bios-companion-trials.csv"'},
        )

    @app.get("/api/export/benchmarks.csv")
    def export_benchmarks_csv() -> Response:
        return Response(
            content=benchmarks_csv(),
            media_type="text/csv; charset=utf-8",
            headers={"content-disposition": 'attachment; filename="bios-companion-benchmarks.csv"'},
        )

    @app.get("/api/export/report.json")
    def export_report_json() -> JSONResponse:
        return JSONResponse(
            content=report_payload(),
            headers={"content-disposition": 'attachment; filename="bios-companion-report.json"'},
        )

    @app.post("/api/analysis/ecg", response_model=ECGAnalysisModel)
    def ecg_analysis(request: ECGAnalysisRequest) -> ECGAnalysisModel:
        try:
            result = analyze_ecg_response(
                np.asarray(request.samples, dtype=np.float64),
                request.sample_rate_hz,
                request.stimulation_onset_s,
                pre_window_s=request.pre_window_s,
                post_window_s=request.post_window_s,
            )
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return ECGAnalysisModel(
            r_peaks=result.r_peaks,
            instantaneous_rate_bpm=result.instantaneous_rate_bpm,
            pre_rate_bpm=result.pre_rate_bpm,
            post_rate_bpm=result.post_rate_bpm,
            delta_bpm=result.delta_bpm,
            relative_delta=result.relative_delta,
            minimum_rate_bpm=result.minimum_rate_bpm,
            maximum_rate_bpm=result.maximum_rate_bpm,
            peak_count=result.peak_count,
        )

    @app.post("/api/optimization/bayesian", response_model=BayesianOptimizationResponse)
    def bayesian_optimization(
        request: BayesianOptimizationRequest,
    ) -> BayesianOptimizationResponse:
        try:
            surrogate = GaussianProcessSurrogate().fit(
                np.asarray(request.parameters, dtype=np.float64),
                np.asarray(request.responses, dtype=np.float64),
            )
            proposal = propose_expected_improvement(
                surrogate,
                np.asarray(request.candidates, dtype=np.float64),
                np.asarray(request.responses, dtype=np.float64),
                maximize=request.maximize,
            )
        except (ValueError, TypeError) as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return BayesianOptimizationResponse(**proposal)

    return app
