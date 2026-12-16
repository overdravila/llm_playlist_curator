"""Unit tests for shared data models."""

import unittest

from pydantic import ValidationError

from deezer_playlist_generator.models import (
    CuratedPlaylist,
    DiscoveryPlan,
    PlaylistPreferences,
    TrackCandidate,
    TrackRequest,
    TrackSeed,
)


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
        left = PlaylistPreferences(
            keywords=["a"],
            track_count=10,
            prefer_obscure=False,
            create_on_deezer=True,
        )
        right = PlaylistPreferences(
            keywords=["a"],
            track_count=10,
            prefer_obscure=False,
            create_on_deezer=True,
        )
        self.assertEqual(left, right)


class PlaylistPreferencesInvalidInputTests(unittest.TestCase):
    def test_missing_argument_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            PlaylistPreferences(
                keywords=["a"],
                track_count=10,
                prefer_obscure=False,
            )  # type: ignore[call-arg]

    def test_wrong_track_count_type_raises(self) -> None:
        with self.assertRaises(ValidationError):
            PlaylistPreferences(
                keywords=["a"],
                track_count="ten",  # type: ignore[arg-type]
                prefer_obscure=False,
                create_on_deezer=True,
            )

    def test_incomplete_constructor_raises(self) -> None:
        with self.assertRaises(ValidationError):
            PlaylistPreferences.model_validate({"keywords": ["a"]})

    def test_frozen_instance_rejects_mutation(self) -> None:
        prefs = PlaylistPreferences(
            keywords=["a"],
            track_count=10,
            prefer_obscure=False,
            create_on_deezer=True,
        )
        with self.assertRaises(ValidationError):
            prefs.track_count = 20  # type: ignore[misc]


class TrackRequestHappyPathTests(unittest.TestCase):
    def test_stores_artist_and_title(self) -> None:
        request = TrackRequest(artist="Radiohead", title="Creep")
        self.assertEqual(request.artist, "Radiohead")
        self.assertEqual(request.title, "Creep")

    def test_equal_requests_compare_equal(self) -> None:
        self.assertEqual(
            TrackRequest(artist="A", title="B"),
            TrackRequest(artist="A", title="B"),
        )


class TrackRequestInvalidInputTests(unittest.TestCase):
    def test_missing_title_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            TrackRequest(artist="Radiohead")  # type: ignore[call-arg]

    def test_missing_artist_raises_validation_error(self) -> None:
        with self.assertRaises(ValidationError):
            TrackRequest(title="Creep")  # type: ignore[call-arg]

    def test_positional_arguments_raise_type_error(self) -> None:
        with self.assertRaises(TypeError):
            TrackRequest("A", "B")  # type: ignore[misc]

    def test_frozen_instance_rejects_mutation(self) -> None:
        request = TrackRequest(artist="A", title="B")
        with self.assertRaises(ValidationError):
            request.artist = "C"  # type: ignore[misc]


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
            tracks=[TrackRequest(artist="A", title="B")],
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

    def test_frozen_instance_rejects_mutation(self) -> None:
        playlist = CuratedPlaylist(
            title="Mix",
            description="Desc",
            tracks=[TrackRequest(artist="A", title="B")],
        )
        with self.assertRaises(ValidationError):
            playlist.title = "Other"  # type: ignore[misc]


class TrackSeedHappyPathTests(unittest.TestCase):
    def test_title_only_seed_is_valid(self) -> None:
        seed = TrackSeed(title="Creep")
        self.assertEqual(seed.title, "Creep")
        self.assertIsNone(seed.artist)

    def test_artist_and_title_seed_is_valid(self) -> None:
        seed = TrackSeed(artist="Radiohead", title="Creep")
        self.assertEqual(seed.artist, "Radiohead")
        self.assertEqual(seed.title, "Creep")


class TrackSeedInvalidInputTests(unittest.TestCase):
    def test_missing_title_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackSeed(artist="Radiohead")  # type: ignore[call-arg]

    def test_wrong_title_type_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackSeed(title=123)  # type: ignore[arg-type]

    def test_frozen_instance_rejects_mutation(self) -> None:
        seed = TrackSeed(title="Creep")
        with self.assertRaises(ValidationError):
            seed.title = "Other"  # type: ignore[misc]


