# ucsc-trackhub

`ucsc-trackhub` uploads local BigWig (`.bw`) files to S3, writes a UCSC `hub.txt`, publishes that hub to S3, and prints the URL you can paste into UCSC Track Hubs.

Naming used in this repo:

- Project, CLI, and install name: `ucsc-trackhub`
- Python import package: `ucsc_trackhub` (underscores are required by Python)

## Install

From the project root, with [uv](https://docs.astral.sh/uv/):

```bash
uv venv
source .venv/bin/activate
uv pip install .
```

For development (includes pytest):

```bash
uv sync --group dev
source .venv/bin/activate
```

## Prerequisites

- [uv](https://docs.astral.sh/uv/) installed
- AWS credentials with write access to the target S3 bucket
- A local folder that contains one or more `.bw` files
- A project-local `.venv` with `ucsc-trackhub` installed

## Parameters

| Parameter | What it means |
| --- | --- |
| `--bw-dir` | Local folder that contains your BigWig (`.bw`) files. Only top-level `.bw` files are used. |
| `--s3-folder` | Folder name created for this hub under the S3 base path. Example: `spinal_cord_atac_2025`. |
| `--s3-bucket` | S3 bucket that stores the tracks and hub file. Example: `viral-genetic-tools`. |
| `--s3-region` | AWS region of that bucket. Example: `us-east-2`. |
| `--s3-base-path` | Shared prefix inside the bucket where hubs live. Example: `/hubr`. |
| `--aws-profile` | AWS named profile used for the upload. Example: `default`. |
| `--track-name` | Internal parent track id in the hub. Example: `spinalCordATAC`. |
| `--short-label` | Short name shown in the UCSC track list. Example: `SC ATAC`. |
| `--long-label` | Longer description shown on hover or in track details. |
| `--genome` | Genome assembly that matches your BigWig files. Example: `mm10`, `hg38`. |
| `--email` | Contact email UCSC requires for hub registration. |
| `--output-dir` | Optional local folder for `hub.txt` and the run log. Defaults to `hub_results_YYYYMMDD`. |
| `--dry-run` | Optional. Check inputs and print planned uploads without writing to S3. |

There are no baked-in defaults for bucket, region, base path, or AWS profile. Pass them on the command line each time, or set shell variables yourself and expand them in the command.

## Example

```bash
ucsc-trackhub \
  --bw-dir /path/to/bigwigs \
  --s3-folder spinal_cord_atac_2025 \
  --s3-bucket viral-genetic-tools \
  --s3-region us-east-2 \
  --s3-base-path /hubr \
  --aws-profile default \
  --track-name spinalCordATAC \
  --short-label "SC ATAC" \
  --long-label "Spinal Cord ATAC-seq Class Labels" \
  --genome mm10 \
  --email your.email@example.com
```

## Output

Each run writes:

- `hub.txt` in the selected output directory
- `hub_upload_<timestamp>.log` in the same directory

The hub URL looks like:

```text
https://<bucket>.s3.<region>.amazonaws.com/<base_path>/<s3_folder>/hub/hub.txt
```

## Load in UCSC

1. Open [UCSC Genome Browser](https://genome.ucsc.edu).
2. Select the same genome build you passed with `--genome`.
3. Go to `My Data` -> `Track Hubs`.
4. Paste the hub URL in the Connect Hub form.
5. Click `Add Hub`.

## Notes on re-runs

- If you run the tool again with the same `--s3-folder`, it overwrites the previous tracks and hub in that folder.
- UCSC track names can only use letters, numbers, and underscores, and they must start with a letter. The tool rewrites each BigWig file name to meet that rule. If two files would get the same track name, it adds a short suffix so each track stays unique.
- The bucket needs to allow public read access so UCSC can load your tracks.
