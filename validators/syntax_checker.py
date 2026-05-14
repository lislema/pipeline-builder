"""Validates generated pipeline content for structural correctness."""

import json

try:
    import yaml

    HAS_YAML = True
except Exception:
    # Gracefully handle environments where PyYAML is not installed.
    HAS_YAML = False


def _strip_markdown_fences(text: str) -> str:
    """Remove leading and trailing markdown code fences if present."""
    lines = text.splitlines()
    if lines and lines[0].strip().startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip().startswith("```"):
        lines = lines[:-1]
    return "\n".join(lines)


def validate_content(content: str, file_extension: str) -> tuple[bool, str]:
    """Check whether *content* is valid for the given file extension."""
    cleaned = _strip_markdown_fences(content).strip()
    if not cleaned:
        return False, "Content is empty after stripping markdown fences."

    ext = file_extension.lower()

    if ext in ("yml", "yaml"):
        if not HAS_YAML:
            return True, "YAML validation skipped (PyYAML not installed)."
        try:
            yaml.safe_load(cleaned)
            return True, "Valid YAML"
        except yaml.YAMLError as e:
            return False, f"YAML Error: {e}"

    if ext == "json":
        try:
            json.loads(cleaned)
            return True, "Valid JSON"
        except json.JSONDecodeError as e:
            return False, f"JSON Error: {e}"

    return True, f"No validator available for .{ext} files."
