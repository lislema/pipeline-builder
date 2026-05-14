"""Constructs system and user prompts tailored to the target CI/CD platform."""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from config import Platform


def build_system_prompt(platform: "Platform") -> str:
    """Return a system prompt that constrains the LLM to valid, bare output."""
    return (
        f"You are an expert CI/CD engineer. Your task is to generate a {platform.name} pipeline configuration.\n"
        f"Format: {platform.format_hint}\n"
        "Rules:\n"
        "1. Output ONLY the configuration content. No markdown fences, no explanations, no extra text.\n"
        "2. Use best practices for the chosen platform.\n"
        "3. Include comments inline where helpful.\n"
        "4. Make the pipeline production-ready with sensible defaults.\n"
        "5. If the user request is ambiguous, make reasonable assumptions and implement them.\n"
    )


def build_prompt(platform: "Platform", user_request: str, extras: str = "") -> tuple[str, str]:
    """Return a (system_prompt, user_prompt) tuple for the LLM."""
    system = build_system_prompt(platform)
    prompt_parts = [
        f"Generate a {platform.name} pipeline that does the following:\n",
        user_request.strip(),
    ]
    if extras:
        prompt_parts.append(f"\nAdditional context:\n{extras.strip()}")
    prompt_parts.append(
        f"\nFile name: {platform.default_filename}\n"
        f"File extension: {platform.file_extension}\n"
        "Ensure the output is valid and complete."
    )
    return system, "\n".join(prompt_parts)
