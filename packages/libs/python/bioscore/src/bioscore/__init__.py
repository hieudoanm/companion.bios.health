"""Scientific primitives for vagus-nerve stimulation analysis."""

from bioscore.benchmark import BenchmarkResult, BenchmarkStep, run_search_benchmarks
from bioscore.dosing import ResponseMatrix, ResponseObservation, build_response_matrix
from bioscore.ecg import ECGAnalysis, analyze_ecg_response, detect_r_peaks
from bioscore.neural import NeuralResponse, analyze_evoked_response
from bioscore.optimization import GaussianProcessSurrogate, propose_expected_improvement

__all__ = [
    "BenchmarkResult",
    "BenchmarkStep",
    "ECGAnalysis",
    "GaussianProcessSurrogate",
    "NeuralResponse",
    "ResponseMatrix",
    "ResponseObservation",
    "analyze_ecg_response",
    "analyze_evoked_response",
    "build_response_matrix",
    "detect_r_peaks",
    "propose_expected_improvement",
    "run_search_benchmarks",
]
