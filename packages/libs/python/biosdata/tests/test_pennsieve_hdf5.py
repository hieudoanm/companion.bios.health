from pathlib import Path

import h5py
import numpy as np
import pytest

from biosdata.pennsieve_hdf5 import import_pennsieve_hdf5


def _write_matrix(
    group: h5py.Group, name: str, columns: dict[str, np.ndarray], rate: float
) -> None:
    names = list(columns)
    matrix = np.column_stack([columns[column] for column in names])
    dataset = group.create_dataset(name, data=matrix)
    dataset.attrs["_column_names"] = np.asarray(names, dtype=object)
    dataset.attrs["frequency_hz"] = rate


def _write_stimulation(group: h5py.Group, *, include_processed: bool = True) -> None:
    epoch = 1_648_674_436.0
    ecg_rate = 100.0
    neural_rate = 600.0
    duration_s = 2.0
    ecg_count = int(ecg_rate * duration_s)
    neural_count = int(neural_rate * duration_s)
    ecg_time = epoch + np.arange(ecg_count) / ecg_rate
    neural_time = epoch + np.arange(neural_count) / neural_rate
    stim_timing = np.full(neural_count, -10.0)
    onset_index = int(0.5 * neural_rate)
    stim_timing[onset_index : onset_index + 4] = 10.0
    ecg_columns = {
        "timestamps": ecg_time,
        "raw_ecg": np.sin(np.arange(ecg_count) / 10.0),
    }
    if include_processed:
        ecg_columns["processed_ecg"] = np.cos(np.arange(ecg_count) / 10.0)
    _write_matrix(group, "ecg", ecg_columns, ecg_rate)
    _write_matrix(
        group,
        "neural",
        {
            "timestamps": neural_time,
            "record1": np.sin(np.arange(neural_count) / 20.0),
            "record2": np.cos(np.arange(neural_count) / 20.0),
            "stim_timing": stim_timing,
        },
        neural_rate,
    )
    _write_matrix(
        group,
        "hr",
        {
            "timestamps": epoch + np.arange(int(duration_s * 50)) / 50.0,
            "hr": np.full(int(duration_s * 50), 80.0),
        },
        50.0,
    )
    group.attrs["current_uA"] = 500
    group.attrs["duration_s"] = 0.2
    group.attrs["frequency_Hz"] = 10.0
    group.attrs["polarity"] = "anodic"
    group.attrs["pulse_width_us"] = 500
    group.attrs["stim_shape"] = "monophasic"


def write_source(path: Path, *, direct: bool = False, include_processed: bool = True) -> Path:
    with h5py.File(path, "w") as store:
        if direct:
            stimulation = store.create_group("2022-03-30 21:07:26.606768")
        else:
            subject = store.create_group("subject-2")
            stimulation = subject.create_group("2022-03-30 21:07:26.606768")
        _write_stimulation(stimulation, include_processed=include_processed)
    return path


def test_imports_subject_layout_with_metadata_and_resampling(tmp_path: Path) -> None:
    source = write_source(tmp_path / "subject-2.hdf5")
    trials = import_pennsieve_hdf5(source, target_rate_hz=200.0)

    assert len(trials) == 1
    trial = trials[0]
    assert trial.subject_id == "subject-2"
    assert trial.trial_id.startswith("subject-2-2022-03-30")
    assert trial.frequency_hz == 10.0
    assert trial.current_ma == 0.5
    assert trial.sample_rate_hz == 200.0
    assert len(trial.ecg) == len(trial.neural) == 400
    assert trial.stimulation_onset_s == pytest.approx(0.5, abs=1.0 / 600.0)
    assert trial.stimulation_duration_s == 0.2
    assert trial.pulse_width_us == 500.0
    assert trial.polarity == "anodic"
    assert trial.neural_channel == "record1"
    assert trial.ecg_column == "processed_ecg"
    assert trial.source_ecg_sample_rate_hz == 100.0
    assert trial.source_neural_sample_rate_hz == 600.0
    # processed_ecg is cos(), while raw_ecg is sin(); both start near their first values.
    assert trial.ecg[0] == pytest.approx(1.0, abs=0.01)


def test_imports_direct_layout_and_falls_back_to_raw_ecg(tmp_path: Path) -> None:
    source = write_source(tmp_path / "direct.hdf5", direct=True, include_processed=False)
    trials = import_pennsieve_hdf5(source, target_rate_hz=200.0, max_trials=1)

    assert len(trials) == 1
    assert trials[0].subject_id == "direct"
    assert trials[0].ecg[0] == pytest.approx(0.0)


def test_imports_multiple_subjects_and_reports_progress(tmp_path: Path) -> None:
    source = tmp_path / "multi-subject.hdf5"
    with h5py.File(source, "w") as store:
        for subject_id in ("subject-a", "subject-b"):
            subject = store.create_group(subject_id)
            _write_stimulation(subject.create_group("stim-001"))

    progress: list[tuple[int, int]] = []
    trials = import_pennsieve_hdf5(
        source,
        target_rate_hz=200.0,
        progress_callback=lambda completed, total: progress.append((completed, total)),
    )

    assert len(trials) == 2
    assert {trial.subject_id for trial in trials} == {"subject-a", "subject-b"}
    assert progress == [(1, 2), (2, 2)]


def test_missing_neural_channel_is_an_explicit_error(tmp_path: Path) -> None:
    source = write_source(tmp_path / "subject-2.hdf5")
    with pytest.raises(ValueError, match="neural channel"):
        import_pennsieve_hdf5(source, target_rate_hz=200.0, neural_channel="missing")


def test_missing_file_is_an_explicit_error(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        import_pennsieve_hdf5(tmp_path / "missing.hdf5")
