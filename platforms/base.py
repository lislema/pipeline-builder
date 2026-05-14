"""Shared data model for CI/CD platform metadata."""

from dataclasses import dataclass


@dataclass
class PlatformBase:
    """Minimal representation of a platform used by the prompt builder."""

    id: str
    name: str
    file_extension: str
    default_filename: str
    description: str
    format_hint: str
