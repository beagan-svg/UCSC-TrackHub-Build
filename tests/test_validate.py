from pathlib import Path

import pytest

from ucsc_trackhub.validate import (
    list_bigwig_files,
    sanitize_track_id,
    unique_track_id,
    validate_email,
    validate_s3_folder,
)


def test_list_bigwig_files_returns_sorted_bigwigs(tmp_path: Path) -> None:
    (tmp_path / "b.bw").write_text("", encoding="utf-8")
    (tmp_path / "a.bw").write_text("", encoding="utf-8")
    (tmp_path / "ignore.txt").write_text("", encoding="utf-8")

    files = list_bigwig_files(tmp_path)
    assert [path.name for path in files] == ["a.bw", "b.bw"]


def test_list_bigwig_files_raises_when_empty(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="No .bw files found"):
        list_bigwig_files(tmp_path)


def test_validate_email() -> None:
    assert validate_email("user@example.com") == "user@example.com"
    with pytest.raises(ValueError, match="Invalid email"):
        validate_email("invalid-email")


def test_validate_s3_folder_rejects_path_traversal() -> None:
    with pytest.raises(ValueError, match="must not"):
        validate_s3_folder("../bad-folder")


def test_sanitize_track_id_enforces_ucsc_rules() -> None:
    assert sanitize_track_id("  123 weird track  ") == "track_123_weird_track"
    assert sanitize_track_id("my.track/name") == "my_track_name"


def test_unique_track_id_uses_hash_on_collision() -> None:
    used_ids: set[str] = set()
    first = unique_track_id("trackA", "alpha.bw", used_ids)
    second = unique_track_id("trackA", "beta.bw", used_ids)
    third = unique_track_id("trackA", "beta.bw", used_ids)

    assert first == "trackA"
    assert second.startswith("trackA_")
    assert third.startswith(second)
