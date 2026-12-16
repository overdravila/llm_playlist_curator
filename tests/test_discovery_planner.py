"""Unit tests for DiscoveryPlanner with a mocked OllamaClient."""

import unittest
from unittest.mock import MagicMock, patch

from deezer_playlist_generator.discovery_planner import DiscoveryPlanner
from deezer_playlist_generator.models import (
    DiscoveryPlan,
    PlaylistPreferences,
    TrackSeed,
)


def _preferences(**overrides: object) -> PlaylistPreferences:
    values = {
        "keywords": ["90s", "alt rock"],
        "track_count": 12,
        "prefer_obscure": False,
        "create_on_deezer": False,
    }
    values.update(overrides)
    return PlaylistPreferences(**values)  # type: ignore[arg-type]


def _plan_json() -> str:
    return DiscoveryPlan(
        artists=["Radiohead"],
        tracks=[
            TrackSeed(artist="Radiohead", title="Creep"),
            TrackSeed(title="Paranoid Android"),
        ],
        genres_and_styles=["alternative rock"],
        other_keywords=["gloomy"],
        search_queries=["Radiohead Creep", "alternative rock 90s"],
    ).model_dump_json()


class DiscoveryPlannerHappyPathTests(unittest.TestCase):
    def test_plan_returns_validated_discovery_plan(self) -> None:
        response = MagicMock()
        response.message.content = _plan_json()
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.discovery_planner.OllamaClient",
            return_value=mock_client,
        ):
            plan = DiscoveryPlanner(_preferences()).plan()

        self.assertEqual(plan.artists, ["Radiohead"])
        self.assertEqual(len(plan.tracks), 2)
        self.assertEqual(plan.tracks[0].title, "Creep")
        self.assertIsNone(plan.tracks[1].artist)
        self.assertEqual(len(plan.search_queries), 2)
        mock_client.generate_response.assert_called_once()
        args, kwargs = mock_client.generate_response.call_args
        self.assertEqual(args[1], DiscoveryPlan)
        self.assertEqual(kwargs.get("temperature"), 0.3)

    def test_prompt_includes_keywords_and_track_count_context(self) -> None:
        response = MagicMock()
        response.message.content = _plan_json()
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response
        preferences = _preferences(
            keywords=["rainy", "indie folk"],
            track_count=20,
            prefer_obscure=True,
        )

        with patch(
            "deezer_playlist_generator.discovery_planner.OllamaClient",
            return_value=mock_client,
        ):
            DiscoveryPlanner(preferences).plan()

        prompt = mock_client.generate_response.call_args.args[0]
        self.assertIn(str(preferences.keywords), prompt)
        self.assertIn(str(preferences.track_count), prompt)
        self.assertIn("obscure", prompt.lower())
        self.assertIn("Do not generate a playlist", prompt)


class DiscoveryPlannerInvalidInputTests(unittest.TestCase):
    def test_empty_ollama_response_raises(self) -> None:
        response = MagicMock()
        response.message.content = ""
        response.message.role = "assistant"
        response.done_reason = "stop"
        response.done = True
        response.model = "test-model"
        response.eval_count = 0
        response.prompt_eval_count = 8
        response.total_duration = 100
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.discovery_planner.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaises(ValueError) as ctx:
                DiscoveryPlanner(_preferences()).plan()

        message = str(ctx.exception)
        self.assertIn("No response content from Ollama", message)
        self.assertIn("done_reason='stop'", message)
        self.assertIn("content=''", message)

    def test_invalid_json_payload_raises(self) -> None:
        response = MagicMock()
        response.message.content = "{not-valid-json"
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.discovery_planner.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaises(Exception):
                DiscoveryPlanner(_preferences()).plan()

    def test_schema_mismatch_raises(self) -> None:
        response = MagicMock()
        response.message.content = '{"artists": []}'
        mock_client = MagicMock()
        mock_client.generate_response.return_value = response

        with patch(
            "deezer_playlist_generator.discovery_planner.OllamaClient",
            return_value=mock_client,
        ):
            with self.assertRaises(Exception):
                DiscoveryPlanner(_preferences()).plan()


if __name__ == "__main__":
    unittest.main()
