"""Unit tests for TrackResolver with a mocked Deezer client."""

import unittest
from io import StringIO
from unittest.mock import AsyncMock, MagicMock, patch

from deezer_playlist_generator.models import TrackRequest
from deezer_playlist_generator.track_resolver import TrackResolver


class TrackResolverHappyPathTests(unittest.IsolatedAsyncioTestCase):
    async def test_returns_top_ranked_primary_match(self) -> None:
        client = MagicMock()
        client.search_tracks = AsyncMock(
            return_value=[
                {"id": "10", "artist": "Radiohead", "title": "Creep"},
            ]
        )
        resolver = TrackResolver(client)

        result = await resolver.resolve(TrackRequest(artist="Radiohead", title="Creep"))

        self.assertEqual(result["id"], "10")
        client.search_tracks.assert_awaited_once_with("Radiohead Creep")

    async def test_uses_fallback_queries_when_primary_fails(self) -> None:
        client = MagicMock()
        client.search_tracks = AsyncMock(
            side_effect=[
                [{"id": "1", "artist": "Wrong Artist", "title": "Wrong Title"}],
                [
                    {
                        "id": "42",
                        "artist": "Lisa Loeb & Nine Stories",
                        "title": "Stay (I Missed You)",
                    }
                ],
                [],
            ]
        )
        resolver = TrackResolver(client)

        with (
            patch(
                "deezer_playlist_generator.track_resolver.get_fallback_queries",
                return_value=["Stay (I Missed You)", "Lisa Loeb & Nine Stories Stay"],
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            result = await resolver.resolve(TrackRequest(artist="Lisa Loeb", title="Stay"))

        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result["id"], "42")
        self.assertGreaterEqual(client.search_tracks.await_count, 2)


class TrackResolverInvalidInputTests(unittest.IsolatedAsyncioTestCase):
    async def test_returns_none_when_no_candidates_match(self) -> None:
        client = MagicMock()
        client.search_tracks = AsyncMock(return_value=[])
        resolver = TrackResolver(client)

        with (
            patch(
                "deezer_playlist_generator.track_resolver.get_fallback_queries",
                return_value=["fallback query"],
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            result = await resolver.resolve(TrackRequest(artist="Nobody", title="Nowhere"))

        self.assertIsNone(result)

    async def test_returns_none_for_low_confidence_candidates(self) -> None:
        client = MagicMock()
        client.search_tracks = AsyncMock(
            return_value=[
                {"id": "5", "artist": "Unrelated", "title": "Noise"},
            ]
        )
        resolver = TrackResolver(client)

        with (
            patch(
                "deezer_playlist_generator.track_resolver.get_fallback_queries",
                return_value=[],
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            result = await resolver.resolve(TrackRequest(artist="Radiohead", title="Creep"))

        self.assertIsNone(result)

    async def test_propagates_search_errors(self) -> None:
        client = MagicMock()
        client.search_tracks = AsyncMock(side_effect=RuntimeError("search failed"))
        resolver = TrackResolver(client)

        with self.assertRaises(RuntimeError):
            await resolver.resolve(TrackRequest(artist="Radiohead", title="Creep"))


if __name__ == "__main__":
    unittest.main()
