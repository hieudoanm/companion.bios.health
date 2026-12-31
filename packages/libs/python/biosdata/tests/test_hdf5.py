from pathlib import Path

import h5py
import numpy as np
import pytest

from biosdata.hdf5 import read_trials_hdf5, write_trials_hdf5
from biosdata.synthetic import make_trial


def test_hdf5_trial_store_roundtrip(tmp_path: Path) -> None:
    trials = (
        make_trial("pig-a", 10.0, 1.0, seed=1),
        make_trial("pig-b", 20.0, 2.5, seed=2),
    )
    destination = write_trials_hdf5(tmp_path / "trials.h5", trials)

    loaded = read_trials_hdf5(destination)

    assert len(loaded) == 2
    assert loaded[0].trial_id == trials[0].trial_id
    assert loaded[1].subject_id == "pig-b"
    assert loaded[1].frequency_hz == 20.0
    np.testing.assert_allclose(loaded[0].ecg, trials[0].ecg)
    np.testing.assert_allclose(loaded[1].neural, trials[1].neural)


def test_hdf5_trial_store_validates_schema(tmp_path: Path) -> None:
    destination = tmp_path / "wrong-schema.h5"
    with h5py.File(destination, "w") as store:
        store.attrs["schema_version"] = "unknown.v0"
        store.create_group("trials")

    with pytest.raises(ValueError, match="unsupported trial-store schema"):
        read_trials_hdf5(destination)


def test_hdf5_trial_store_requires_existing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_trials_hdf5(tmp_path / "missing.h5")


def test_hdf5_optional_provenance_metadata_roundtrip(tmp_path: Path) -> None:
    from dataclasses import replace

    trial = replace(
        make_trial("subject-2", 10.0, 1.0, seed=3),
        stimulation_duration_s=5.0,
        pulse_width_us=500.0,
        polarity="anodic",
        stim_shape="monophasic",
        neural_channel="record1",
        ecg_column="processed_ecg",
        source_trial_id="2022-03-30 21:07:26.606768",
        source_path="/tmp/source.hdf5",
        source_ecg_sample_rate_hz=1000.0,
        source_neural_sample_rate_hz=30000.0,
    )
    destination = write_trials_hdf5(tmp_path / "trial-metadata.h5", [trial])
    loaded = read_trials_hdf5(destination)[0]

    assert loaded.stimulation_duration_s == 5.0
    assert loaded.pulse_width_us == 500.0
    assert loaded.polarity == "anodic"
    assert loaded.neural_channel == "record1"
    assert loaded.ecg_column == "processed_ecg"
    assert loaded.source_trial_id == "2022-03-30 21:07:26.606768"
    assert loaded.source_ecg_sample_rate_hz == 1000.0
    assert loaded.source_neural_sample_rate_hz == 30000.0
