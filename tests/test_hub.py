from ucsc_trackhub.hub import TrackSource, build_track_specs, render_hub_text


def test_build_track_specs_generates_unique_ids() -> None:
    tracks = [
        TrackSource(file_name="Neuron-GroupA.bw", url="https://example.org/1.bw"),
        TrackSource(file_name="Neuron_GroupA.bw", url="https://example.org/2.bw"),
        TrackSource(file_name="123-start.bw", url="https://example.org/3.bw"),
    ]

    specs = build_track_specs(tracks)
    ids = [spec.track_id for spec in specs]

    assert len(ids) == len(set(ids))
    assert ids[0] == "Neuron_GroupA"
    assert ids[1].startswith("Neuron_GroupA_")
    assert ids[2].startswith("track_")


def test_render_hub_text_contains_header_and_tracks() -> None:
    tracks = [
        TrackSource(file_name="alpha.bw", url="https://example.org/alpha.bw"),
        TrackSource(file_name="beta.bw", url="https://example.org/beta.bw"),
    ]
    specs = build_track_specs(tracks)

    hub_text = render_hub_text(
        parent_track_name="parentTrack",
        parent_short_label="Parent",
        parent_long_label="Parent Long",
        genome="mm10",
        email="user@example.com",
        tracks=specs,
    )

    assert "hub parentTrack_hub" in hub_text
    assert "track parentTrack" in hub_text
    assert "genome mm10" in hub_text
    assert "track alpha" in hub_text
    assert "track beta" in hub_text
    assert "priority 1" in hub_text
    assert "priority 2" in hub_text
