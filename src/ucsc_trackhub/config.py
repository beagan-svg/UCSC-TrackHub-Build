from __future__ import annotations

from dataclasses import dataclass


def _required_value(value: str, name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{name} is required.")
    return cleaned


@dataclass(frozen=True)
class Settings:
    s3_bucket: str
    s3_region: str
    s3_base_path: str
    aws_profile: str

    @classmethod
    def from_inputs(
        cls,
        *,
        s3_bucket: str,
        s3_region: str,
        s3_base_path: str,
        aws_profile: str,
    ) -> "Settings":
        return cls(
            s3_bucket=_required_value(s3_bucket, "--s3-bucket"),
            s3_region=_required_value(s3_region, "--s3-region"),
            s3_base_path=_required_value(s3_base_path, "--s3-base-path"),
            aws_profile=_required_value(aws_profile, "--aws-profile"),
        )
