"""Small synchronous client for Ollama's local chat API."""
from __future__ import annotations

import httpx


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", timeout: float = 120.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def generate(self, model: str, system: str, prompt: str) -> str:
        try:
            response = httpx.post(f"{self.base_url}/api/chat", json={
                "model": model,
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                "stream": False,
            }, timeout=self.timeout)
            response.raise_for_status()
            return str(response.json()["message"]["content"])
        except (httpx.HTTPError, KeyError, ValueError) as exc:
            raise RuntimeError(f"Ollama request failed at {self.base_url}: {exc}") from exc
