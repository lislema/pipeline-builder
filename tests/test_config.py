"""Tests for config module."""


from config import DEFAULT_MODEL, OLLAMA_BASE_URL, PLATFORM_MAP, PLATFORMS, Platform


class TestConfig:
    """Tests for global configuration values."""

    def test_ollama_base_url(self) -> None:
        """Default Ollama URL points to localhost."""
        assert OLLAMA_BASE_URL == "http://localhost:11434"

    def test_default_model(self) -> None:
        """Default model is set to a known value."""
        assert DEFAULT_MODEL == "llama3.2"

    def test_platforms_not_empty(self) -> None:
        """PLATFORMS list contains entries."""
        assert len(PLATFORMS) > 0

    def test_platform_ids_unique(self) -> None:
        """All platform IDs are unique."""
        ids = [p.id for p in PLATFORMS]
        assert len(ids) == len(set(ids))

    def test_platform_map_keys(self) -> None:
        """PLATFORM_MAP keys match platform IDs."""
        for platform in PLATFORMS:
            assert platform.id in PLATFORM_MAP
            assert PLATFORM_MAP[platform.id] is platform

    def test_platform_attributes(self) -> None:
        """Every platform has required attributes populated."""
        for platform in PLATFORMS:
            assert platform.id
            assert platform.name
            assert platform.file_extension
            assert platform.default_filename
            assert platform.description
            assert platform.format_hint

    def test_platform_dataclass_defaults(self) -> None:
        """Platform can be instantiated with explicit values."""
        p = Platform(
            id="test",
            name="Test",
            file_extension="txt",
            default_filename="test.txt",
            description="A test platform",
            format_hint="Plain text",
        )
        assert p.id == "test"
