from pathlib import Path

import h5py
import numpy as np
import pytest
from openpyxl import Workbook

from biosdata.pennsieve import cache_layout
from biosdata.pennsieve_index import (
    index_pennsieve_cache,
    normalize_metadata_tables,
    read_pennsieve_index,
    scan_subject_hdf5,
    write_pennsieve_index,
)


def _write_scan_fixture(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(path, "w") as store:
        subject = store.create_group("subject-9")
        stimulation = subject.create_group("stim-001")
        ecg = stimulation.create_dataset("ecg", shape=(100, 3), dtype="f8")
        ecg.attrs["_column_names"] = np.asarray(
            ["timestamps", "raw_ecg", "processed_ecg"], dtype=object
        )
        ecg.attrs["frequency_hz"] = 1000.0
        neural = stimulation.create_dataset("neural", shape=(600, 4), dtype="f8")
        neural.attrs["_column_names"] = np.asarray(
            ["timestamps", "record1", "record2", "stim_timing"], dtype=object
        )
        neural.attrs["frequency_hz"] = 30000.0
        stimulation.attrs["frequency_Hz"] = 20.0
        stimulation.attrs["current_uA"] = 1500.0
        stimulation.attrs["duration_s"] = 5.0
        stimulation.attrs["pulse_width_us"] = 500.0
        stimulation.attrs["polarity"] = "anodic"


def _cache_tree(tmp_path: Path) -> tuple[Path, Path, Path]:
    raw_root, metadata_root = cache_layout(tmp_path)
    source = raw_root / "files" / "primary" / "sub-9" / "subject-9.hdf5"
    _write_scan_fixture(source)
    records = raw_root / "metadata" / "records"
    records.mkdir(parents=True, exist_ok=True)
    (records / "animal_subject.csv").write_text(
        "localId,animalSubjectHasWeight\nsub-9,44.0\n", encoding="utf-8"
    )
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "subjects"
    sheet.append(["subject", "sex"])
    sheet.append(["sub-9", "female"])
    workbook.save(raw_root / "files" / "subjects.xlsx")
    metadata_root.mkdir(parents=True, exist_ok=True)
    return raw_root, metadata_root, source


def test_scan_subject_hdf5_is_shallow_and_preserves_structure(tmp_path: Path) -> None:
    source = tmp_path / "subject-9.hdf5"
    _write_scan_fixture(source)

    scanned = scan_subject_hdf5(source)

    assert scanned["file_size_bytes"] == source.stat().st_size
    subject = scanned["subjects"][0]
    assert subject["subject_id"] == "subject-9"
    assert subject["stimulation_count"] == 1
    stimulation = subject["stimulations"][0]
    assert stimulation["frequency_hz"] == 20.0
    assert stimulation["current_ma"] == 1.5
    assert stimulation["datasets"]["ecg"]["shape"] == [100, 3]
    assert stimulation["datasets"]["neural"]["columns"][-1] == "stim_timing"


def test_scan_subject_hdf5_discovers_multiple_subjects(tmp_path: Path) -> None:
    source = tmp_path / "multi-subject.hdf5"
    with h5py.File(source, "w") as store:
        for subject_id in ("subject-a", "subject-b"):
            subject = store.create_group(subject_id)
            stimulation = subject.create_group("stim-001")
            ecg = stimulation.create_dataset("ecg", shape=(10, 2), dtype="f8")
            ecg.attrs["_column_names"] = np.asarray(["timestamps", "processed_ecg"], dtype=object)
            neural = stimulation.create_dataset("neural", shape=(20, 3), dtype="f8")
            neural.attrs["_column_names"] = np.asarray(
                ["timestamps", "record1", "stim_timing"], dtype=object
            )
            stimulation.attrs["frequency_Hz"] = 10.0
            stimulation.attrs["current_uA"] = 500.0

    scanned = scan_subject_hdf5(source)

    assert [subject["subject_id"] for subject in scanned["subjects"]] == [
        "subject-a",
        "subject-b",
    ]
    assert sum(int(subject["stimulation_count"]) for subject in scanned["subjects"]) == 2


def test_metadata_normalization_reads_csv_and_xlsx(tmp_path: Path) -> None:
    raw_root, _, _ = _cache_tree(tmp_path)

    tables = normalize_metadata_tables(raw_root)

    csv_table = next(table for table in tables if table["format"] == "csv")
    xlsx_table = next(table for table in tables if table["format"] == "xlsx")
    assert csv_table["rows"][0]["localId"] == "sub-9"
    assert xlsx_table["sheets"][0]["rows"][0]["subject"] == "sub-9"


def test_cache_index_roundtrip_and_validation(tmp_path: Path) -> None:
    _, _, source = _cache_tree(tmp_path)

    output = write_pennsieve_index(tmp_path)
    payload = read_pennsieve_index(tmp_path)

    assert output.name == "pennsieve-index.json"
    assert payload is not None
    assert payload["schema_version"] == "bioscompanion.pennsieve-index.v1"
    assert payload["subject_count"] == 1
    assert payload["stimulation_count"] == 1
    assert payload["subjects"][0]["source_path"] == str(source)
    assert len(payload["metadata_tables"]) == 2


def test_index_missing_hdf5_is_empty_not_failure(tmp_path: Path) -> None:
    payload = index_pennsieve_cache(tmp_path)
    assert payload["subject_count"] == 0
    assert payload["stimulation_count"] == 0


def test_scan_missing_file_is_explicit(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        scan_subject_hdf5(tmp_path / "missing.hdf5")
