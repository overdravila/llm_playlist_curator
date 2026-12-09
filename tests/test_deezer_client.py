"""Unit tests for Deezer MCP client helpers and methods."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from deezer_playlist_generator.deezer_client import (
    DeezerMcpClient,
    extract_payload,
    find_project_root,
)


class FindProjectRootHappyPathTests(unittest.TestCase):
    def test_finds_root_from_nested_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n")
            nested = root / "src" / "pkg"
            nested.mkdir(parents=True)

            self.assertEqual(find_project_root(nested), root.resolve())

    def test_finds_root_when_start_is_a_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pyproject.toml").write_text("[project]\nname='demo'\n")
            file_path = root / "src" / "module.py"
            file_path.parent.mkdir(parents=True)
            file_path.write_text("x = 1\n")

            self.assertEqual(find_project_root(file_path), root.resolve())


class FindProjectRootInvalidInputTests(unittest.TestCase):
    def test_missing_pyproject_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            start = Path(tmp)

            def fake_exists(self: Path) -> bool:
                if self.name == "pyproject.toml":
                    return False
                return True

            with patch.object(Path, "exists", fake_exists):
                with self.assertRaisesRegex(
                    RuntimeError,
                    "Could not locate project root",
                ):
                    find_project_root(start)


class ExtractPayloadHappyPathTests(unittest.TestCase):
    def test_prefers_structured_content(self) -> None:
        result = SimpleNamespace(structuredContent={"ok": True}, content=[])
        self.assertEqual(extract_payload(result), {"ok": True})

    def test_falls_back_to_text_content(self) -> None:
        item = SimpleNamespace(text=json.dumps({"tracks": {"items": []}}))
        result = SimpleNamespace(content=[item])
        self.assertEqual(extract_payload(result), {"tracks": {"items": []}})


class ExtractPayloadInvalidInputTests(unittest.TestCase):
    def test_missing_content_raises(self) -> None:
        result = SimpleNamespace(content=[])
        with self.assertRaisesRegex(RuntimeError, "Could not read the Deezer response"):
            extract_payload(result)

    def test_non_json_text_raises(self) -> None:
        item = SimpleNamespace(text="not-json")
        result = SimpleNamespace(content=[item])
        with self.assertRaises(json.JSONDecodeError):
            extract_payload(result)

    def test_content_without_text_raises(self) -> None:
        result = SimpleNamespace(content=[SimpleNamespace(data=b"x")])
        with self.assertRaisesRegex(RuntimeError, "Could not read the Deezer response"):
            extract_payload(result)


class DeezerMcpClientHappyPathTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_tracks_returns_items(self) -> None:
        session = MagicMock()
        session.call_tool = AsyncMock(
            return_value=SimpleNamespace(
                is_error=False,
                structuredContent={"tracks": {"items": [{"id": "1"}]}},
            )
        )
        client = DeezerMcpClient(session)

        items = await client.search_tracks("Radiohead Creep", limit=5)

        self.assertEqual(items, [{"id": "1"}])
        session.call_tool.assert_awaited_once_with(
            "search",
            {"query": "Radiohead Creep", "kind": "track", "limit": 5},
        )

    async def test_create_playlist_returns_payload(self) -> None:
        session = MagicMock()
        session.call_tool = AsyncMock(
            return_value=SimpleNamespace(
                is_error=False,
                structuredContent={"id": "playlist-1"},
            )
        )
        client = DeezerMcpClient(session)

        payload = await client.create_playlist(
            title="Mix",
            description="Desc",
            track_ids=["1", "2"],
        )

        self.assertEqual(payload, {"id": "playlist-1"})


class DeezerMcpClientInvalidInputTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_error_raises(self) -> None:
        session = MagicMock()
        session.call_tool = AsyncMock(
            return_value=SimpleNamespace(is_error=True, content=[])
        )
        client = DeezerMcpClient(session)

        with self.assertRaisesRegex(RuntimeError, "Deezer search failed"):
            await client.search_tracks("bad query")

    async def test_create_playlist_error_raises(self) -> None:
        session = MagicMock()
        session.call_tool = AsyncMock(
            return_value=SimpleNamespace(is_error=True, content=[])
        )
        client = DeezerMcpClient(session)

        with self.assertRaisesRegex(RuntimeError, "playlist creation failed"):
            await client.create_playlist(
                title="Mix",
                description="Desc",
                track_ids=["1"],
            )

    async def test_search_missing_items_defaults_to_empty_list(self) -> None:
        session = MagicMock()
        session.call_tool = AsyncMock(
            return_value=SimpleNamespace(
                is_error=False,
                structuredContent={"tracks": {}},
            )
        )
        client = DeezerMcpClient(session)

        self.assertEqual(await client.search_tracks("query"), [])


if __name__ == "__main__":
    unittest.main()
