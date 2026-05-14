"""Tests for llm_client module."""

import json
from collections.abc import Generator
from unittest.mock import MagicMock, patch

import requests

from llm_client import OllamaClient


class TestOllamaClient:
    """Tests for OllamaClient HTTP interactions."""

    def test_init_strips_trailing_slash(self) -> None:
        """Trailing slash is removed from the base URL."""
        client = OllamaClient("http://localhost:11434/")
        assert client.base_url == "http://localhost:11434"

    def test_health_success(self) -> None:
        """health returns True when the root endpoint responds with 200."""
        client = OllamaClient()
        with patch("llm_client.requests.get") as mock_get:
            mock_get.return_value.status_code = 200
            assert client.health() is True

    def test_health_failure(self) -> None:
        """health returns False on non-200 status."""
        client = OllamaClient()
        with patch("llm_client.requests.get") as mock_get:
            mock_get.return_value.status_code = 500
            assert client.health() is False

    def test_health_exception(self) -> None:
        """health returns False when the request raises an exception."""
        client = OllamaClient()
        with patch("llm_client.requests.get", side_effect=requests.ConnectionError):
            assert client.health() is False

    def test_list_models_success(self) -> None:
        """list_models extracts model names from the API response."""
        client = OllamaClient()
        with patch("llm_client.requests.get") as mock_get:
            mock_get.return_value.status_code = 200
            mock_get.return_value.json.return_value = {
                "models": [{"name": "model-a"}, {"name": "model-b"}]
            }
            models = client.list_models()
            assert models == ["model-a", "model-b"]

    def test_list_models_empty_response(self) -> None:
        """list_models returns an empty list when no models are present."""
        client = OllamaClient()
        with patch("llm_client.requests.get") as mock_get:
            mock_get.return_value.status_code = 200
            mock_get.return_value.json.return_value = {}
            models = client.list_models()
            assert models == []

    def test_list_models_exception(self) -> None:
        """list_models returns an empty list when the request fails."""
        client = OllamaClient()
        with patch("llm_client.requests.get", side_effect=requests.Timeout):
            models = client.list_models()
            assert models == []

    def test_generate_yields_tokens(self) -> None:
        """generate yields response tokens from the stream."""
        client = OllamaClient()

        def mock_iter_lines() -> Generator[bytes, None, None]:
            yield json.dumps({"response": "Hello", "done": False}).encode()
            yield json.dumps({"response": " world", "done": False}).encode()
            yield json.dumps({"response": "", "done": True}).encode()

        mock_resp = MagicMock()
        mock_resp.iter_lines.return_value = mock_iter_lines()
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("llm_client.requests.post", return_value=mock_resp):
            tokens = list(client.generate("prompt", "model"))
            assert tokens == ["Hello", " world"]

    def test_generate_skips_empty_lines(self) -> None:
        """generate skips empty lines from the stream."""
        client = OllamaClient()

        def mock_iter_lines() -> Generator[bytes, None, None]:
            yield b""
            yield json.dumps({"response": "ok", "done": False}).encode()
            yield json.dumps({"response": "", "done": True}).encode()

        mock_resp = MagicMock()
        mock_resp.iter_lines.return_value = mock_iter_lines()
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("llm_client.requests.post", return_value=mock_resp):
            tokens = list(client.generate("prompt", "model"))
            assert tokens == ["ok"]

    def test_generate_skips_invalid_json(self) -> None:
        """generate skips lines that are not valid JSON."""
        client = OllamaClient()

        def mock_iter_lines() -> Generator[bytes, None, None]:
            yield b"not json"
            yield json.dumps({"response": "ok", "done": False}).encode()
            yield json.dumps({"response": "", "done": True}).encode()

        mock_resp = MagicMock()
        mock_resp.iter_lines.return_value = mock_iter_lines()
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("llm_client.requests.post", return_value=mock_resp):
            tokens = list(client.generate("prompt", "model"))
            assert tokens == ["ok"]

    def test_generate_uses_system_prompt(self) -> None:
        """generate includes system prompt in the payload when provided."""
        client = OllamaClient()

        mock_resp = MagicMock()
        mock_resp.iter_lines.return_value = iter([])
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("llm_client.requests.post", return_value=mock_resp) as mock_post:
            list(client.generate("prompt", "model", system="sys"))
            call_kwargs = mock_post.call_args.kwargs
            assert call_kwargs["json"]["system"] == "sys"

    def test_generate_no_system_prompt(self) -> None:
        """generate omits system key when no system prompt is provided."""
        client = OllamaClient()

        mock_resp = MagicMock()
        mock_resp.iter_lines.return_value = iter([])
        mock_resp.__enter__ = MagicMock(return_value=mock_resp)
        mock_resp.__exit__ = MagicMock(return_value=False)

        with patch("llm_client.requests.post", return_value=mock_resp) as mock_post:
            list(client.generate("prompt", "model"))
            call_kwargs = mock_post.call_args.kwargs
            assert "system" not in call_kwargs["json"]
