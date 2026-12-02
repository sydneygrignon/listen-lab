"""Load Spotify Extended Streaming History and summarize music plays."""

import json
import random
from datetime import timedelta

import pandas as pd

COLUMNS = {
    "ts": "timestamp",
    "master_metadata_album_artist_name": "artist",
    "master_metadata_track_name": "track",
    "ms_played": "milliseconds",
}


def read_history(file):
    try:
        records = json.load(file)
    except (ValueError, RecursionError) as error:
        raise ValueError("This file contains invalid JSON.") from error
    if not isinstance(records, list) or not records:
        raise ValueError("Choose a nonempty Extended Streaming History audio JSON.")
    rows = []
    for record in records:
        if not isinstance(record, dict):
            continue
        timestamp, artist, track, duration = (record.get(field) for field in COLUMNS)
        if (
            all(isinstance(value, str) and value.strip() for value in (timestamp, artist, track))
            and isinstance(duration, (int, float))
            and not isinstance(duration, bool)
            and 0 < duration <= 2**63 - 1
        ):
            rows.append((timestamp, artist.strip(), track.strip(), duration))
    frame = pd.DataFrame(rows, columns=list(COLUMNS.values()))
    frame["timestamp"] = pd.to_datetime(
        frame["timestamp"], format="ISO8601", errors="coerce", utc=True
    )
    frame = frame.dropna(subset=["timestamp"]).copy()
    if frame.empty:
        raise ValueError("No music plays found. Choose Spotify’s Extended Streaming History audio JSON.")
    frame["minutes"] = frame.pop("milliseconds") / 60_000
    return frame


def rankings(frame, fields):
    return (
        frame.groupby(fields, as_index=False)["minutes"].sum()
        .sort_values(["minutes", *fields], ascending=[False] + [True] * len(fields))
        .head(10)
    )


def monthly(frame, window):
    months = pd.date_range(
        window["timestamp"].min().normalize().replace(day=1),
        window["timestamp"].max().normalize().replace(day=1),
        freq="MS",
    )
    return (
        frame.set_index("timestamp")["minutes"].resample("MS").sum()
        .reindex(months, fill_value=0).rename_axis("month").reset_index()
    )


def demo_history():
    """Generate fictional plays without using anybody’s export."""
    rng = random.Random(16)
    catalog = {
        "Soft Atlas": ("Window Seat", "Almost Blue", "Overpass"),
        "Pool Cinema": ("Still Life", "Slow Dive", "Window Seat"),
        "Tern Arcade": ("Low Tide", "Double Take", "Half Step"),
        "Silt Radio": ("Small Hours", "Long Way Home", "Open Late"),
        "Peach Static": ("Familiar Weather", "Paper Sun", "Thursday"),
        "Night Decimal": ("Streetlight Sequence", "Spare Key", "One More Stop"),
    }
    rows = []
    for month in pd.date_range("2023-01-01", "2025-12-01", freq="MS", tz="UTC"):
        weights = [5, 4, 3, 2, 1, 1]
        offset = month.year - 2023
        for artist in rng.choices(list(catalog), weights[offset:] + weights[:offset], k=rng.randint(140, 460)):
            date = month + timedelta(days=rng.randrange(26), hours=rng.randrange(24))
            rows.append((date, artist, rng.choice(catalog[artist]), rng.uniform(1.3, 5)))
    return pd.DataFrame(rows, columns=["timestamp", "artist", "track", "minutes"])