class DiscoveryPlanHappyPathTests(unittest.TestCase):
    def test_stores_plan_fields(self) -> None:
        plan = DiscoveryPlan(
            artists=["Radiohead"],
            tracks=[TrackSeed(artist="Radiohead", title="Creep")],
            genres_and_styles=["alt rock"],
            other_keywords=["gloomy"],
            search_queries=["Radiohead Creep"],
        )
        self.assertEqual(plan.artists, ["Radiohead"])
        self.assertEqual(plan.tracks[0].title, "Creep")
        self.assertEqual(plan.search_queries, ["Radiohead Creep"])

    def test_model_validate_json_round_trip(self) -> None:
        original = DiscoveryPlan(
            artists=[],
            tracks=[TrackSeed(title="Untitled")],
            genres_and_styles=["jazz"],
            other_keywords=["rainy"],
            search_queries=["jazz rainy"],
        )
        restored = DiscoveryPlan.model_validate_json(original.model_dump_json())
        self.assertEqual(restored, original)


class DiscoveryPlanInvalidInputTests(unittest.TestCase):
    def test_missing_search_queries_raises(self) -> None:
        with self.assertRaises(ValidationError):
            DiscoveryPlan.model_validate(
                {
                    "artists": [],
                    "tracks": [],
                    "genres_and_styles": [],
                    "other_keywords": [],
                }
            )

    def test_string_tracks_are_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            DiscoveryPlan.model_validate(
                {
                    "artists": ["Radiohead"],
                    "tracks": ["Creep"],
                    "genres_and_styles": [],
                    "other_keywords": [],
                    "search_queries": [],
                }
            )

    def test_wrong_field_type_raises(self) -> None:
        with self.assertRaises(ValidationError):
            DiscoveryPlan.model_validate(
                {
                    "artists": "Radiohead",
                    "tracks": [],
                    "genres_and_styles": [],
                    "other_keywords": [],
                    "search_queries": [],
                }
            )

    def test_invalid_json_raises(self) -> None:
        with self.assertRaises(Exception):
            DiscoveryPlan.model_validate_json("{bad")

    def test_frozen_instance_rejects_mutation(self) -> None:
        plan = DiscoveryPlan(
            artists=[],
            tracks=[],
            genres_and_styles=["jazz"],
            other_keywords=[],
            search_queries=["jazz"],
        )
        with self.assertRaises(ValidationError):
            plan.search_queries = ["other"]  # type: ignore[misc]


class TrackCandidateHappyPathTests(unittest.TestCase):
    def test_stores_candidate_fields(self) -> None:
        candidate = TrackCandidate(
            track_id="1",
            artist="Radiohead",
            title="Creep",
            album="Pablo Honey",
            duration=238,
            metadata="explicit=false",
        )
        self.assertEqual(candidate.track_id, "1")
        self.assertEqual(candidate.artist, "Radiohead")
        self.assertEqual(candidate.duration, 238)

    def test_optional_album_and_metadata_default_to_none(self) -> None:
        candidate = TrackCandidate(
            track_id="1",
            artist="A",
            title="B",
            duration=120,
        )
        self.assertIsNone(candidate.album)
        self.assertIsNone(candidate.metadata)

    def test_equal_candidates_compare_equal(self) -> None:
        left = TrackCandidate(
            track_id="1",
            artist="A",
            title="B",
            album="C",
            duration=1,
            metadata="",
        )
        right = TrackCandidate(
            track_id="1",
            artist="A",
            title="B",
            album="C",
            duration=1,
            metadata="",
        )
        self.assertEqual(left, right)


class TrackCandidateInvalidInputTests(unittest.TestCase):
    def test_missing_track_id_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackCandidate(
                artist="A",
                title="B",
                album="C",
                duration=1,
                metadata="",
            )  # type: ignore[call-arg]

    def test_missing_artist_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackCandidate.model_validate(
                {
                    "track_id": "1",
                    "title": "B",
                    "album": "C",
                    "duration": 1,
                    "metadata": "",
                }
            )

    def test_non_integer_duration_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackCandidate.model_validate(
                {
                    "track_id": "1",
                    "artist": "A",
                    "title": "B",
                    "duration": "not-an-int",
                }
            )

    def test_incomplete_payload_raises(self) -> None:
        with self.assertRaises(ValidationError):
            TrackCandidate.model_validate({"track_id": "1"})

    def test_frozen_instance_rejects_mutation(self) -> None:
        candidate = TrackCandidate(
            track_id="1",
            artist="A",
            title="B",
            album="C",
            duration=1,
            metadata="",
        )
        with self.assertRaises(ValidationError):
            candidate.artist = "Other"  # type: ignore[misc]


if __name__ == "__main__":
    unittest.main()
