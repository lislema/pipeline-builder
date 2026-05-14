"""Tests for generators.pipeline_generator module."""

from unittest.mock import patch

import pytest

from generators.pipeline_generator import generate_pipeline


class TestGeneratePipeline:
    """Tests for generate_pipeline."""

    def test_unknown_platform_raises(self) -> None:
        """A missing platform ID triggers a ValueError."""
        with pytest.raises(ValueError, match="Unknown platform: missing"):
            list(generate_pipeline("missing", "request", "model", "http://localhost:11434"))

    def test_yields_tokens(self) -> None:
        """Tokens from the LLM client are yielded to the caller."""
        with patch("generators.pipeline_generator.OllamaClient") as mock_client_cls:
            instance = mock_client_cls.return_value
            instance.generate.return_value = iter(["token1", "token2"])
            tokens = list(
                generate_pipeline(
                    "github_actions",
                    "build and test",
                    "model",
                    "http://localhost:11434",
                )
            )
            assert tokens == ["token1", "token2"]

    def test_build_prompt_called(self) -> None:
        """The prompt builder receives the correct platform object."""
        with patch("generators.pipeline_generator.build_prompt") as mock_build, patch(
            "generators.pipeline_generator.OllamaClient"
        ) as mock_client_cls:
            mock_build.return_value = ("system", "prompt")
            mock_client_cls.return_value.generate.return_value = iter([])
            list(
                generate_pipeline(
                    "gitlab_ci",
                    "deploy",
                    "model",
                    "http://localhost:11434",
                )
            )
            args, _ = mock_build.call_args
            assert args[0].id == "gitlab_ci"
            assert args[1] == "deploy"
