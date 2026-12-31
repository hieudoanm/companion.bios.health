"""Normalize the public BIOS/SPARC Pennsieve HDF5 layout.

The source archive stores ECG, heart-rate, and high-rate neural recordings as
numeric matrices with column names in HDF5 dataset attributes. This importer
turns synchronized ECG and one neural recording channel into the canonical
local trial-store representation. It is a derived-data normalization step, not
a byte-for-byte archival copy.
"""

import argparse
import json
import re
from collections.abc import Callable, Iterator
from fractions import Fraction
from pathlib import Path
from typing import Any

import h5py
import numpy as np
from scipy.signal import resample_poly

from biosdata.hdf5 import write_trials_hdf5
from biosdata.synthetic import TrialRecording

DEFAULT_TARGET_RATE_HZ = 5_000.0
DEFAULT_NEURAL_CHANNEL = "record1"
DEFAULT_ECG_COLUMN = "processed_ecg"


def _text(value: object) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, np.bytes_):
        return bytes(value).decode("utf-8")
    return str(value)


def _float_value(value: object, name: str) -> float:
    if isinstance(value, (int, float, np.integer, np.floating, str, bytes)):
        return float(value)
    raise TypeError(f"HDF5 attribute {name} must be numeric")


def _float_attr(attrs: Any, name: str) -> float:
    if name not in attrs:
        raise ValueError(f"stimulation group is missing numeric attribute {name}")
    return _float_value(attrs[name], name)


def _optional_float_attr(attrs: Any, name: str) -> float | None:
    if name not in attrs:
        return None
    return _float_value(attrs[name], name)


def _optional_text_attr(attrs: Any, name: str) -> str | None:
    if name not in attrs:
        return None
    return _text(attrs[name])


def _column_names(dataset: h5py.Dataset) -> list[str]:
    raw = dataset.attrs.get("_column_names")
    if raw is None:
        raise ValueError(f"dataset {dataset.name} is missing _column_names")
    return [_text(item) for item in list(raw)]


def _read_columns(dataset: h5py.Dataset) -> dict[str, np.ndarray]:
    """Read a matrix or compound dataset into named one-dimensional columns."""

    array = np.asarray(dataset[()])
    if array.dtype.names:
        return {
            str(name): np.asarray(array[str(name)], dtype=np.float64) for name in array.dtype.names
        }
    if array.ndim != 2:
        raise ValueError(f"dataset {dataset.name} must be a two-dimensional matrix")
    names = _column_names(dataset)
    if len(names) != array.shape[1]:
        raise ValueError(
            f"dataset {dataset.name} has {array.shape[1]} columns but {len(names)} names"
        )
    return {name: np.asarray(array[:, index], dtype=np.float64) for index, name in enumerate(names)}


def _timestamps(columns: dict[str, np.ndarray], context: str) -> np.ndarray:
    timestamps = columns.get("timestamps")
    if timestamps is None or timestamps.ndim != 1 or timestamps.size < 2:
        raise ValueError(f"{context} does not contain a valid timestamps column")
    deltas = np.diff(timestamps)
    if not np.all(np.isfinite(timestamps)) or float(np.median(deltas)) <= 0.0:
        raise ValueError(f"{context} timestamps are not finite increasing seconds")
    return timestamps


def _rate_from_dataset(
    dataset: h5py.Dataset,
    timestamps: np.ndarray,
    context: str,
) -> float:
    declared = dataset.attrs.get("frequency_hz")
    if declared is not None:
        return float(declared)
    return 1.0 / float(np.median(np.diff(timestamps)))


def _resample(values: np.ndarray, source_rate_hz: float, target_rate_hz: float) -> np.ndarray:
    if source_rate_hz <= 0.0 or target_rate_hz <= 0.0:
        raise ValueError("sample rates must be positive")
    if abs(source_rate_hz - target_rate_hz) / source_rate_hz < 1e-9:
        return np.asarray(values, dtype=np.float64).copy()
    ratio = Fraction(target_rate_hz / source_rate_hz).limit_denominator(2_000)
    ratio_error = abs(float(ratio) - target_rate_hz / source_rate_hz) / (
        target_rate_hz / source_rate_hz
    )
    if ratio_error > 1e-8:
        raise ValueError(
            f"cannot represent resampling ratio {source_rate_hz}->{target_rate_hz} exactly enough"
        )
    resampled = resample_poly(
        np.asarray(values, dtype=np.float64),
        ratio.numerator,
        ratio.denominator,
    )
    expected = max(2, int(round(values.size * target_rate_hz / source_rate_hz)))
    if resampled.size >= expected:
        return np.asarray(resampled[:expected], dtype=np.float64)
    padding = np.full(expected - resampled.size, resampled[-1], dtype=np.float64)
    return np.concatenate([np.asarray(resampled, dtype=np.float64), padding])


