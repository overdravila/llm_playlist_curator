"""Unit tests for CuratedPlaylist validation."""

import unittest

from pydantic import ValidationError

from deezer_playlist_generator.curated_playlist import CuratedPlaylist
from deezer_playlist_generator.models import TrackRequest


class CuratedPlaylistHappyPathTests(unittest.TestCase):
    def test_model_validate_from_dict(self) -> None:
        playlist = CuratedPlaylist.model_validate(
            {
                "title": "Night Drive",
                "description": "Late-night mood",
                "tracks": [
                    {"artist": "Radiohead", "title": "Creep"},
                    {"artist": "Nirvana", "title": "Lithium"},
                ],
            }
        )
        self.assertEqual(playlist.title, "Night Drive")
        self.assertEqual(len(playlist.tracks), 2)
        self.assertIsInstance(playlist.tracks[0], TrackRequest)

    def test_model_validate_json_round_trip(self) -> None:
        original = CuratedPlaylist(
            title="Mix",
            description="Desc",
            tracks=[TrackRequest("A", "B")],
        )
        restored = CuratedPlaylist.model_validate_json(original.model_dump_json())
        self.assertEqual(restored, original)


class CuratedPlaylistInvalidInputTests(unittest.TestCase):
    def test_missing_title_raises(self) -> None:
        with self.assertRaises(ValidationError):
            CuratedPlaylist.model_validate(
                {
                    "description": "Desc",
                    "tracks": [{"artist": "A", "title": "B"}],
                }
            )

    def test_tracks_must_be_a_list(self) -> None:
        with self.assertRaises(ValidationError):
            CuratedPlaylist.model_validate(
                {
                    "title": "Mix",
                    "description": "Desc",
                    "tracks": "not-a-list",
                }
            )

    def test_track_missing_artist_raises(self) -> None:
        with self.assertRaises(ValidationError):
            CuratedPlaylist.model_validate(
                {
                    "title": "Mix",
                    "description": "Desc",
                    "tracks": [{"title": "Only Title"}],
                }
            )

    def test_invalid_json_raises(self) -> None:
        with self.assertRaises(Exception):
            CuratedPlaylist.model_validate_json("{bad")


if __name__ == "__main__":
    unittest.main()
