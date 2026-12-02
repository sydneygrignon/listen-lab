import io
import json
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from history import monthly, rankings, read_history

APP = Path(__file__).resolve().parents[1] / "listenlab.py"


def play(artist, date="2024-01-12T12:00:00Z"):
    return {
        "ts": date, "ms_played": 180_000,
        "master_metadata_album_artist_name": artist,
        "master_metadata_track_name": "Same title",
        "ip_addr": "192.0.2.10",
    }


def load(*rows):
    return read_history(io.BytesIO(json.dumps(rows).encode()))


class HistoryTests(unittest.TestCase):
    def test_import_filters_invalid_rows_and_unneeded_fields(self):
        frame = load(play("One"), play("Two", "invalid"), play(None))
        self.assertEqual(list(frame.columns), ["timestamp", "artist", "track", "minutes"])
        self.assertEqual(frame["minutes"].tolist(), [3])
        self.assertEqual(str(frame["timestamp"].dt.tz), "UTC")

    def test_rejects_empty_and_incompatible_exports(self):
        for data in (b"{", b"[]", b"{}", b'[{"endTime":"2024-01-01"}]'):
            with self.subTest(data=data), self.assertRaises(ValueError):
                read_history(io.BytesIO(data))

    def test_same_title_ranks_separately_and_monthly_fills_gaps(self):
        frame = load(play("One"), play("Two", "2024-03-12T12:00:00Z"))
        self.assertEqual(rankings(frame, ["artist", "track"])["artist"].tolist(), ["One", "Two"])
        self.assertEqual(monthly(frame.iloc[[0]], frame)["minutes"].tolist(), [3, 0, 0])


class AppTests(unittest.TestCase):
    def test_fictional_demo_and_year_filter(self):
        app = AppTest.from_file(str(APP)).run()
        self.assertFalse(app.exception)
        full_hours = app.metric[0].value
        app.sidebar.selectbox[0].set_value(2024).run()
        self.assertFalse(app.exception)
        self.assertNotEqual(full_hours, app.metric[0].value)

    def test_upload_and_artist_drilldown_follow_year_filter(self):
        app = AppTest.from_file(str(APP)).run()
        app.sidebar.radio[0].set_value("My Spotify export").run()
        self.assertTrue(app.info)
        contents = json.dumps([play("Earlier"), play("Later", "2025-01-12T12:00:00Z")]).encode()
        app.sidebar.file_uploader[0].set_value([("test.json", contents, "application/json")]).run()
        self.assertFalse(app.exception)
        app.sidebar.selectbox[0].set_value(2025).run()
        artist = next(widget for widget in app.selectbox if widget.label == "Artist")
        self.assertFalse(app.exception)
        self.assertEqual(artist.options, ["Later"])
