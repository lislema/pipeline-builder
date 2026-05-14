"""Tests for validators.syntax_checker module."""


import pytest

from validators.syntax_checker import _strip_markdown_fences, validate_content


class TestStripMarkdownFences:
    """Tests for _strip_markdown_fences."""

    def test_strips_opening_fence(self) -> None:
        """Removes a leading markdown fence line."""
        text = "```yaml\ncontent\n"
        assert _strip_markdown_fences(text) == "content"

    def test_strips_closing_fence(self) -> None:
        """Removes a trailing markdown fence line."""
        text = "content\n```"
        assert _strip_markdown_fences(text) == "content"

    def test_strips_both_fences(self) -> None:
        """Removes both leading and trailing fence lines."""
        text = "```yaml\ncontent\n```"
        assert _strip_markdown_fences(text) == "content"

    def test_no_fences(self) -> None:
        """Returns original text when no fences are present."""
        text = "content"
        assert _strip_markdown_fences(text) == "content"

    def test_empty_string(self) -> None:
        """Handles empty strings gracefully."""
        assert _strip_markdown_fences("") == ""


class TestValidateContent:
    """Tests for validate_content."""

    def test_empty_content(self) -> None:
        """Empty content after stripping fences is invalid."""
        result: tuple[bool, str] = validate_content("```\n```", "yml")
        assert result == (False, "Content is empty after stripping markdown fences.")

    def test_valid_yaml(self) -> None:
        """Well-formed YAML is accepted."""
        result = validate_content("key: value\n", "yml")
        assert result[0] is True
        assert "Valid YAML" in result[1]

    def test_invalid_yaml(self) -> None:
        """Malformed YAML reports an error."""
        result = validate_content("key: [unclosed", "yaml")
        assert result[0] is False
        assert "YAML Error" in result[1]

    def test_valid_json(self) -> None:
        """Well-formed JSON is accepted."""
        result = validate_content('{"a": 1}', "json")
        assert result[0] is True
        assert "Valid JSON" in result[1]

    def test_invalid_json(self) -> None:
        """Malformed JSON reports an error."""
        result = validate_content('{"a":}', "json")
        assert result[0] is False
        assert "JSON Error" in result[1]

    def test_unknown_extension(self) -> None:
        """Unknown file extensions fall back to a no-op validator."""
        result = validate_content("any content", "txt")
        assert result[0] is True
        assert "No validator available" in result[1]

    def test_yaml_skipped_when_not_installed(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """YAML validation is skipped when PyYAML is unavailable."""
        import validators.syntax_checker as sc

        monkeypatch.setattr(sc, "HAS_YAML", False)
        result = validate_content("key: value", "yml")
        assert result[0] is True
        assert "skipped" in result[1]
