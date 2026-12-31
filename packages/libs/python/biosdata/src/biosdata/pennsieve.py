"""Pennsieve Discover inventory, download, and cache tooling.

The downloader is deliberately conservative: small metadata/documentation files
are selected by default, while multi-gigabyte primary/source payloads require
an explicit opt-in. Presigned URLs are used only in memory and are never written
to the cache manifest.
"""

import argparse
import base64
import hashlib
import json
import os
import urllib.parse
import urllib.request
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

DATASET_ID = 349
VERSION_ID = 1
API_BASE = "https://api.pennsieve.io"
USER_AGENT = "bios-companion-research/0.1"
LARGE_PREFIXES = ("files/primary/", "files/source/")


@dataclass(frozen=True)
class DatasetFile:
    """One immutable file record in the published Pennsieve dataset."""

    path: str
    name: str
    size: int
    file_type: str
    sha256: str
    s3_version: str


@dataclass(frozen=True)
class DownloadedFile:
    """Cache-local result for one downloaded or reused file."""

    path: str
    local_path: str
    size: int
    sha256: str
    skipped: bool


def _get_json(url: str, timeout: float = 30.0) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"user-agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.load(response)
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object from {url}")
    return payload


def _post_json(url: str, payload: dict[str, Any], timeout: float = 30.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json", "user-agent": USER_AGENT},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    if not isinstance(result, dict):
        raise ValueError(f"expected JSON object from {url}")
    return result


def _dataset_file(raw: dict[str, Any]) -> DatasetFile:
    return DatasetFile(
        path=str(raw["path"]),
        name=str(raw["name"]),
        size=int(raw.get("size", 0)),
        file_type=str(raw.get("fileType", "")),
        sha256=str(raw.get("sha256", "")),
        s3_version=str(raw.get("s3Version", "")),
    )


def browse_directory(
    path: str = "",
    *,
    dataset_id: int = DATASET_ID,
    version_id: int = VERSION_ID,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Browse one dataset directory through the public Discover API."""

    query = {"limit": str(limit), "offset": "0"}
    if path:
        query["path"] = path
    entries: list[dict[str, Any]] = []
    while True:
        endpoint = (
            f"{API_BASE}/discover/datasets/{dataset_id}/versions/{version_id}"
            f"/files/browse?{urllib.parse.urlencode(query)}"
        )
        payload = _get_json(endpoint)
        batch = payload.get("files", [])
        if not isinstance(batch, list):
            raise ValueError("Pennsieve browse response did not contain a files list")
        entries.extend(item for item in batch if isinstance(item, dict))
        offset = int(payload.get("offset", 0)) + len(batch)
        if offset >= int(payload.get("totalCount", len(entries))) or not batch:
            return entries
        query["offset"] = str(offset)


def inventory_files(
    path: str = "",
    *,
    dataset_id: int = DATASET_ID,
    version_id: int = VERSION_ID,
) -> tuple[DatasetFile, ...]:
    """Recursively inventory immutable files below a dataset path."""

    files: list[DatasetFile] = []
    for entry in browse_directory(path, dataset_id=dataset_id, version_id=version_id):
        entry_type = str(entry.get("type", ""))
        entry_path = str(entry.get("path", ""))
        if entry_type == "Directory":
            files.extend(inventory_files(entry_path, dataset_id=dataset_id, version_id=version_id))
        elif entry_type == "File":
            files.append(_dataset_file(entry))
    return tuple(sorted(files, key=lambda item: item.path))


def select_files(
    files: Iterable[DatasetFile],
    *,
    include_large: bool = False,
    path_prefixes: tuple[str, ...] = (),
) -> tuple[DatasetFile, ...]:
    """Select files using explicit prefixes or the conservative metadata default."""

    selected: list[DatasetFile] = []
    prefixes = tuple(prefix.strip("/") for prefix in path_prefixes if prefix.strip("/"))
    for file in files:
        if prefixes:
            if any(
                file.path == prefix or file.path.startswith(f"{prefix}/") for prefix in prefixes
            ):
                selected.append(file)
        elif include_large or not file.path.startswith(LARGE_PREFIXES):
            selected.append(file)
    return tuple(selected)


def sha256_digest_matches(digest: bytes, expected: str) -> bool:
    """Compare a digest with Pennsieve's base64 SHA-256 representation."""

    if not expected:
        return True
    if len(expected) == 64:
        return digest.hex() == expected.lower()
    return base64.b64encode(digest).decode("ascii") == expected


def sha256_file_digest(path: str | Path) -> bytes:
    """Hash a potentially large file in bounded memory."""

    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        while chunk := source.read(1024 * 1024):
            digest.update(chunk)
    return digest.digest()


def safe_cache_path(root: str | Path, path_parts: Iterable[str], file_name: str) -> Path:
    """Resolve a cache path while rejecting absolute paths and traversal."""

    root_path = Path(root).resolve()
    parts = [*path_parts, file_name]
    if any(part in {"", ".", ".."} or "/" in part or "\\" in part for part in parts):
        raise ValueError(f"unsafe cache path components: {parts!r}")
    candidate = root_path.joinpath(*parts).resolve()
    if not candidate.is_relative_to(root_path):
        raise ValueError(f"cache path escapes root: {candidate}")
    return candidate


def _cache_file(
    root: Path,
    entry: dict[str, Any],
    *,
    timeout: float,
) -> DownloadedFile:
    file_name = str(entry["fileName"])
    path_parts = [str(part) for part in entry.get("path", [])]
    expected_size = int(entry.get("size", 0))
    expected_sha256 = str(entry.get("sha256", ""))
    local_path = safe_cache_path(root, path_parts, file_name)

    if local_path.is_file():
        digest = sha256_file_digest(local_path)
        content_matches = sha256_digest_matches(digest, expected_sha256)
        size_matches = local_path.stat().st_size == expected_size
        if content_matches or (not expected_sha256 and size_matches):
            return DownloadedFile(
                path="/".join([*path_parts, file_name]),
                local_path=str(local_path),
                size=local_path.stat().st_size,
                sha256=expected_sha256,
                skipped=True,
            )

    local_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = local_path.with_name(f"{local_path.name}.part")
    request = urllib.request.Request(str(entry["url"]), headers={"user-agent": USER_AGENT})
    digest_builder = hashlib.sha256()
    written = 0
    try:
        with (
            urllib.request.urlopen(request, timeout=timeout) as response,
            temporary.open("wb") as out,
        ):
            while chunk := response.read(1024 * 1024):
                digest_builder.update(chunk)
                out.write(chunk)
                written += len(chunk)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    digest = digest_builder.digest()
    if expected_sha256:
        if not sha256_digest_matches(digest, expected_sha256):
            temporary.unlink(missing_ok=True)
            raise ValueError(f"SHA-256 mismatch for {file_name}")
    elif written != expected_size:
        temporary.unlink(missing_ok=True)
        raise ValueError(f"downloaded {written} bytes for {file_name}; expected {expected_size}")
    os.replace(temporary, local_path)
    return DownloadedFile(
        path="/".join([*path_parts, file_name]),
        local_path=str(local_path),
        size=written,
        sha256=expected_sha256,
        skipped=False,
    )


def default_cache_root() -> Path:
    """Return the shared local Pennsieve cache root."""

    configured = os.environ.get("BIOS_PENNSIEVE_CACHE", "").strip()
    if configured:
        return Path(configured)
    return Path.home() / ".cache" / "bios-companion"


def cache_layout(cache_root: str | Path) -> tuple[Path, Path]:
    """Return raw-file and metadata cache directories for the public dataset."""

    root = (Path(cache_root) / f"pennsieve-{DATASET_ID}" / f"version-{VERSION_ID}").resolve()
    return root / "raw", root / "metadata"


def download_files(
    cache_root: str | Path,
    files: Iterable[DatasetFile],
    *,
    timeout: float = 60.0,
) -> tuple[DownloadedFile, ...]:
    """Download selected files atomically and write a URL-free cache manifest."""

    selected = tuple(files)
    if not selected:
        raise ValueError("no files selected for download")
    raw_root, metadata_root = cache_layout(cache_root)
    endpoint = (
        f"{API_BASE}/discover/datasets/{DATASET_ID}/versions/{VERSION_ID}/files/download-manifest"
    )
    manifest = _post_json(endpoint, {"paths": [file.path for file in selected]}, timeout=timeout)
    entries = manifest.get("data", [])
    if not isinstance(entries, list) or len(entries) != len(selected):
        raise ValueError("Pennsieve download manifest did not match the selected files")
    results = tuple(
        _cache_file(raw_root, entry, timeout=timeout)
        for entry in entries
        if isinstance(entry, dict)
    )
    metadata_root.mkdir(parents=True, exist_ok=True)
    inventory_payload = [asdict(file) for file in selected]
    (metadata_root / "inventory.json").write_text(
        json.dumps(inventory_payload, indent=2, sort_keys=True) + "\n",
    )
    cache_payload = {
        "schema_version": "bioscompanion.pennsieve-cache.v1",
        "dataset_id": DATASET_ID,
        "version_id": VERSION_ID,
        "file_count": len(results),
        "total_bytes": sum(item.size for item in results),
        "files": [
            {
                "path": item.path,
                "local_path": str(Path(item.local_path).relative_to(raw_root)),
                "size": item.size,
                "sha256": item.sha256,
                "reused": item.skipped,
            }
            for item in results
        ],
    }
    (metadata_root / "cache-manifest.json").write_text(
        json.dumps(cache_payload, indent=2, sort_keys=True) + "\n",
    )
    return results


def cache_status(cache_root: str | Path) -> dict[str, object]:
    """Inspect the local URL-free cache manifest without network access."""

    raw_root, metadata_root = cache_layout(cache_root)
    manifest_path = metadata_root / "cache-manifest.json"
    if not manifest_path.is_file():
        return {
            "schema_version": "bioscompanion.pennsieve-cache.v1",
            "dataset_id": DATASET_ID,
            "version_id": VERSION_ID,
            "populated": False,
            "cache_dir": str(raw_root),
            "file_count": 0,
            "total_bytes": 0,
        }
    payload = json.loads(manifest_path.read_text())
    return {
        "schema_version": payload.get("schema_version", "bioscompanion.pennsieve-cache.v1"),
        "dataset_id": payload.get("dataset_id", DATASET_ID),
        "version_id": payload.get("version_id", VERSION_ID),
        "populated": True,
        "cache_dir": str(raw_root),
        "file_count": int(payload.get("file_count", 0)),
        "total_bytes": int(payload.get("total_bytes", 0)),
    }


def main() -> None:
    """Inventory or cache files from the public Pennsieve dataset."""

    parser = argparse.ArgumentParser(
        description="inventory/cache the public BIOS Pennsieve dataset"
    )
    subcommands = parser.add_subparsers(dest="command", required=True)
    inventory = subcommands.add_parser("inventory", help="print or write a recursive inventory")
    inventory.add_argument("--output", type=Path, help="optional JSON output path")
    download = subcommands.add_parser("download", help="download selected files into a local cache")
    download.add_argument("--cache-dir", type=Path, default=default_cache_root())
    download.add_argument(
        "--include-large",
        action="store_true",
        help="include multi-gigabyte primary/source data payloads",
    )
    download.add_argument(
        "--path",
        action="append",
        default=[],
        help="explicit dataset path prefix; may be repeated",
    )
    download.add_argument(
        "--dry-run", action="store_true", help="print the selection without downloading"
    )
    args = parser.parse_args()

    files = inventory_files()
    if args.command == "inventory":
        payload = json.dumps([asdict(file) for file in files], indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(payload)
        else:
            print(payload, end="")
        return

    selected = select_files(
        files,
        include_large=args.include_large,
        path_prefixes=tuple(args.path),
    )
    if args.dry_run:
        print(
            json.dumps(
                {
                    "file_count": len(selected),
                    "total_bytes": sum(file.size for file in selected),
                    "paths": [file.path for file in selected],
                },
                indent=2,
            )
        )
        return
    results = download_files(args.cache_dir, selected)
    print(
        json.dumps(
            {
                "cache_dir": str(cache_layout(args.cache_dir)[0]),
                "file_count": len(results),
                "downloaded": sum(not item.skipped for item in results),
                "reused": sum(item.skipped for item in results),
                "total_bytes": sum(item.size for item in results),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
