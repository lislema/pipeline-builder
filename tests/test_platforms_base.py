"""Tests for platforms.base module."""


from platforms.base import PlatformBase


class TestPlatformBase:
    """Tests for the PlatformBase dataclass."""

    def test_platform_base_creation(self) -> None:
        """PlatformBase stores all fields correctly."""
        platform = PlatformBase(
            id="github_actions",
            name="GitHub Actions",
            file_extension="yml",
            default_filename=".github/workflows/ci.yml",
            description="CI/CD automation",
            format_hint="YAML workflow",
        )
        assert platform.id == "github_actions"
        assert platform.name == "GitHub Actions"
        assert platform.file_extension == "yml"
        assert platform.default_filename == ".github/workflows/ci.yml"
        assert platform.description == "CI/CD automation"
        assert platform.format_hint == "YAML workflow"

    def test_platform_base_equality(self) -> None:
        """Two PlatformBase instances with the same data are equal."""
        p1 = PlatformBase("a", "A", "yml", "a.yml", "desc", "hint")
        p2 = PlatformBase("a", "A", "yml", "a.yml", "desc", "hint")
        assert p1 == p2

    def test_platform_base_inequality(self) -> None:
        """Two PlatformBase instances with different data are not equal."""
        p1 = PlatformBase("a", "A", "yml", "a.yml", "desc", "hint")
        p2 = PlatformBase("b", "B", "json", "b.json", "desc2", "hint2")
        assert p1 != p2
