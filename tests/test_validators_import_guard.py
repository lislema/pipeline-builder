"""Test coverage for the PyYAML import guard in validators.syntax_checker."""

import builtins
import sys
from typing import Any

import pytest


class TestYamlImportGuard:
    """Tests for the except-branch when PyYAML is unavailable."""

    def test_has_yaml_false_on_import_error(self, monkeypatch: pytest.MonkeyPatch) -> None:
        """HAS_YAML is False when the yaml package cannot be imported."""

        original_import = builtins.__import__

        def _fake_import(name: str, *args: Any, **kwargs: Any) -> Any:
            if name == "yaml":
                raise ImportError("No module named yaml")
            return original_import(name, *args, **kwargs)

        # Remove yaml and the target module from cache
        monkeypatch.setattr(builtins, "__import__", _fake_import)
        monkeypatch.delitem(sys.modules, "yaml", raising=False)
        monkeypatch.delitem(sys.modules, "validators.syntax_checker", raising=False)
        monkeypatch.delitem(sys.modules, "validators", raising=False)

        # Re-import the validator module under the fake import
        from validators import syntax_checker as sc

        assert sc.HAS_YAML is False
