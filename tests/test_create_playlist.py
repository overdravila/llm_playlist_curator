"""Unit tests for the create_playlist CLI orchestration helpers."""

import unittest
from io import StringIO
from unittest.mock import AsyncMock, MagicMock, patch

from deezer_playlist_generator.create_playlist import async_main, main
from deezer_playlist_generator.curated_playlist import CuratedPlaylist
from deezer_playlist_generator.models import PlaylistPreferences, TrackRequest


def _preferences() -> PlaylistPreferences:
    return PlaylistPreferences(
        keywords=["90s"],
        track_count=1,
        prefer_obscure=False,
        create_on_deezer=False,
    )


def _curated() -> CuratedPlaylist:
    return CuratedPlaylist(
        title="Demo",
        description="Demo playlist",
        tracks=[TrackRequest("Radiohead", "Creep")],
    )


class CreatePlaylistHappyPathTests(unittest.IsolatedAsyncioTestCase):
    async def test_async_main_wires_dependencies(self) -> None:
        preferences = _preferences()
        curated = _curated()
        mock_client = MagicMock()
        mock_creator = MagicMock()
        mock_creator.run = AsyncMock()

        client_cm = MagicMock()
        client_cm.__aenter__ = AsyncMock(return_value=mock_client)
        client_cm.__aexit__ = AsyncMock(return_value=None)

        with (
            patch(
                "deezer_playlist_generator.create_playlist.ProgramIntake"
            ) as intake_cls,
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCurator"
            ) as curator_cls,
            patch(
                "deezer_playlist_generator.create_playlist.DeezerMcpClient.connect",
                return_value=client_cm,
            ),
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCreator",
                return_value=mock_creator,
            ) as creator_cls,
            patch("sys.stdout", new_callable=StringIO),
        ):
            intake_cls.return_value.collect.return_value = preferences
            curator_cls.return_value.curate.return_value = curated
            await async_main()

        curator_cls.assert_called_once_with(preferences)
        creator_cls.assert_called_once_with(mock_client, preferences, curated)
        mock_creator.run.assert_awaited_once()

    def test_main_runs_async_main(self) -> None:
        with patch(
            "deezer_playlist_generator.create_playlist.asyncio.run"
        ) as run_mock:
            main()
        run_mock.assert_called_once()
        # asyncio.run is mocked, so close the coroutine argument explicitly.
        run_mock.call_args.args[0].close()


class CreatePlaylistInvalidInputTests(unittest.IsolatedAsyncioTestCase):
    async def test_intake_failure_stops_before_curation(self) -> None:
        with (
            patch(
                "deezer_playlist_generator.create_playlist.ProgramIntake"
            ) as intake_cls,
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCurator"
            ) as curator_cls,
        ):
            intake_cls.return_value.collect.side_effect = ValueError("bad intake")
            with self.assertRaisesRegex(ValueError, "bad intake"):
                await async_main()
            curator_cls.assert_not_called()
            intake_cls.return_value.collect.assert_called_once()

    async def test_curator_failure_stops_before_deezer_connect(self) -> None:
        with (
            patch(
                "deezer_playlist_generator.create_playlist.ProgramIntake"
            ) as intake_cls,
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCurator"
            ) as curator_cls,
            patch(
                "deezer_playlist_generator.create_playlist.DeezerMcpClient.connect"
            ) as connect_mock,
        ):
            intake_cls.return_value.collect.return_value = _preferences()
            curator_cls.return_value.curate.side_effect = ValueError("bad curation")
            with self.assertRaisesRegex(ValueError, "bad curation"):
                await async_main()
            connect_mock.assert_not_called()

    async def test_playlist_creator_failure_propagates(self) -> None:
        mock_client = MagicMock()
        mock_creator = MagicMock()
        mock_creator.run = AsyncMock(side_effect=RuntimeError("create failed"))
        client_cm = MagicMock()
        client_cm.__aenter__ = AsyncMock(return_value=mock_client)
        client_cm.__aexit__ = AsyncMock(return_value=None)

        with (
            patch(
                "deezer_playlist_generator.create_playlist.ProgramIntake"
            ) as intake_cls,
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCurator"
            ) as curator_cls,
            patch(
                "deezer_playlist_generator.create_playlist.DeezerMcpClient.connect",
                return_value=client_cm,
            ),
            patch(
                "deezer_playlist_generator.create_playlist.PlaylistCreator",
                return_value=mock_creator,
            ),
            patch("sys.stdout", new_callable=StringIO),
        ):
            intake_cls.return_value.collect.return_value = _preferences()
            curator_cls.return_value.curate.return_value = _curated()
            with self.assertRaisesRegex(RuntimeError, "create failed"):
                await async_main()


if __name__ == "__main__":
    unittest.main()
