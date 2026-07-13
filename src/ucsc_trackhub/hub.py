from __future__ import annotations

import colorsys
from dataclasses import dataclass

from ucsc_trackhub.validate import humanize_label, sanitize_track_id, unique_track_id


@dataclass(frozen=True)
class TrackSource:
    file_name: str
    url: str


@dataclass(frozen=True)
class TrackSpec:
    track_id: str
    short_label: str
    long_label: str
    url: str
    color: tuple[int, int, int]
    priority: int


def _color_for_priority(priority: int) -> tuple[int, int, int]:
    hue = (priority * 0.05) % 1
    red, green, blue = [int(channel * 255) for channel in colorsys.hsv_to_rgb(hue, 1, 1)]
    return red, green, blue


def build_track_specs(track_sources: list[TrackSource]) -> list[TrackSpec]:
    track_specs: list[TrackSpec] = []
    used_ids: set[str] = set()

    for priority, source in enumerate(track_sources, start=1):
        base_id = sanitize_track_id(source.file_name.rsplit(".", maxsplit=1)[0])
        track_id = unique_track_id(base_id=base_id, source_name=source.file_name, used_ids=used_ids)
        label = humanize_label(source.file_name)
        track_specs.append(
            TrackSpec(
                track_id=track_id,
                short_label=label,
                long_label=label,
                url=source.url,
                color=_color_for_priority(priority),
                priority=priority,
            )
        )
    return track_specs


def render_hub_text(
    *,
    parent_track_name: str,
    parent_short_label: str,
    parent_long_label: str,
    genome: str,
    email: str,
    tracks: list[TrackSpec],
) -> str:
    header = "\n".join(
        [
            f"hub {parent_track_name}_hub",
            f"shortLabel {parent_short_label} Hub",
            f"longLabel {parent_long_label} Hub",
            "useOneFile on",
            f"email {email}",
            "",
            f"genome {genome}",
            "",
            f"track {parent_track_name}",
            "container multiWig",
            f"shortLabel {parent_short_label}",
            f"longLabel {parent_long_label}",
            "type bigWig",
            "aggregate none",
            "showSubtrackColorOnUi on",
            "visibility full",
            "autoScale on",
            "alwaysZero on",
            "",
        ]
    )

    track_blocks: list[str] = []
    for track in tracks:
        track_blocks.append(
            "\n".join(
                [
                    f"track {track.track_id}",
                    f"bigDataUrl {track.url}",
                    f"parent {parent_track_name}",
                    f"shortLabel {track.short_label}",
                    f"longLabel {track.long_label}",
                    "type bigWig",
                    "visibility full",
                    "autoScale on",
                    f"color {track.color[0]},{track.color[1]},{track.color[2]}",
                    "alwaysZero on",
                    "maxHeightPixels 100:40:8",
                    f"priority {track.priority}",
                    "",
                ]
            )
        )

    return header + "\n".join(track_blocks)
