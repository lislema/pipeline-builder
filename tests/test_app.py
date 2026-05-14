"""Tests for app module.

The Streamlit app performs side-effects on import, so streamlit is mocked
before importing or reloading the module under test.
"""

import importlib
import sys
from collections.abc import Generator
from types import ModuleType
from typing import Any
from unittest.mock import MagicMock, patch

import pytest


def _make_streamlit_mock() -> MagicMock:
    """Build a streamlit mock with sensible defaults for the app."""
    st = MagicMock()

    # Simple attribute mocks
    st.title = MagicMock()
    st.markdown = MagicMock()
    st.header = MagicMock()
    st.subheader = MagicMock()
    st.text_input = MagicMock(return_value="http://localhost:11434")
    st.text_area = MagicMock(return_value="")
    st.code = MagicMock()
    st.download_button = MagicMock()
    st.error = MagicMock()
    st.warning = MagicMock()
    st.info = MagicMock()
    st.success = MagicMock()
    st.empty = MagicMock(return_value=MagicMock())
    st.spinner = MagicMock()
    st.stop = MagicMock()

    # Return False for these so the default branches are taken
    st.button = MagicMock(return_value=False)
    st.form_submit_button = MagicMock(return_value=False)

    # selectbox returns a platform object; default to first platform
    from config import PLATFORMS

    st.selectbox = MagicMock(return_value=PLATFORMS[0])

    # Context managers used by sidebar and form
    for name in ("sidebar", "form"):
        cm = MagicMock()
        cm.__enter__ = MagicMock(return_value=None)
        cm.__exit__ = MagicMock(return_value=False)
        setattr(st, name, cm)

    return st


def _import_app_fresh(st_mock: MagicMock, **patches: Any) -> ModuleType:
    """Import app.py under a mocked streamlit with source-level patches applied."""
    sys.modules["streamlit"] = st_mock  # type: ignore[assignment]
    if "app" in sys.modules:
        del sys.modules["app"]

    stack: Any = patch.multiple("generators.pipeline_generator", **patches) if patches else None
    if stack:
        stack.__enter__()
    try:
        return importlib.import_module("app")
    finally:
        if stack:
            stack.__exit__(None, None, None)


@pytest.fixture(scope="module", autouse=True)
def _cleanup_streamlit() -> Generator[None, None, None]:
    """Ensure the real streamlit module is restored after all tests."""
    yield
    try:
        import streamlit as real_st  # noqa: F401
    except Exception:
        if "streamlit" in sys.modules:
            del sys.modules["streamlit"]
    else:
        sys.modules["streamlit"] = real_st


class TestAppDefaultBranches:
    """Coverage for the default UI branches (no interaction)."""

    def test_import_without_errors(self) -> None:
        """Default import path should succeed."""
        st = _make_streamlit_mock()
        app = _import_app_fresh(st)
        assert app is not None


class TestAppSubmittedEmpty:
    """Coverage for empty request submission."""

    def test_shows_error_when_empty(self) -> None:
        """An empty request triggers st.error."""
        st = _make_streamlit_mock()
        st.form_submit_button = MagicMock(return_value=True)
        st.text_area = MagicMock(return_value="   ")
        _import_app_fresh(st)
        st.error.assert_called_once()


class TestAppSubmittedValid:
    """Coverage for a valid pipeline generation request."""

    def test_shows_success_when_valid(self) -> None:
        """A valid generated pipeline triggers st.success."""
        st = _make_streamlit_mock()
        st.form_submit_button = MagicMock(return_value=True)
        st.text_area = MagicMock(return_value="deploy to aws")

        with patch("generators.pipeline_generator.generate_pipeline", return_value=iter(["- step"])), patch(
            "validators.syntax_checker.validate_content", return_value=(True, "Valid YAML")
        ):
            _import_app_fresh(st)
        st.success.assert_called_once()

    def test_shows_warning_when_invalid(self) -> None:
        """An invalid generated pipeline triggers st.warning."""
        st = _make_streamlit_mock()
        st.form_submit_button = MagicMock(return_value=True)
        st.text_area = MagicMock(return_value="deploy to aws")

        with patch("generators.pipeline_generator.generate_pipeline", return_value=iter(["- step"])), patch(
            "validators.syntax_checker.validate_content", return_value=(False, "YAML Error")
        ):
            _import_app_fresh(st)
        st.warning.assert_called_once()

    def test_stops_on_generation_failure(self) -> None:
        """An exception during generation triggers st.error and st.stop."""
        st = _make_streamlit_mock()
        st.form_submit_button = MagicMock(return_value=True)
        st.text_area = MagicMock(return_value="deploy")

        with patch(
            "generators.pipeline_generator.generate_pipeline",
            side_effect=RuntimeError("boom"),
        ):
            _import_app_fresh(st)
        st.error.assert_called_once()
        st.stop.assert_called_once()

    def test_refresh_models_button(self) -> None:
        """Clicking Refresh Models lists models via st.success."""
        st = _make_streamlit_mock()
        st.button = MagicMock(return_value=True)
        with patch("llm_client.OllamaClient.list_models", return_value=["model-a"]):
            _import_app_fresh(st)
        st.success.assert_called_once()

    def test_no_models_warning(self) -> None:
        """When no models are found, a warning is displayed."""
        st = _make_streamlit_mock()
        st.button = MagicMock(return_value=True)
        with patch("llm_client.OllamaClient.list_models", return_value=[]):
            _import_app_fresh(st)
        st.warning.assert_called_once()

    def test_no_models_manual_input(self) -> None:
        """When models list is empty, a manual text input is shown."""
        st = _make_streamlit_mock()
        with patch("llm_client.OllamaClient.list_models", return_value=[]):
            _import_app_fresh(st)
        st.info.assert_called()
        st.text_input.assert_called()
