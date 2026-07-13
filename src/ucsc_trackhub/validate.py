from __future__ import annotations

import hashlib
import re
from pathlib import Path

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
INVALID_S3_FOLDER_PATTERN = re.compile(r"(^/|/$|//|[\\\s]|(^|/)\.\.?(/|$))")
NON_ALNUM_PATTERN = re.compile(r"[^A-Za-z0-9_]+")
MULTI_UNDERSCORE_PATTERN = re.compile(r"_+")


def list_bigwig_files(bw_dir: Path) -> list[Path]:
    if not bw_dir.exists():
        raise ValueError(f"BigWig directory does not exist: {bw_dir}")
    if not bw_dir.is_dir():
        raise ValueError(f"BigWig path is not a directory: {bw_dir}")

    bw_files = sorted(path for path in bw_dir.iterdir() if path.is_file() and path.suffix == ".bw")
    if not bw_files:
        raise ValueError(f"No .bw files found in: {bw_dir}")
    return bw_files


def validate_email(email: str) -> str:
    cleaned = email.strip()
    if not EMAIL_PATTERN.match(cleaned):
        raise ValueError(f"Invalid email address: {email}")
    return cleaned


def validate_s3_folder(s3_folder: str) -> str:
    cleaned = s3_folder.strip()
    if not cleaned:
        raise ValueError("s3-folder cannot be empty")
    if INVALID_S3_FOLDER_PATTERN.search(cleaned):
        raise ValueError(
            "s3-folder must not start or end with '/', contain spaces, contain backslashes, "
            "or use path traversal segments like '.' or '..'"
        )
    return cleaned


def sanitize_track_id(raw_value: str) -> str:
    candidate = NON_ALNUM_PATTERN.sub("_", raw_value.strip())
    candidate = MULTI_UNDERSCORE_PATTERN.sub("_", candidate).strip("_")
    if not candidate:
        candidate = "track"
    if not candidate[0].isalpha():
        candidate = f"track_{candidate}"
    return candidate


def humanize_label(file_name: str) -> str:
    stem = Path(file_name).stem
    label = stem.replace("_", " ").replace("-", " ")
    return " ".join(label.split())


def unique_track_id(base_id: str, source_name: str, used_ids: set[str]) -> str:
    if base_id not in used_ids:
        used_ids.add(base_id)
        return base_id

    source_hash = hashlib.sha1(source_name.encode("utf-8")).hexdigest()[:6]
    candidate = f"{base_id}_{source_hash}"
    if candidate not in used_ids:
        used_ids.add(candidate)
        return candidate

    index = 2
    while True:
        candidate = f"{base_id}_{source_hash}_{index}"
        if candidate not in used_ids:
            used_ids.add(candidate)
            return candidate
        index += 1
