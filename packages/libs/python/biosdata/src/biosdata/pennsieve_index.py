"""Shallow multi-subject Pennsieve cache indexing and metadata normalization."""

import argparse
import csv
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, TypeGuard

import h5py
import numpy as np
from openpyxl import load_workbook

from biosdata.pennsieve import DATASET_ID, VERSION_ID, cache_layout, default_cache_root

INDEX_SCHEMA_VERSION = "bioscompanion.pennsieve-index.v1"
MAX_METADATA_ROWS = 1_000


def _json_scalar(value: object) -> object:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, np.ndarray):
        if value.shape == ():
            return _json_scalar(value.item())
        return [_json_scalar(item) for item in value.tolist()]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)


def _attrs_json(attrs: h5py.AttributeManager) -> dict[str, object]:
    return {str(key): _json_scalar(value) for key, value in attrs.items()}


def _column_names(dataset: h5py.Dataset) -> list[str]:
    raw = dataset.attrs.get("_column_names")
    if raw is None:
        return []
    values = raw if isinstance(raw, np.ndarray) else np.asarray([raw])
    return [str(_json_scalar(value)) for value in values.tolist()]


def _dataset_info(dataset: h5py.Dataset) -> dict[str, object]:
    info: dict[str, object] = {
        "shape": [int(dim) for dim in dataset.shape],
        "dtype": str(dataset.dtype),
        "columns": _column_names(dataset),
        "attrs": _attrs_json(dataset.attrs),
    }
    return info


def _is_stimulation_group(value: object) -> TypeGuard[h5py.Group]:
    return isinstance(value, h5py.Group) and {"ecg", "neural"}.issubset(set(value.keys()))


def _subject_groups(store: h5py.File) -> list[tuple[str, h5py.Group]]:
    if any(_is_stimulation_group(store[key]) for key in store):
        return [(Path(str(store.filename)).stem, store)]
    subjects: list[tuple[str, h5py.Group]] = []
    for key in sorted(store.keys()):
        group = store[key]
        if isinstance(group, h5py.Group) and any(
            _is_stimulation_group(group[child]) for child in group
        ):
            subjects.append((str(key), group))
    return subjects


def _scan_stimulation(name: str, group: h5py.Group) -> dict[str, object]:
    datasets: dict[str, object] = {}
    for key in sorted(group.keys()):
        value = group[key]
        if isinstance(value, h5py.Dataset):
            datasets[str(key)] = _dataset_info(value)
    frequency = group.attrs.get("frequency_Hz")
    current_ua = group.attrs.get("current_uA")
    current_value = _json_scalar(current_ua) if current_ua is not None else None
    return {
        "stimulation_id": name,
        "frequency_hz": _json_scalar(frequency) if frequency is not None else None,
        "current_ma": (
            float(current_value) / 1_000.0 if isinstance(current_value, (int, float)) else None
        ),
        "duration_s": _json_scalar(group.attrs.get("duration_s"))
        if "duration_s" in group.attrs
        else None,
        "pulse_width_us": _json_scalar(group.attrs.get("pulse_width_us"))
        if "pulse_width_us" in group.attrs
        else None,
        "polarity": _json_scalar(group.attrs.get("polarity"))
        if "polarity" in group.attrs
        else None,
        "stim_shape": _json_scalar(group.attrs.get("stim_shape"))
        if "stim_shape" in group.attrs
        else None,
        "attrs": _attrs_json(group.attrs),
        "datasets": datasets,
    }


def _range(values: list[float]) -> dict[str, float] | None:
    finite = [value for value in values if np.isfinite(value)]
    if not finite:
        return None
    return {"min": min(finite), "max": max(finite)}


def scan_subject_hdf5(path: str | Path, *, sha256: str | None = None) -> dict[str, Any]:
    """Scan subject/stimulation structure without reading full signal arrays."""

    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"Pennsieve HDF5 file does not exist: {source}")
    warnings: list[str] = []
    subjects: list[dict[str, object]] = []
    with h5py.File(source, "r") as store:
        for subject_id, subject_group in _subject_groups(store):
            stimulations = []
            for stimulation_id in sorted(subject_group.keys()):
                group = subject_group[stimulation_id]
                if _is_stimulation_group(group):
                    stimulations.append(_scan_stimulation(str(stimulation_id), group))
            if not stimulations:
                warnings.append(f"{subject_id}: no stimulation groups with ecg and neural data")
            frequencies = [
                float(item["frequency_hz"])
                for item in stimulations
                if isinstance(item.get("frequency_hz"), (int, float))
            ]
            currents = [
                float(item["current_ma"])
                for item in stimulations
                if isinstance(item.get("current_ma"), (int, float))
            ]
            subjects.append(
                {
                    "subject_id": subject_id,
                    "source_path": str(source),
                    "file_size_bytes": source.stat().st_size,
                    "sha256": sha256,
                    "stimulation_count": len(stimulations),
                    "frequency_range_hz": _range(frequencies),
                    "current_range_ma": _range(currents),
                    "stimulations": stimulations,
                }
            )
    if not subjects:
        raise ValueError(f"no subject stimulation layout found in {source}")
    return {
        "source_path": str(source),
        "file_size_bytes": source.stat().st_size,
        "sha256": sha256,
        "subjects": subjects,
        "warnings": warnings,
    }


def _csv_table(path: Path, root: Path) -> dict[str, object]:
    rows: list[dict[str, str]] = []
    row_count = 0
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            row_count += 1
            if len(rows) < MAX_METADATA_ROWS:
                rows.append(row)
    return {
        "path": str(path.relative_to(root)),
        "format": "csv",
        "row_count": row_count,
        "truncated": row_count > MAX_METADATA_ROWS,
        "rows": rows,
    }


