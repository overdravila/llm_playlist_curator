"""Unit tests for PlaylistCurator with a mocked OllamaClient."""

import unittest
from unittest.mock import MagicMock, patch

from deezer_playlist_generator.models import (
    CuratedPlaylist,
    PlaylistPreferences,
    TrackRequest,
)
from deezer_playlist_generator.playlist_curator import PlaylistCurator


def _preferences(**overrides: object) -> PlaylistPreferences:
    values = {
        "keywords": ["90s", "alt rock"],
        "track_count": 2,
        "prefer_obscure": False,
        "create_on_deezer": False,
    }
    values.update(overrides)
    return PlaylistPreferences(**values)  # type: ignore[arg-type]


def _playlist_json(track_count: int = 2) -> str:
    tracks = [
        {"artist": f"Artist {index}", "title": f"Song {index}"}
        for index in range(1, track_count + 1)
    ]
    return CuratedPlaylist(
        title="Test Mix",
        description="A test playlist",
        tracks=[TrackRequest(**track) for track in tracks],
    ).model_dump_json()


class PlaylistCuratorHappyPathTests(unittest.TestCase):
    def test_curate_returns_validated_playlist(self) -> None:
        response = MagicMock()
        response.message.content = _playlist_json(2)
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            curated = PlaylistCurator(_preferences()).curate()

        self.assertEqual(curated.title, "Test Mix")
        self.assertEqual(len(curated.tracks), 2)
        mock_client.generate_response.assert_called_once()
        args, kwargs = mock_client.generate_response.call_args
        self.assertEqual(args[1], CuratedPlaylist)
        self.assertEqual(kwargs.get("temperature"), 0.5)

    def test_prompt_includes_keywords_track_count_and_title_instructions(self) -> None:
        response = MagicMock()
        response.message.content = _playlist_json(3)
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response
        preferences = _preferences(
            keywords=["rainy", "indie folk", "1994"],
            track_count=3,
        )

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            PlaylistCurator(preferences).curate()

        prompt = mock_client.generate_response.call_args.args[0]
        self.assertIn(str(preferences.keywords), prompt)
        self.assertIn(str(preferences.track_count), prompt)
        self.assertIn("Generate a title and description", prompt)
        self.assertIn("Return EXACTLY 3 tracks", prompt)

    def test_obscure_preference_is_included_in_prompt(self) -> None:
        response = MagicMock()
        response.message.content = _playlist_json(2)
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            PlaylistCurator(_preferences(prefer_obscure=True)).curate()

        prompt = mock_client.generate_response.call_args.args[0]
        self.assertIn("obscure", prompt.lower())


class PlaylistCuratorInvalidInputTests(unittest.TestCase):
    def test_empty_ollama_response_raises(self) -> None:
        response = MagicMock()
        response.message.content = ""
        response.message.role = "assistant"
        response.done_reason = "length"
        response.done = True
        response.model = "test-model"
        response.eval_count = 0
        response.prompt_eval_count = 12
        response.total_duration = 1234
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaises(ValueError) as ctx:
                PlaylistCurator(_preferences()).curate()

        message = str(ctx.exception)
        self.assertIn("No response content from Ollama", message)
        self.assertIn("done_reason='length'", message)
        self.assertIn("done=True", message)
        self.assertIn("model='test-model'", message)
        self.assertIn("eval_count=0", message)
        self.assertIn("prompt_eval_count=12", message)
        self.assertIn("total_duration=1234", message)
        self.assertIn("message_role='assistant'", message)
        self.assertIn("content=''", message)

    def test_unexpected_track_count_raises(self) -> None:
        response = MagicMock()
        response.message.content = _playlist_json(1)
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaisesRegex(ValueError, "unexpected number of tracks"):
                PlaylistCurator(_preferences(track_count=2)).curate()

    def test_invalid_json_payload_raises(self) -> None:
        response = MagicMock()
        response.message.content = "{not-valid-json"
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.playlist_curator.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaises(Exception):
                PlaylistCurator(_preferences()).curate()


if __name__ == "__main__":
    unittest.main()
