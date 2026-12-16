"""Unit tests for PlaylistCreator orchestration with mocked dependencies."""

import unittest
from io import StringIO
from unittest.mock import AsyncMock, MagicMock, patch

from deezer_playlist_generator.models import (
    CuratedPlaylist,
    PlaylistPreferences,
    TrackRequest,
)
from deezer_playlist_generator.playlist_creator import PlaylistCreator


def _preferences(**overrides: object) -> PlaylistPreferences:
    values = {
        "keywords": ["90s"],
        "track_count": 2,
        "prefer_obscure": False,
        "create_on_deezer": False,
    }
    values.update(overrides)
    return PlaylistPreferences(**values)  # type: ignore[arg-type]


def _curated() -> CuratedPlaylist:
    return CuratedPlaylist(
        title="Evening Mix",
        description="Chill tracks",
        tracks=[
            TrackRequest(artist="Radiohead", title="Creep"),
            TrackRequest(artist="Nirvana", title="Lithium"),
        ],
    )


def _match(track_id: str, artist: str, title: str, duration: int = 180) -> dict:
    return {
        "id": track_id,
        "artist": artist,
        "title": title,
        "duration": duration,
    }


class PlaylistCreatorHappyPathTests(unittest.IsolatedAsyncioTestCase):
    async def test_dumps_json_when_create_on_deezer_is_false(self) -> None:
        client = MagicMock()
        creator = PlaylistCreator(client, _preferences(), _curated())
        matches = [
            _match("1", "Radiohead", "Creep"),
            _match("2", "Nirvana", "Lithium"),
        ]

        with (
            patch.object(creator, "_resolve_all", AsyncMock(return_value=(matches, []))),
            patch("sys.stdout", new_callable=StringIO) as stdout,
        ):
            await creator.run()

        output = stdout.getvalue()
        self.assertIn("Playlist JSON", output)
        self.assertIn('"title": "Evening Mix"', output)
        client.create_playlist.assert_not_called()

    async def test_creates_playlist_after_confirmation(self) -> None:
        client = MagicMock()
        client.create_playlist = AsyncMock(return_value={"id": "pl-1"})
        creator = PlaylistCreator(
            client,
            _preferences(create_on_deezer=True),
            _curated(),
        )
        matches = [
            _match("1", "Radiohead", "Creep"),
            _match("2", "Nirvana", "Lithium"),
        ]

        with (
            patch.object(creator, "_resolve_all", AsyncMock(return_value=(matches, []))),
            patch("builtins.input", return_value="y"),
            patch("sys.stdout", new_callable=StringIO),
        ):
            await creator.run()

        client.create_playlist.assert_awaited_once()
        kwargs = client.create_playlist.await_args.kwargs
        self.assertEqual(kwargs["title"], "Evening Mix")
        self.assertEqual(kwargs["track_ids"], ["1", "2"])
        self.assertTrue(kwargs["private"])


class PlaylistCreatorInvalidInputTests(unittest.IsolatedAsyncioTestCase):
    async def test_unresolved_tracks_abort_creation(self) -> None:
        client = MagicMock()
        client.create_playlist = AsyncMock()
        creator = PlaylistCreator(
            client,
            _preferences(create_on_deezer=True),
            _curated(),
        )
        unresolved = [TrackRequest(artist="Missing", title="Song")]

        with (
            patch.object(
                creator,
                "_resolve_all",
                AsyncMock(return_value=([], unresolved)),
            ),
            patch("sys.stdout", new_callable=StringIO) as stdout,
        ):
            await creator.run()

        self.assertIn("No playlist created", stdout.getvalue())
        client.create_playlist.assert_not_called()

    async def test_declined_confirmation_cancels_creation(self) -> None:
        client = MagicMock()
        client.create_playlist = AsyncMock()
        creator = PlaylistCreator(
            client,
            _preferences(create_on_deezer=True),
            _curated(),
        )
        matches = [_match("1", "Radiohead", "Creep"), _match("2", "Nirvana", "Lithium")]

        with (
            patch.object(creator, "_resolve_all", AsyncMock(return_value=(matches, []))),
            patch("builtins.input", return_value="n"),
            patch("sys.stdout", new_callable=StringIO) as stdout,
        ):
            await creator.run()

        self.assertIn("Cancelled", stdout.getvalue())
        client.create_playlist.assert_not_called()

    async def test_resolve_all_marks_duplicates_as_unresolved(self) -> None:
        client = MagicMock()
        creator = PlaylistCreator(client, _preferences(), _curated())
        duplicate = _match("1", "Radiohead", "Creep")

        with (
            patch.object(
                creator._resolver,
                "resolve",
                AsyncMock(side_effect=[duplicate, duplicate]),
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            matches, unresolved = await creator._resolve_all()

        self.assertEqual(len(matches), 1)
        self.assertEqual(len(unresolved), 1)
        self.assertEqual(unresolved[0].title, "Lithium")

    async def test_resolve_all_treats_search_errors_as_unresolved(self) -> None:
        client = MagicMock()
        creator = PlaylistCreator(client, _preferences(), _curated())

        with (
            patch.object(
                creator._resolver,
                "resolve",
                AsyncMock(side_effect=RuntimeError("boom")),
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            matches, unresolved = await creator._resolve_all()

        self.assertEqual(matches, [])
        self.assertEqual(len(unresolved), 2)


class PlaylistCreatorPreviewTests(unittest.TestCase):
    def test_print_preview_includes_duration(self) -> None:
        matches = [
            _match("1", "A", "One", duration=125),
            _match("2", "B", "Two", duration=65),
        ]
        with patch("sys.stdout", new_callable=StringIO) as stdout:
            PlaylistCreator._print_preview(matches)

        output = stdout.getvalue()
        self.assertIn("Playlist preview", output)
        self.assertIn("0h 3m", output)


if __name__ == "__main__":
    unittest.main()
