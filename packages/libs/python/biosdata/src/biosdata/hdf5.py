"""HDF5 trial-store exchange format.

This module establishes the local immutable-HDF5 boundary used by demo exports
and normalized external datasets. The schema is intentionally simple and explicit
so derived stores can be validated, regenerated, and exchanged without copying
the large external source archive.
"""

import argparse
from collections.abc import Iterable
from pathlib import Path

import h5py
import numpy as np

from biosdata.synthetic import SyntheticTrial, generate_demo_trials

HDF5_SCHEMA_VERSION = "bioscompanion.trials.v1"


def _text_attr(value: object, name: str) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8")
    if isinstance(value, str):
        return value
    raise TypeError(f"HDF5 attribute {name} must be text")


def _float_attr(value: object, name: str) -> float:
    if isinstance(value, (int, float, np.integer, np.floating, str, bytes)):
        return float(value)
    raise TypeError(f"HDF5 attribute {name} must be numeric")


OPTIONAL_TEXT_ATTRIBUTES = (
    "polarity",
    "stim_shape",
    "neural_channel",
    "ecg_column",
    "source_trial_id",
    "source_path",
)
OPTIONAL_FLOAT_ATTRIBUTES = (
    "stimulation_duration_s",
    "pulse_width_us",
    "source_ecg_sample_rate_hz",
    "source_neural_sample_rate_hz",
)


def write_trials_hdf5(path: str | Path, trials: Iterable[SyntheticTrial]) -> Path:
    """Write trials to a schema-versioned HDF5 store and return its path."""

    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    trial_list = list(trials)
    if not trial_list:
        raise ValueError("at least one trial is required")

    with h5py.File(destination, "w") as store:
        store.attrs["schema_version"] = HDF5_SCHEMA_VERSION
        store.attrs["trial_count"] = len(trial_list)
        trials_group = store.create_group("trials")
        for index, trial in enumerate(trial_list):
            group = trials_group.create_group(f"trial_{index:06d}")
            group.attrs["subject_id"] = trial.subject_id
            group.attrs["trial_id"] = trial.trial_id
            group.attrs["frequency_hz"] = trial.frequency_hz
            group.attrs["current_ma"] = trial.current_ma
            group.attrs["sample_rate_hz"] = trial.sample_rate_hz
            group.attrs["stimulation_onset_s"] = trial.stimulation_onset_s
            for name in OPTIONAL_TEXT_ATTRIBUTES:
                value = getattr(trial, name)
                if value is not None:
                    group.attrs[name] = value
            for name in OPTIONAL_FLOAT_ATTRIBUTES:
                value = getattr(trial, name)
                if value is not None:
                    group.attrs[name] = value
            group.create_dataset("ecg", data=trial.ecg, compression="gzip", compression_opts=4)
            group.create_dataset(
                "neural",
                data=trial.neural,
                compression="gzip",
                compression_opts=4,
            )
    return destination


def read_trials_hdf5(path: str | Path) -> tuple[SyntheticTrial, ...]:
    """Read and validate a schema-versioned trial store."""

    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"HDF5 trial store does not exist: {source}")
    trials: list[SyntheticTrial] = []
    with h5py.File(source, "r") as store:
        schema = str(store.attrs.get("schema_version", ""))
        if schema != HDF5_SCHEMA_VERSION:
            raise ValueError(
                f"unsupported trial-store schema {schema!r}; expected {HDF5_SCHEMA_VERSION!r}"
            )
        trials_group = store.get("trials")
        if not isinstance(trials_group, h5py.Group):
            raise ValueError("trial store is missing the trials group")
        for key in sorted(trials_group.keys()):
            group = trials_group[key]
            if not isinstance(group, h5py.Group):
                continue
            ecg_dataset = group.get("ecg")
            neural_dataset = group.get("neural")
            if not isinstance(ecg_dataset, h5py.Dataset) or not isinstance(
                neural_dataset,
                h5py.Dataset,
            ):
                raise ValueError(f"trial group {key} is missing ecg or neural datasets")
            optional_text = {
                name: (_text_attr(group.attrs[name], name) if name in group.attrs else None)
                for name in OPTIONAL_TEXT_ATTRIBUTES
            }
            optional_float = {
                name: (_float_attr(group.attrs[name], name) if name in group.attrs else None)
                for name in OPTIONAL_FLOAT_ATTRIBUTES
            }
            trials.append(
                SyntheticTrial(
                    subject_id=_text_attr(group.attrs["subject_id"], "subject_id"),
                    trial_id=_text_attr(group.attrs["trial_id"], "trial_id"),
                    frequency_hz=_float_attr(group.attrs["frequency_hz"], "frequency_hz"),
                    current_ma=_float_attr(group.attrs["current_ma"], "current_ma"),
                    sample_rate_hz=_float_attr(group.attrs["sample_rate_hz"], "sample_rate_hz"),
                    stimulation_onset_s=_float_attr(
                        group.attrs["stimulation_onset_s"],
                        "stimulation_onset_s",
                    ),
                    ecg=np.asarray(ecg_dataset[()], dtype=np.float64),
                    neural=np.asarray(neural_dataset[()], dtype=np.float64),
                    stimulation_duration_s=optional_float["stimulation_duration_s"],
                    pulse_width_us=optional_float["pulse_width_us"],
                    polarity=optional_text["polarity"],
                    stim_shape=optional_text["stim_shape"],
                    neural_channel=optional_text["neural_channel"],
                    ecg_column=optional_text["ecg_column"],
                    source_trial_id=optional_text["source_trial_id"],
                    source_path=optional_text["source_path"],
                    source_ecg_sample_rate_hz=optional_float["source_ecg_sample_rate_hz"],
                    source_neural_sample_rate_hz=optional_float["source_neural_sample_rate_hz"],
                )
            )
    if not trials:
        raise ValueError("trial store contains no trials")
    return tuple(trials)


def main() -> None:
    """Export the deterministic demo trials as a local HDF5 store."""

    parser = argparse.ArgumentParser(description="export BIOS Companion demo trials to HDF5")
    parser.add_argument(
        "output",
        nargs="?",
        default="data/derived/demo-trials.h5",
        help="destination HDF5 path",
    )
    parser.add_argument("--force", action="store_true", help="overwrite an existing file")
    args = parser.parse_args()
    output = Path(args.output)
    if output.exists() and not args.force:
        raise SystemExit(f"refusing to overwrite {output}; pass --force")
    write_trials_hdf5(output, generate_demo_trials())
    print(output)


if __name__ == "__main__":
    main()
