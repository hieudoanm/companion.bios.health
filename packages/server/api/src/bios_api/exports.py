"""Deterministic CSV and JSON report exports."""

import csv
import io
import math
from typing import Any

from bioscore.experiment import run_gp_optimization_episode
from biosdata.manifest import bios_sparc_vns_manifest

from bios_api.benchmarks import benchmark_report, multiseed_benchmark_report
from bios_api.demo import dose_response_matrix, response_oracle, trial_source, trial_summaries
from bios_api.models import OptimizationEpisodeModel
from bios_api.surface import response_surface


def json_safe(value: Any) -> Any:
    """Convert non-finite floating-point values to JSON null recursively."""

    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    return value


def trials_csv() -> str:
    """Serialize trial-level extracted biomarkers as CSV."""

    output = io.StringIO()
    fieldnames = [
        "subject_id",
        "trial_id",
        "frequency_hz",
        "current_ma",
        "sample_rate_hz",
        "stimulation_onset_s",
        "pre_rate_bpm",
        "post_rate_bpm",
        "delta_bpm",
        "relative_delta",
        "minimum_rate_bpm",
        "maximum_rate_bpm",
        "peak_count",
        "neural_amplitude",
        "neural_latency_ms",
        "neural_signal_to_baseline",
        "stimulation_duration_s",
        "pulse_width_us",
        "polarity",
        "stim_shape",
        "neural_channel",
        "ecg_column",
        "source_trial_id",
        "source_ecg_sample_rate_hz",
        "source_neural_sample_rate_hz",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for trial in trial_summaries():
        writer.writerow(
            {
                "subject_id": trial.subject_id,
                "trial_id": trial.trial_id,
                "frequency_hz": trial.frequency_hz,
                "current_ma": trial.current_ma,
                "sample_rate_hz": trial.sample_rate_hz,
                "stimulation_onset_s": trial.stimulation_onset_s,
                "pre_rate_bpm": trial.ecg_analysis.pre_rate_bpm,
                "post_rate_bpm": trial.ecg_analysis.post_rate_bpm,
                "delta_bpm": trial.ecg_analysis.delta_bpm,
                "relative_delta": trial.ecg_analysis.relative_delta,
                "minimum_rate_bpm": trial.ecg_analysis.minimum_rate_bpm,
                "maximum_rate_bpm": trial.ecg_analysis.maximum_rate_bpm,
                "peak_count": trial.ecg_analysis.peak_count,
                "neural_amplitude": trial.neural_analysis.amplitude,
                "neural_latency_ms": trial.neural_analysis.latency_ms,
                "neural_signal_to_baseline": trial.neural_analysis.signal_to_baseline,
                "stimulation_duration_s": trial.stimulation_duration_s,
                "pulse_width_us": trial.pulse_width_us,
                "polarity": trial.polarity,
                "stim_shape": trial.stim_shape,
                "neural_channel": trial.neural_channel,
                "ecg_column": trial.ecg_column,
                "source_trial_id": trial.source_trial_id,
                "source_ecg_sample_rate_hz": trial.source_ecg_sample_rate_hz,
                "source_neural_sample_rate_hz": trial.source_neural_sample_rate_hz,
            }
        )
    return output.getvalue()


def benchmarks_csv() -> str:
    """Serialize every multi-seed benchmark oracle evaluation as CSV."""

    output = io.StringIO()
    fieldnames = [
        "strategy",
        "seed",
        "step",
        "frequency_hz",
        "current_ma",
        "response_bpm",
        "best_response_bpm",
        "best_frequency_hz",
        "best_current_ma",
        "simple_regret_bpm",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    report = multiseed_benchmark_report()
    for strategy in report.strategies:
        for episode in strategy.episodes:
            for step in episode.steps:
                writer.writerow(
                    {
                        "strategy": episode.strategy,
                        "seed": episode.seed,
                        "step": step.step,
                        "frequency_hz": step.frequency_hz,
                        "current_ma": step.current_ma,
                        "response_bpm": step.response_bpm,
                        "best_response_bpm": step.best_response_bpm,
                        "best_frequency_hz": step.best_frequency_hz,
                        "best_current_ma": step.best_current_ma,
                        "simple_regret_bpm": step.simple_regret_bpm,
                    }
                )
    return output.getvalue()


def experiment_steps_csv(experiment: OptimizationEpisodeModel) -> str:
    """Serialize one optimization experiment's oracle-evaluation steps as CSV."""

    output = io.StringIO()
    fieldnames = [
        "experiment_id",
        "step",
        "frequency_hz",
        "current_ma",
        "response_bpm",
        "predicted_mean_bpm",
        "predicted_std_bpm",
        "acquisition",
        "best_response_bpm",
        "best_frequency_hz",
        "best_current_ma",
        "simple_regret_bpm",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for step in experiment.steps:
        writer.writerow(
            {
                "experiment_id": experiment.experiment_id,
                "step": step.step,
                "frequency_hz": step.frequency_hz,
                "current_ma": step.current_ma,
                "response_bpm": step.response_bpm,
                "predicted_mean_bpm": step.predicted_mean_bpm,
                "predicted_std_bpm": step.predicted_std_bpm,
                "acquisition": step.acquisition,
                "best_response_bpm": step.best_response_bpm,
                "best_frequency_hz": step.best_frequency_hz,
                "best_current_ma": step.best_current_ma,
                "simple_regret_bpm": step.simple_regret_bpm,
            }
        )
    return output.getvalue()


def report_payload() -> dict[str, Any]:
    """Build a deterministic machine-readable analysis report payload."""

    summaries = trial_summaries()
    strongest = min(summaries, key=lambda trial: trial.ecg_analysis.delta_bpm)
    oracle_x, oracle_y = response_oracle()
    source_kind, source_detail, _source_count = trial_source()
    frequencies = sorted({float(trial.frequency_hz) for trial in summaries})
    currents = sorted({float(trial.current_ma) for trial in summaries})
    offline_optimizer = run_gp_optimization_episode(
        oracle_x,
        oracle_y,
        budget=8,
        maximize=False,
        seed=42,
    )
    return json_safe(
        {
            "schema_version": "bioscompanion.report.v1",
            "generator": "bios-api",
            "safety_boundary": (
                "Research and education use only; not a medical device, clinical dosing system, "
                "or stimulation-hardware controller."
            ),
            "evidence_boundary": (
                (
                    "Deterministic synthetic demo data is development evidence only, "
                    "not experimental evidence."
                )
                if source_kind.startswith("synthetic")
                else (
                    "Normalized research data requires signal-quality and metric validation "
                    "before scientific inference."
                )
            ),
            "dataset": bios_sparc_vns_manifest().model_dump(),
            "trial_count": len(summaries),
            "subject_count": len({trial.subject_id for trial in summaries}),
            "trial_source": {
                "kind": source_kind,
                "detail": source_detail,
            },
            "parameter_ranges": {
                "frequency_hz": {
                    "min": frequencies[0] if frequencies else None,
                    "max": frequencies[-1] if frequencies else None,
                },
                "current_ma": {
                    "min": currents[0] if currents else None,
                    "max": currents[-1] if currents else None,
                },
            },
            "strongest_demo_response": {
                "trial_id": strongest.trial_id,
                "frequency_hz": strongest.frequency_hz,
                "current_ma": strongest.current_ma,
                "delta_bpm": strongest.ecg_analysis.delta_bpm,
            },
            "offline_optimizer": {
                "method": "gp-expected-improvement",
                "objective": "minimize cardiac_response_bpm on the local offline response oracle",
                "budget": offline_optimizer.budget,
                "seed": offline_optimizer.seed,
                "best_response_bpm": offline_optimizer.best_response_bpm,
                "best_frequency_hz": offline_optimizer.best_frequency_hz,
                "best_current_ma": offline_optimizer.best_current_ma,
                "evaluations_to_best": offline_optimizer.evaluations_to_best,
                "final_regret_bpm": offline_optimizer.final_regret_bpm,
            },
            "dose_response": dose_response_matrix(),
            "response_surface": response_surface().model_dump(),
            "benchmarks": benchmark_report().model_dump(),
            "multiseed_benchmarks": multiseed_benchmark_report().model_dump(),
            "trials": [trial.model_dump() for trial in summaries],
        }
    )
