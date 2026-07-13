from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import boto3


@dataclass(frozen=True)
class UploadedTrack:
    file_name: str
    key: str
    url: str


def _normalize_base_path(base_path: str) -> str:
    normalized = base_path.strip("/")
    if not normalized:
        raise ValueError("--s3-base-path cannot be empty.")
    return normalized


def _track_key(base_path: str, s3_folder: str, file_name: str) -> str:
    normalized_base_path = _normalize_base_path(base_path)
    return f"{normalized_base_path}/{s3_folder}/tracks/{file_name}"


def _hub_key(base_path: str, s3_folder: str) -> str:
    normalized_base_path = _normalize_base_path(base_path)
    return f"{normalized_base_path}/{s3_folder}/hub/hub.txt"


def public_url(bucket: str, region: str, key: str) -> str:
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


def create_s3_client(*, profile: str | None, region: str):
    session_kwargs = {"region_name": region}
    if profile:
        session_kwargs["profile_name"] = profile
    session = boto3.Session(**session_kwargs)
    return session.client("s3")


def check_aws_credentials(s3_client) -> None:
    s3_client.list_buckets()


def upload_bigwig_files(
    *,
    s3_client,
    bucket: str,
    region: str,
    base_path: str,
    s3_folder: str,
    bw_files: list[Path],
    dry_run: bool,
) -> list[UploadedTrack]:
    uploaded: list[UploadedTrack] = []
    for bw_file in bw_files:
        key = _track_key(base_path=base_path, s3_folder=s3_folder, file_name=bw_file.name)
        url = public_url(bucket=bucket, region=region, key=key)
        if dry_run:
            print(f"[dry-run] upload {bw_file} -> s3://{bucket}/{key}")
        else:
            s3_client.upload_file(
                str(bw_file),
                bucket,
                key,
                ExtraArgs={"ACL": "public-read"},
            )
            s3_client.head_object(Bucket=bucket, Key=key)
        uploaded.append(UploadedTrack(file_name=bw_file.name, key=key, url=url))
    return uploaded


def upload_hub_file(
    *,
    s3_client,
    bucket: str,
    region: str,
    base_path: str,
    s3_folder: str,
    hub_file: Path,
    dry_run: bool,
) -> str:
    hub_key = _hub_key(base_path=base_path, s3_folder=s3_folder)
    hub_url = public_url(bucket=bucket, region=region, key=hub_key)
    if dry_run:
        print(f"[dry-run] upload {hub_file} -> s3://{bucket}/{hub_key}")
        return hub_url

    s3_client.upload_file(
        str(hub_file),
        bucket,
        hub_key,
        ExtraArgs={"ACL": "public-read"},
    )
    s3_client.head_object(Bucket=bucket, Key=hub_key)
    return hub_url
