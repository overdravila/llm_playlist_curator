"""Unit tests for OllamaClient with mocked Client and environment."""

import unittest
from unittest.mock import MagicMock, patch

from deezer_playlist_generator.models import CuratedPlaylist, DiscoveryPlan
from deezer_playlist_generator.ollama_client import OllamaClient


class OllamaClientHappyPathTests(unittest.TestCase):
    @patch("deezer_playlist_generator.ollama_client.Client")
    @patch.dict(
        "os.environ",
        {"OLLAMA_MODEL": "test-model", "OLLAMA_CHAT_HOST": "http://localhost:11434"},
        clear=False,
    )
    def test_init_reads_model_and_host_from_environment(
        self,
        mock_client_cls: MagicMock,
    ) -> None:
        client = OllamaClient()

        self.assertEqual(client.ollama_model, "test-model")
        mock_client_cls.assert_called_once_with(host="http://localhost:11434")
        self.assertIs(client.client, mock_client_cls.return_value)

    @patch("deezer_playlist_generator.ollama_client.Client")
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_generate_response_returns_chat_result(
        self,
        mock_client_cls: MagicMock,
    ) -> None:
        expected = MagicMock(name="ChatResponse")
        mock_client_cls.return_value.chat.return_value = expected
        client = OllamaClient()

        result = client.generate_response("Build a playlist", CuratedPlaylist)

        self.assertIs(result, expected)
        mock_client_cls.return_value.chat.assert_called_once()
        kwargs = mock_client_cls.return_value.chat.call_args.kwargs
        self.assertEqual(kwargs["model"], "test-model")
        self.assertEqual(
            kwargs["messages"],
            [{"role": "user", "content": "Build a playlist"}],
        )
        self.assertEqual(kwargs["format"], CuratedPlaylist.model_json_schema())
        self.assertEqual(kwargs["options"], {"temperature": 0.3})
        self.assertFalse(kwargs["stream"])
        self.assertFalse(kwargs["think"])

    @patch("deezer_playlist_generator.ollama_client.Client")
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_generate_response_accepts_custom_temperature_and_schema(
        self,
        mock_client_cls: MagicMock,
    ) -> None:
        mock_client_cls.return_value.chat.return_value = MagicMock()
        client = OllamaClient()

        client.generate_response("Plan searches", DiscoveryPlan, temperature=0.6)

        kwargs = mock_client_cls.return_value.chat.call_args.kwargs
        self.assertEqual(kwargs["format"], DiscoveryPlan.model_json_schema())
        self.assertEqual(kwargs["options"], {"temperature": 0.6})


class OllamaClientInvalidInputTests(unittest.TestCase):
    @patch.dict("os.environ", {}, clear=True)
    def test_missing_model_env_raises(self) -> None:
        with self.assertRaisesRegex(
            ValueError,
            "OLLAMA_MODEL environment variable is required",
        ):
            OllamaClient()

    @patch.dict("os.environ", {"OLLAMA_MODEL": ""}, clear=False)
    def test_empty_model_env_raises(self) -> None:
        with self.assertRaises(ValueError):
            OllamaClient()

    @patch("deezer_playlist_generator.ollama_client.Client")
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_chat_failure_is_propagated(self, mock_client_cls: MagicMock) -> None:
        mock_client_cls.return_value.chat.side_effect = RuntimeError("down")
        client = OllamaClient()

        with self.assertRaisesRegex(RuntimeError, "down"):
            client.generate_response("prompt", CuratedPlaylist)


if __name__ == "__main__":
    unittest.main()