def _is_stimulation_group(value: object) -> bool:
    return isinstance(value, h5py.Group) and {"ecg", "neural"}.issubset(set(value.keys()))


def _subject_groups(store: h5py.File) -> Iterator[tuple[str, h5py.Group]]:
    direct = [key for key in store if _is_stimulation_group(store[key])]
    if direct:
        yield Path(str(store.filename)).stem, store
        return
    for key in sorted(store.keys()):
        group = store[key]
        if not isinstance(group, h5py.Group):
            continue
        if any(_is_stimulation_group(group[child]) for child in group):
            yield str(key), group


def _stimulation_onset_s(stim_timing: np.ndarray, neural_rate_hz: float) -> float:
    if stim_timing.size < 2 or not np.all(np.isfinite(stim_timing)):
        raise ValueError("neural stim_timing column is invalid")
    baseline_count = max(2, min(stim_timing.size, int(5.0 * neural_rate_hz)))
    baseline = float(np.median(stim_timing[:baseline_count]))
    scale = max(abs(baseline), float(np.max(np.abs(stim_timing))), 1.0)
    active = np.abs(stim_timing - baseline) > scale * 0.05
    indices = np.flatnonzero(active)
    if indices.size == 0:
        raise ValueError("could not detect stimulation onset from stim_timing")
    return float(indices[0] / neural_rate_hz)


def _safe_trial_id(subject_id: str, source_trial_id: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9_.-]+", "-", source_trial_id).strip("-.")
    return f"{subject_id}-{normalized}"


def _import_stimulation(
    subject_id: str,
    source_trial_id: str,
    group: h5py.Group,
    *,
    source_path: Path,
    target_rate_hz: float,
    neural_channel: str,
    ecg_column: str,
) -> TrialRecording:
    ecg_dataset = group.get("ecg")
    neural_dataset = group.get("neural")
    if not isinstance(ecg_dataset, h5py.Dataset) or not isinstance(neural_dataset, h5py.Dataset):
        raise ValueError(f"stimulation {source_trial_id} is missing ecg or neural datasets")

    ecg_columns = _read_columns(ecg_dataset)
    neural_columns = _read_columns(neural_dataset)
    ecg_timestamps = _timestamps(ecg_columns, f"{source_trial_id}/ecg")
    neural_timestamps = _timestamps(neural_columns, f"{source_trial_id}/neural")
    source_ecg_rate = _rate_from_dataset(ecg_dataset, ecg_timestamps, "ecg")
    source_neural_rate = _rate_from_dataset(neural_dataset, neural_timestamps, "neural")

    selected_ecg_column = ecg_column
    if selected_ecg_column not in ecg_columns and ecg_column == DEFAULT_ECG_COLUMN:
        selected_ecg_column = "raw_ecg"
    if selected_ecg_column not in ecg_columns:
        available = ", ".join(sorted(ecg_columns))
        raise ValueError(f"ECG column {ecg_column!r} not found; available columns: {available}")
    if neural_channel not in neural_columns:
        available = ", ".join(sorted(neural_columns))
        raise ValueError(
            f"neural channel {neural_channel!r} not found; available columns: {available}"
        )
    if "stim_timing" not in neural_columns:
        raise ValueError("neural data does not contain stim_timing")

    onset_s = _stimulation_onset_s(neural_columns["stim_timing"], source_neural_rate)
    ecg = _resample(ecg_columns[selected_ecg_column], source_ecg_rate, target_rate_hz)
    neural = _resample(neural_columns[neural_channel], source_neural_rate, target_rate_hz)
    shared_length = min(ecg.size, neural.size)
    if shared_length < int(target_rate_hz):
        raise ValueError(f"stimulation {source_trial_id} is too short after normalization")

    attrs = group.attrs
    return TrialRecording(
        subject_id=subject_id,
        trial_id=_safe_trial_id(subject_id, source_trial_id),
        frequency_hz=_float_attr(attrs, "frequency_Hz"),
        current_ma=_float_attr(attrs, "current_uA") / 1_000.0,
        sample_rate_hz=float(target_rate_hz),
        stimulation_onset_s=onset_s,
        neural=np.asarray(neural[:shared_length], dtype=np.float64),
        ecg=np.asarray(ecg[:shared_length], dtype=np.float64),
        stimulation_duration_s=_optional_float_attr(attrs, "duration_s"),
        pulse_width_us=_optional_float_attr(attrs, "pulse_width_us"),
        polarity=_optional_text_attr(attrs, "polarity"),
        stim_shape=_optional_text_attr(attrs, "stim_shape"),
        neural_channel=neural_channel,
        ecg_column=selected_ecg_column,
        source_trial_id=source_trial_id,
        source_path=str(source_path),
        source_ecg_sample_rate_hz=source_ecg_rate,
        source_neural_sample_rate_hz=source_neural_rate,
    )


