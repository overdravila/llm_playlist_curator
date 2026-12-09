"""Unit tests for OllamaClient with mocked chat and environment."""

import unittest
from unittest.mock import MagicMock, patch

from deezer_playlist_generator.ollama_client import OllamaClient


class OllamaClientHappyPathTests(unittest.TestCase):
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_init_reads_model_from_environment(self) -> None:
        client = OllamaClient()
        self.assertEqual(client.ollama_model, "test-model")

    @patch("deezer_playlist_generator.ollama_client.chat")
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_generate_response_returns_chat_result(
        self,
        mock_chat: MagicMock,
    ) -> None:
        expected = MagicMock(name="ChatResponse")
        mock_chat.return_value = expected
        client = OllamaClient()

        result = client.generate_response("Build a playlist")

        self.assertIs(result, expected)
        mock_chat.assert_called_once()
        kwargs = mock_chat.call_args.kwargs
        self.assertEqual(kwargs["model"], "test-model")
        self.assertEqual(
            kwargs["messages"],
            [{"role": "user", "content": "Build a playlist"}],
        )
        self.assertFalse(kwargs["stream"])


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

    @patch("deezer_playlist_generator.ollama_client.chat", side_effect=RuntimeError("down"))
    @patch.dict("os.environ", {"OLLAMA_MODEL": "test-model"}, clear=False)
    def test_chat_failure_is_propagated(self, _mock_chat: MagicMock) -> None:
        client = OllamaClient()
        with self.assertRaisesRegex(RuntimeError, "down"):
            client.generate_response("prompt")


if __name__ == "__main__":
    unittest.main()