def _xlsx_table(path: Path, root: Path) -> dict[str, object]:
    workbook = load_workbook(path, read_only=True, data_only=True)
    sheets: list[dict[str, object]] = []
    try:
        for sheet in workbook.worksheets:
            header: list[str] = []
            rows: list[dict[str, object]] = []
            row_count = 0
            for row_index, raw in enumerate(sheet.iter_rows(values_only=True)):
                if row_index == 0:
                    header = [
                        str(value) if value is not None else f"column_{index}"
                        for index, value in enumerate(raw)
                    ]
                    continue
                row_count += 1
                if len(rows) >= MAX_METADATA_ROWS:
                    continue
                rows.append(
                    {
                        header[index]: _json_scalar(value)
                        for index, value in enumerate(raw[: len(header)])
                        if index < len(header)
                    }
                )
            sheets.append(
                {
                    "name": sheet.title,
                    "row_count": row_count,
                    "truncated": row_count > MAX_METADATA_ROWS,
                    "rows": rows,
                }
            )
    finally:
        workbook.close()
    return {
        "path": str(path.relative_to(root)),
        "format": "xlsx",
        "sheets": sheets,
    }


def normalize_metadata_tables(raw_root: str | Path) -> list[dict[str, Any]]:
    """Normalize cached CSV and XLSX metadata into JSON-compatible tables."""

    root = Path(raw_root)
    tables: list[dict[str, object]] = []
    for path in sorted((root / "metadata" / "records").glob("*.csv")):
        tables.append(_csv_table(path, root))
    for path in sorted((root / "files").glob("*.xlsx")):
        tables.append(_xlsx_table(path, root))
    return tables


def _sha256_inventory(metadata_root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for filename in ("cache-manifest.json", "inventory.json"):
        path = metadata_root / filename
        if not path.is_file():
            continue
        try:
            payload = json.loads(path.read_text())
        except json.JSONDecodeError:
            continue
        entries = payload.get("files", []) if isinstance(payload, dict) else payload
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            dataset_path = str(entry.get("path", ""))
            digest = entry.get("sha256")
            if dataset_path and isinstance(digest, str):
                result[dataset_path] = digest
    return result


def index_pennsieve_cache(cache_root: str | Path | None = None) -> dict[str, Any]:
    """Build the schema-versioned shallow index for the local Pennsieve cache."""

    root = default_cache_root() if cache_root is None else Path(cache_root)
    raw_root, metadata_root = cache_layout(root)
    sha256_by_path = _sha256_inventory(metadata_root)
    warnings: list[str] = []
    subjects: list[dict[str, Any]] = []
    hdf5_paths = sorted((raw_root / "files" / "primary").glob("**/*.hdf5"))
    hdf5_paths.extend(sorted((raw_root / "files" / "primary").glob("**/*.h5")))
    for path in sorted(set(hdf5_paths)):
        relative = str(path.relative_to(raw_root))
        try:
            scanned = scan_subject_hdf5(path, sha256=sha256_by_path.get(relative))
            subjects.extend(scanned["subjects"])
            warnings.extend(str(item) for item in scanned["warnings"])
        except (OSError, ValueError) as error:
            warnings.append(f"{relative}: {error}")
    payload: dict[str, Any] = {
        "schema_version": INDEX_SCHEMA_VERSION,
        "dataset_id": DATASET_ID,
        "version_id": VERSION_ID,
        "generated_at": datetime.now(UTC).isoformat(),
        "cache_root": str(raw_root),
        "subject_count": len(subjects),
        "stimulation_count": sum(int(item["stimulation_count"]) for item in subjects),
        "subjects": subjects,
        "metadata_tables": normalize_metadata_tables(raw_root),
        "warnings": warnings,
    }
    return payload


def write_pennsieve_index(
    cache_root: str | Path | None = None,
    output_path: str | Path | None = None,
) -> Path:
    """Build and persist the shallow index in the cache metadata directory."""

    root = default_cache_root() if cache_root is None else Path(cache_root)
    _, metadata_root = cache_layout(root)
    destination = (
        Path(output_path) if output_path is not None else metadata_root / "pennsieve-index.json"
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = index_pennsieve_cache(root)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return destination


def read_pennsieve_index(cache_root: str | Path | None = None) -> dict[str, Any] | None:
    """Read an existing index, returning None when it has not been generated."""

    root = default_cache_root() if cache_root is None else Path(cache_root)
    _, metadata_root = cache_layout(root)
    path = metadata_root / "pennsieve-index.json"
    if not path.is_file():
        return None
    payload = json.loads(path.read_text())
    if payload.get("schema_version") != INDEX_SCHEMA_VERSION:
        raise ValueError(f"unsupported Pennsieve index schema {payload.get('schema_version')!r}")
    return payload


def index_file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    """Build or inspect the shallow Pennsieve experiment index."""

    parser = argparse.ArgumentParser(
        description="index cached BIOS Pennsieve metadata and HDF5 structure"
    )
    parser.add_argument("--cache-dir", type=Path, default=default_cache_root())
    parser.add_argument("--output", type=Path, help="optional index output path")
    parser.add_argument(
        "--print", action="store_true", help="print the index instead of only writing it"
    )
    args = parser.parse_args()
    output = write_pennsieve_index(args.cache_dir, args.output)
    payload = json.loads(output.read_text())
    print(
        json.dumps(
            {
                "output": str(output),
                "subject_count": payload["subject_count"],
                "stimulation_count": payload["stimulation_count"],
                "warning_count": len(payload["warnings"]),
            },
            indent=2,
            sort_keys=True,
        )
    )
    if args.print:
        print(output.read_text(), end="")


if __name__ == "__main__":
    main()
