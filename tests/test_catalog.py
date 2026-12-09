"""Unit tests for catalog constants and alias integrity."""

import unittest

from deezer_playlist_generator.catalog import ALIASES, DESCRIPTION, TITLE, TRACKS
from deezer_playlist_generator.models import TrackRequest


class CatalogHappyPathTests(unittest.TestCase):
    def test_title_and_description_are_nonempty(self) -> None:
        self.assertTrue(TITLE.strip())
        self.assertTrue(DESCRIPTION.strip())

    def test_tracks_are_track_requests(self) -> None:
        self.assertGreater(len(TRACKS), 0)
        self.assertTrue(all(isinstance(track, TrackRequest) for track in TRACKS))


class CatalogInvalidInputTests(unittest.TestCase):
    def test_alias_keys_must_be_artist_title_pairs(self) -> None:
        for key in ALIASES:
            self.assertIsInstance(key, tuple)
            self.assertEqual(len(key), 2)
            self.assertTrue(all(isinstance(part, str) and part for part in key))

    def test_alias_entries_require_artists_and_titles(self) -> None:
        for alias in ALIASES.values():
            self.assertIn("artists", alias)
            self.assertIn("titles", alias)
            self.assertIsInstance(alias["artists"], list)
            self.assertIsInstance(alias["titles"], list)
            self.assertGreater(len(alias["artists"]), 0)
            self.assertGreater(len(alias["titles"]), 0)

    def test_tracks_do_not_contain_empty_artist_or_title(self) -> None:
        for track in TRACKS:
            self.assertTrue(track.artist.strip())
            self.assertTrue(track.title.strip())


if __name__ == "__main__":
    unittest.main()
