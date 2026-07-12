"""Ollama provider for local models."""

import logging

logger = logging.getLogger(__name__)


class OllamaProvider:
    """Ollama provider for running local models.

    Args:
        model: Model name (e.g., 'llama3', 'mistral').
        base_url: Ollama server URL.
    """

    def __init__(self, model: str, base_url: str = "http://localhost:11434"):
        self.model_name = model
        self.base_url = base_url.rstrip("/")
        self._client = None

    def _get_client(self):
        """Lazy-load the Ollama client."""
        if self._client is None:
            try:
                from ollama import Client
                self._client = Client(host=self.base_url)
            except ImportError:
                raise ImportError(
                    "ollama package is required for local models. "
                    "Install with: pip install ollama"
                )
        return self._client

    def chat(self, messages: list[dict]) -> str:
        """Send messages and return the model's text response."""
        client = self._get_client()

        # Convert standard format to Ollama format
        ollama_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            if role == "system":
                ollama_messages.append({
                    "role": "system",
                    "content": msg["content"]
                })
            elif role == "assistant":
                ollama_messages.append({
                    "role": "assistant",
                    "content": msg["content"]
                })
            else:
                ollama_messages.append({
                    "role": "user",
                    "content": msg["content"]
                })

        try:
            response = client.chat(
                model=self.model_name,
                messages=ollama_messages,
            )
            return response["message"]["content"]
        except Exception as error:
            logger.error("Ollama error: %s", error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []