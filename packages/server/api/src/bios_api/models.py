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


class TrialDetail(TrialSummary):
    time_s: list[float]
    ecg: list[float]
    neural: list[float]
    downsampled: bool


class DoseResponseMatrix(BaseModel):
    frequencies_hz: list[float]
    currents_ma: list[float]
    cardiac_response_bpm: list[list[float]]
    neural_response: list[list[float]]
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