def import_pennsieve_hdf5(
    input_path: str | Path,
    *,
    target_rate_hz: float = DEFAULT_TARGET_RATE_HZ,
    neural_channel: str = DEFAULT_NEURAL_CHANNEL,
    ecg_column: str = DEFAULT_ECG_COLUMN,
    max_trials: int | None = None,
    progress_callback: Callable[[int, int], None] | None = None,
) -> tuple[TrialRecording, ...]:
    """Import one subject-level or combined Pennsieve HDF5 file."""

    source = Path(input_path)
    if not source.is_file():
        raise FileNotFoundError(f"Pennsieve HDF5 file does not exist: {source}")
    if target_rate_hz <= 0.0:
        raise ValueError("target_rate_hz must be positive")

    trials: list[TrialRecording] = []
    with h5py.File(source, "r") as store:
        subject_groups = list(_subject_groups(store))
        total = sum(
            len([key for key in subject_group if _is_stimulation_group(subject_group[key])])
            for _, subject_group in subject_groups
        )
        if max_trials is not None:
            total = min(total, max_trials)
        for subject_id, subject_group in subject_groups:
            stimulation_keys = [
                key
                for key in sorted(subject_group.keys())
                if _is_stimulation_group(subject_group[key])
            ]
            for source_trial_id in stimulation_keys:
                group = subject_group[source_trial_id]
                if not isinstance(group, h5py.Group):
                    continue
                trials.append(
                    _import_stimulation(
                        subject_id,
                        source_trial_id,
                        group,
                        source_path=source,
                        target_rate_hz=target_rate_hz,
                        neural_channel=neural_channel,
                        ecg_column=ecg_column,
                    )
                )
                if progress_callback is not None:
                    progress_callback(len(trials), total)
                if max_trials is not None and len(trials) >= max_trials:
                    return tuple(trials)
    if not trials:
        raise ValueError(f"no stimulation groups found in {source}")
    return tuple(trials)


def main() -> None:
    """Convert public Pennsieve HDF5 data to the canonical local trial-store schema."""

    parser = argparse.ArgumentParser(description="import BIOS/SPARC Pennsieve HDF5 trials")
    parser.add_argument("input", type=Path, help="subject-level or combined source HDF5 file")
    parser.add_argument("output", type=Path, help="destination canonical HDF5 trial store")
    parser.add_argument("--target-rate", type=float, default=DEFAULT_TARGET_RATE_HZ)
    parser.add_argument("--neural-channel", default=DEFAULT_NEURAL_CHANNEL)
    parser.add_argument("--ecg-column", default=DEFAULT_ECG_COLUMN)
    parser.add_argument("--max-trials", type=int, help="debugging/import smoke-test limit")
    parser.add_argument("--force", action="store_true", help="overwrite an existing destination")
    parser.add_argument(
        "--dry-run", action="store_true", help="inspect and validate without writing"
    )
    args = parser.parse_args()

    if args.output.exists() and not args.force and not args.dry_run:
        raise SystemExit(f"refusing to overwrite {args.output}; pass --force")
    trials = import_pennsieve_hdf5(
        args.input,
        target_rate_hz=args.target_rate,
        neural_channel=args.neural_channel,
        ecg_column=args.ecg_column,
        max_trials=args.max_trials,
    )
    if not args.dry_run:
        write_trials_hdf5(args.output, trials)
    print(
        json.dumps(
            {
                "input": str(args.input),
                "output": None if args.dry_run else str(args.output),
                "trial_count": len(trials),
                "subjects": sorted({trial.subject_id for trial in trials}),
                "target_rate_hz": args.target_rate,
                "neural_channel": args.neural_channel,
                "samples_per_trial": min(len(trial.ecg) for trial in trials),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
