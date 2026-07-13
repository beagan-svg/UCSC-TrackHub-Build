from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from ucsc_trackhub.config import Settings
from ucsc_trackhub.hub import TrackSource, build_track_specs, render_hub_text
from ucsc_trackhub.s3 import check_aws_credentials, create_s3_client, upload_bigwig_files, upload_hub_file
from ucsc_trackhub.validate import list_bigwig_files, sanitize_track_id, validate_email, validate_s3_folder


def _default_output_dir() -> Path:
    return Path.cwd() / f"hub_results_{datetime.now().strftime('%Y%m%d')}"


def _resolve_output_dir(requested_output_dir: str | None) -> Path:
    output_dir = Path(requested_output_dir).expanduser().resolve() if requested_output_dir else _default_output_dir()
    if not output_dir.exists():
        return output_dir

    suffix = 1
    original = output_dir
    while output_dir.exists():
        output_dir = Path(f"{original}-{suffix}")
        suffix += 1
    return output_dir


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ucsc-trackhub",
        description="Upload BigWig files to S3 and publish a UCSC Genome Browser track hub.",
    )
    parser.add_argument(
        "--bw-dir",
        required=True,
        help="Local folder that contains your BigWig (.bw) files",
    )
    parser.add_argument(
        "--s3-folder",
        required=True,
        help="Name of the folder created under the S3 base path for this hub",
    )
    parser.add_argument("--s3-bucket", required=True, help="S3 bucket that will store the tracks and hub file")
    parser.add_argument("--s3-region", required=True, help="AWS region of the bucket, for example us-east-2")
    parser.add_argument(
        "--s3-base-path",
        required=True,
        help="Shared prefix inside the bucket where hubs live, for example /hubr",
    )
    parser.add_argument("--aws-profile", required=True, help="AWS named profile used for the upload")
    parser.add_argument(
        "--track-name",
        required=True,
        help="Internal parent track id shown in the hub (letters, numbers, underscores)",
    )
    parser.add_argument(
        "--short-label",
        required=True,
        help="Short display name shown in the UCSC track list",
    )
    parser.add_argument(
        "--long-label",
        required=True,
        help="Longer description shown on hover or in track details",
    )
    parser.add_argument(
        "--genome",
        required=True,
        help="Genome assembly that matches your BigWig files, for example mm10 or hg38",
    )
    parser.add_argument("--email", required=True, help="Contact email UCSC requires for hub registration")
    parser.add_argument(
        "--output-dir",
        help="Local folder for hub.txt and the run log. Defaults to hub_results_YYYYMMDD in the current directory",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Check inputs and print planned uploads without writing to S3",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    settings = Settings.from_inputs(
        s3_bucket=args.s3_bucket,
        s3_region=args.s3_region,
        s3_base_path=args.s3_base_path,
        aws_profile=args.aws_profile,
    )
    bw_dir = Path(args.bw_dir).expanduser().resolve()
    s3_folder = validate_s3_folder(args.s3_folder)
    parent_track_name = sanitize_track_id(args.track_name)
    email = validate_email(args.email)
    bw_files = list_bigwig_files(bw_dir)

    output_dir = _resolve_output_dir(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    hub_file = output_dir / "hub.txt"
    log_file = output_dir / f"hub_upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    print(f"Found {len(bw_files)} BigWig file(s) in {bw_dir}")
    print(f"S3 bucket: {settings.s3_bucket}")
    print(f"S3 region: {settings.s3_region}")
    print(f"S3 base path: {settings.s3_base_path}")
    print(f"S3 folder: {s3_folder}")
    print(f"Output directory: {output_dir}")

    s3_client = create_s3_client(profile=settings.aws_profile, region=settings.s3_region)
    if not args.dry_run:
        check_aws_credentials(s3_client)

    uploaded_tracks = upload_bigwig_files(
        s3_client=s3_client,
        bucket=settings.s3_bucket,
        region=settings.s3_region,
        base_path=settings.s3_base_path,
        s3_folder=s3_folder,
        bw_files=bw_files,
        dry_run=args.dry_run,
    )
    if len(uploaded_tracks) != len(bw_files):
        raise RuntimeError(
            f"Upload verification failed: local_count={len(bw_files)} uploaded_count={len(uploaded_tracks)}"
        )

    track_sources = [TrackSource(file_name=track.file_name, url=track.url) for track in uploaded_tracks]
    track_specs = build_track_specs(track_sources)
    hub_text = render_hub_text(
        parent_track_name=parent_track_name,
        parent_short_label=args.short_label.strip(),
        parent_long_label=args.long_label.strip(),
        genome=args.genome.strip(),
        email=email,
        tracks=track_specs,
    )
    hub_file.write_text(hub_text, encoding="utf-8")
    print(f"Wrote hub file: {hub_file}")

    hub_url = upload_hub_file(
        s3_client=s3_client,
        bucket=settings.s3_bucket,
        region=settings.s3_region,
        base_path=settings.s3_base_path,
        s3_folder=s3_folder,
        hub_file=hub_file,
        dry_run=args.dry_run,
    )

    log_file.write_text(
        "\n".join(
            [
                f"Hub URL: {hub_url}",
                f"Output directory: {output_dir}",
                f"Uploaded tracks: {len(uploaded_tracks)}",
                f"Dry run: {args.dry_run}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"Hub URL: {hub_url}")
    print(f"Run log: {log_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
