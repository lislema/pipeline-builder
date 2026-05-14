"""Lightweight HTTP client for the Ollama API."""

import json
from collections.abc import Iterator
from typing import Any

import requests


class OllamaClient:
    """Wraps Ollama REST endpoints for health checks, model listing, and generation."""

    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url.rstrip("/")

    def health(self) -> bool:
        """Return True if the Ollama root endpoint responds with 200."""
        try:
            resp = requests.get(f"{self.base_url}/", timeout=5)
            return resp.status_code == 200
        except Exception:
            # Ollama is not reachable; fail silently for UX resilience.
            return False

    def list_models(self) -> list[str]:
        """Return available model names from /api/tags."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=10)
            resp.raise_for_status()
            data = resp.json()
            return [m["name"] for m in data.get("models", [])]
        except Exception:
            # Gracefully degrade when Ollama is offline.
            return []

    def generate(self, prompt: str, model: str, system: str = "", stream: bool = True) -> Iterator[str]:
        """Stream tokens from the /api/generate endpoint."""
        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "stream": stream,
        }
        if system:
            payload["system"] = system

        with requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            stream=True,
            timeout=300,
        ) as resp:
            resp.raise_for_status()
            for line in resp.iter_lines():
                if not line:
                    # Ollama occasionally emits empty keep-alive lines.
                    continue
                chunk = line.decode("utf-8")
                try:
                    obj = json.loads(chunk)
                except json.JSONDecodeError:
                    # Skip malformed chunks rather than crashing the stream.
                    continue
                if obj.get("done"):
                    break
                yield obj.get("response", "")
