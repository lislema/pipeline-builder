"""Orchestrates prompt construction and LLM generation for a given platform."""

from collections.abc import Iterator

from config import PLATFORM_MAP
from llm_client import OllamaClient
from prompts.builder import build_prompt


def generate_pipeline(platform_id: str, user_request: str, model: str, base_url: str) -> Iterator[str]:
    """Build a prompt and stream the LLM response for the requested platform."""
    platform = PLATFORM_MAP.get(platform_id)
    if not platform:
        # Fail fast with a clear message rather than sending a bad prompt downstream.
        raise ValueError(f"Unknown platform: {platform_id}")

    system, prompt = build_prompt(platform, user_request)
    client = OllamaClient(base_url=base_url)

    buffer = []
    for token in client.generate(prompt=prompt, model=model, system=system, stream=True):
        buffer.append(token)
        yield token

    # Optional: store or log full response
    # full_response = "".join(buffer)
