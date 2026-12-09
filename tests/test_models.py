"""Unit tests for shared data models."""

import unittest

from deezer_playlist_generator.models import PlaylistPreferences, TrackRequest


class PlaylistPreferencesHappyPathTests(unittest.TestCase):
    def test_stores_provided_fields(self) -> None:
        prefs = PlaylistPreferences(
            keywords=["jazz"],
            track_count=12,
            prefer_obscure=True,
            create_on_deezer=False,
        )
        self.assertEqual(prefs.keywords, ["jazz"])
        self.assertEqual(prefs.track_count, 12)
        self.assertTrue(prefs.prefer_obscure)
        self.assertFalse(prefs.create_on_deezer)

    def test_instances_with_same_values_are_equal(self) -> None:
        left = PlaylistPreferences(["a"], 10, False, True)
        right = PlaylistPreferences(["a"], 10, False, True)
        self.assertEqual(left, right)


class PlaylistPreferencesInvalidInputTests(unittest.TestCase):
    def test_missing_argument_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            PlaylistPreferences(keywords=["a"], track_count=10, prefer_obscure=False)  # type: ignore[call-arg]

    def test_frozen_instance_rejects_mutation(self) -> None:
        prefs = PlaylistPreferences(["a"], 10, False, True)
        with self.assertRaises(Exception):
            prefs.track_count = 20  # type: ignore[misc]

    def test_wrong_constructor_arity_raises(self) -> None:
        with self.assertRaises(TypeError):
            PlaylistPreferences(["a"])  # type: ignore[call-arg]


class TrackRequestHappyPathTests(unittest.TestCase):
    def test_stores_artist_and_title(self) -> None:
        request = TrackRequest("Radiohead", "Creep")
        self.assertEqual(request.artist, "Radiohead")
        self.assertEqual(request.title, "Creep")

    def test_equal_requests_compare_equal(self) -> None:
        self.assertEqual(
            TrackRequest("A", "B"),
            TrackRequest("A", "B"),
        )


class TrackRequestInvalidInputTests(unittest.TestCase):
    def test_missing_title_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            TrackRequest("Radiohead")  # type: ignore[call-arg]

    def test_frozen_instance_rejects_mutation(self) -> None:
        request = TrackRequest("A", "B")
        with self.assertRaises(Exception):
            request.artist = "C"  # type: ignore[misc]

    def test_extra_positional_argument_raises(self) -> None:
        with self.assertRaises(TypeError):
            TrackRequest("A", "B", "C")  # type: ignore[call-arg]


if __name__ == "__main__":
    unittest.main()
