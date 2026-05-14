"""Tests for prompts.builder module."""

import pytest

from prompts.builder import build_prompt, build_system_prompt


class TestBuildSystemPrompt:
    """Tests for build_system_prompt."""

    def test_includes_platform_name(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """The prompt names the target platform."""
        from config import Platform

        platform = Platform(
            id="gitlab_ci",
            name="GitLab CI/CD",
            file_extension="yml",
            default_filename=".gitlab-ci.yml",
            description="GitLab CI/CD",
            format_hint="YAML with stages",
        )
        system = build_system_prompt(platform)
        assert "GitLab CI/CD" in system
        assert "YAML with stages" in system

    def test_rules_present(self) -> None:
        """The system prompt includes expected rules."""
        from config import Platform

        platform = Platform(
            id="jenkins",
            name="Jenkins",
            file_extension="groovy",
            default_filename="Jenkinsfile",
            description="Jenkins pipeline",
            format_hint="Groovy",
        )
        system = build_system_prompt(platform)
        assert "Output ONLY the configuration content" in system
        assert "production-ready" in system


class TestBuildPrompt:
    """Tests for build_prompt."""

    def test_returns_system_and_prompt(self) -> None:
        """build_prompt returns a tuple of system prompt and user prompt."""
        from config import Platform

        platform = Platform(
            id="circleci",
            name="CircleCI",
            file_extension="yml",
            default_filename=".circleci/config.yml",
            description="CircleCI",
            format_hint="YAML",
        )
        system, prompt = build_prompt(platform, "do something")
        assert "CircleCI" in system
        assert "do something" in prompt
        assert ".circleci/config.yml" in prompt

    def test_includes_extras(self) -> None:
        """build_prompt appends extra context when provided."""
        from config import Platform

        platform = Platform(
            id="azure_devops",
            name="Azure DevOps",
            file_extension="yml",
            default_filename="azure-pipelines.yml",
            description="Azure",
            format_hint="YAML",
        )
        system, prompt = build_prompt(platform, "deploy", extras="use ubuntu-latest")
        assert "Additional context" in prompt
        assert "use ubuntu-latest" in prompt

    def test_extras_omitted_when_empty(self) -> None:
        """build_prompt does not include the extras section when extras is empty."""
        from config import Platform

        platform = Platform(
            id="aws_codepipeline",
            name="AWS CodePipeline",
            file_extension="json",
            default_filename="pipeline.json",
            description="AWS",
            format_hint="JSON",
        )
        system, prompt = build_prompt(platform, "run tests", extras="")
        assert "Additional context" not in prompt
