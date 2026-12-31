from pathlib import Path

import pytest

from biosdata.pennsieve import (
    DatasetFile,
    cache_layout,
    cache_status,
    safe_cache_path,
    select_files,
    sha256_digest_matches,
    sha256_file_digest,
)


def file(path: str, size: int = 1) -> DatasetFile:
    return DatasetFile(
        path=path,
        name=path.rsplit("/", 1)[-1],
        size=size,
        file_type="",
        sha256="",
        s3_version="",
    )


def test_conservative_selection_excludes_large_payloads() -> None:
    files = (
        file("files/README.md"),
        file("metadata/schema.json"),
        file("files/primary/pig-a.h5", 1_000_000),
        file("files/source/pig-a.zip", 1_000_000),
    )

    assert [item.path for item in select_files(files)] == [
        "files/README.md",
        "metadata/schema.json",
    ]
    assert len(select_files(files, include_large=True)) == 4


def test_explicit_prefix_selection_can_include_primary_data() -> None:
    files = (file("files/primary/pig-a.h5"), file("metadata/schema.json"))
    assert [item.path for item in select_files(files, path_prefixes=("files/primary",))] == [
        "files/primary/pig-a.h5"
    ]


def test_sha256_accepts_pennsieve_base64_representation() -> None:
    digest = bytes(range(32))
    import base64

    assert sha256_digest_matches(digest, base64.b64encode(digest).decode("ascii"))
    assert sha256_digest_matches(digest, digest.hex())
    assert not sha256_digest_matches(digest, "incorrect")


def test_safe_cache_path_rejects_traversal(tmp_path: Path) -> None:
    assert safe_cache_path(tmp_path, ["files"], "README.md").name == "README.md"
    with pytest.raises(ValueError, match="unsafe cache path"):
        safe_cache_path(tmp_path, ["files", ".."], "README.md")
    with pytest.raises(ValueError, match="unsafe cache path"):
        safe_cache_path(tmp_path, ["files"], "../README.md")


def test_cache_status_defaults_and_manifest(tmp_path: Path) -> None:
    empty = cache_status(tmp_path)
    assert empty["populated"] is False
    assert empty["file_count"] == 0

    _, metadata = cache_layout(tmp_path)
    metadata.mkdir(parents=True)
    (metadata / "cache-manifest.json").write_text(
        '{"schema_version":"bioscompanion.pennsieve-cache.v1","file_count":2,"total_bytes":10}'
    )
    populated = cache_status(tmp_path)
    assert populated["populated"] is True
    assert populated["file_count"] == 2
    assert populated["total_bytes"] == 10


def test_sha256_file_digest_matches_content(tmp_path: Path) -> None:
    import hashlib

    path = tmp_path / "payload.bin"
    payload = b"bios" * 1000
    path.write_bytes(payload)
    assert sha256_file_digest(path) == hashlib.sha256(payload).digest()
