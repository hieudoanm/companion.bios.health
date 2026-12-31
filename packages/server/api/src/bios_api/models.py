"""Pydantic API response and request models."""

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


class ECGAnalysisModel(BaseModel):
    r_peaks: list[int]
    instantaneous_rate_bpm: list[float]
    pre_rate_bpm: float
    post_rate_bpm: float
    delta_bpm: float
    relative_delta: float
    minimum_rate_bpm: float
    maximum_rate_bpm: float
    peak_count: int


class NeuralResponseModel(BaseModel):
    amplitude: float
    latency_ms: float
    baseline_mean: float
    baseline_std: float
    signal_to_baseline: float
    window_start_ms: float
    window_end_ms: float


class TrialSummary(BaseModel):
    subject_id: str
    trial_id: str
    frequency_hz: float
    current_ma: float
    sample_rate_hz: float
    stimulation_onset_s: float
    ecg_analysis: ECGAnalysisModel
    neural_analysis: NeuralResponseModel
    stimulation_duration_s: float | None = None
    pulse_width_us: float | None = None
    polarity: str | None = None
    stim_shape: str | None = None
    neural_channel: str | None = None
    ecg_column: str | None = None
    source_trial_id: str | None = None
    source_path: str | None = None
    source_ecg_sample_rate_hz: float | None = None
    source_neural_sample_rate_hz: float | None = None


class TrialDetail(TrialSummary):
    time_s: list[float]
    ecg: list[float]
    neural: list[float]
    downsampled: bool
    r_peak_times_s: list[float]


class DoseResponseMatrix(BaseModel):
    frequencies_hz: list[float]
    currents_ma: list[float]
    cardiac_response_bpm: list[list[float | None]]
    neural_response: list[list[float | None]]
    trial_counts: list[list[int]]


class ECGAnalysisRequest(BaseModel):
    samples: list[float] = Field(min_length=2)
    sample_rate_hz: float = Field(gt=0)
    stimulation_onset_s: float = Field(ge=0)
    pre_window_s: float = Field(default=5.0, gt=0)
    post_window_s: float = Field(default=10.0, gt=0)


class BayesianOptimizationRequest(BaseModel):
    parameters: list[list[float]]
    responses: list[float]
    candidates: list[list[float]]
    maximize: bool = False


class BayesianOptimizationResponse(BaseModel):
    candidate: list[float]
    acquisition: float
    predicted_mean: float
    predicted_std: float
    scores: list[float]


class DataSourceModel(BaseModel):
    kind: str
    detail: str
    trial_count: int


class BenchmarkStepModel(BaseModel):
    step: int
    frequency_hz: float
    current_ma: float
    response_bpm: float
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    simple_regret_bpm: float


class BenchmarkStrategyModel(BaseModel):
    strategy: str
    evaluations: int
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    evaluations_to_best: int
    final_regret_bpm: float
    steps: list[BenchmarkStepModel]


class BenchmarkReportModel(BaseModel):
    schema_version: str
    objective: str
    budget: int
    optimum_response_bpm: float
    optimum_frequency_hz: float
    optimum_current_ma: float
    strategies: list[BenchmarkStrategyModel]


class BenchmarkEpisodeModel(BenchmarkStrategyModel):
    seed: int


class MultiSeedStrategySummaryModel(BaseModel):
    strategy: str
    seed_count: int
    success_count: int
    success_rate: float
    mean_final_regret_bpm: float
    mean_evaluations_to_optimum: float | None
    mean_regret_curve_bpm: list[float]
    episodes: list[BenchmarkEpisodeModel]


class MultiSeedBenchmarkModel(BaseModel):
    schema_version: str
    budget: int
    seeds: list[int]
    regret_tolerance_bpm: float
    strategies: list[MultiSeedStrategySummaryModel]


class PennsieveCacheStatusModel(BaseModel):
    schema_version: str
    dataset_id: int
    version_id: int
    populated: bool
    cache_dir: str
    file_count: int
    total_bytes: int


class ResponseSurfaceModel(BaseModel):
    schema_version: str
    objective: str
    frequencies_hz: list[float]
    currents_ma: list[float]
    gp_mean_bpm: list[list[float]]
    gp_std_bpm: list[list[float]]
    acquisition: list[list[float]]


class OptimizationStepModel(BaseModel):
    step: int
    frequency_hz: float
    current_ma: float
    response_bpm: float
    predicted_mean_bpm: float | None
    predicted_std_bpm: float | None
    acquisition: float | None
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    simple_regret_bpm: float


class OptimizationEpisodeModel(BaseModel):
    schema_version: str
    experiment_id: str
    created_at: str
    status: str
    objective: str
    budget: int
    maximize: bool
    seed: int | None
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    evaluations_to_best: int
    final_regret_bpm: float
    steps: list[OptimizationStepModel]


class OptimizationExperimentRequest(BaseModel):
    budget: int = Field(default=8, ge=2, le=24)
    seed: int | None = Field(default=42, ge=0)
    maximize: bool = False


class ExperimentSummaryModel(BaseModel):
    experiment_id: str
    created_at: str
    kind: str
    status: str
    budget: int
    seed: int | None
    best_response_bpm: float
    best_frequency_hz: float
    best_current_ma: float
    final_regret_bpm: float


class PennsieveImportJobRequest(BaseModel):
    input_path: str = Field(min_length=1)
    output_path: str = Field(min_length=1)
    target_rate_hz: float = Field(default=5000.0, gt=0)
    neural_channel: str = Field(default="record1", min_length=1)
    ecg_column: str = Field(default="processed_ecg", min_length=1)
    max_trials: int | None = Field(default=None, ge=1)
    force: bool = False


class JobModel(BaseModel):
    schema_version: str
    job_id: str
    kind: str
    status: str
    created_at: str
    started_at: str | None
    finished_at: str | None
    input_path: str
    output_path: str
    target_rate_hz: float
    neural_channel: str
    ecg_column: str
    max_trials: int | None
    force: bool
    progress_total: int
    progress_completed: int
    message: str
    error: str | None
    result: dict[str, object] | None


class PennsieveHdf5FileModel(BaseModel):
    path: str
    relative_path: str
    file_size_bytes: int
