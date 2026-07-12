"""Gemini AI provider using Google GenAI SDK."""

import logging
from config.settings import MODEL

logger = logging.getLogger(__name__)


class GeminiProvider:
    """Google Gemini provider via the google-genai SDK.

    Args:
        model: Model name (e.g., 'gemini-2.0-flash').
        api_key: Google AI API key.
    """

    def __init__(self, model: str = MODEL, api_key: str = ""):
        from google import genai

        self.model_name = model
        self.client = genai.Client(api_key=api_key)

    def chat(self, messages: list[dict]) -> str:
        """Send messages and return the model's text response.

        Args:
            messages: List of dicts with 'role' and 'content'.

        Returns:
            Model response text.
        """
        contents = self._build_contents(messages)

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=contents
        )

        return response.text

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []

    def _build_contents(self, messages: list[dict]) -> str:
        """Convert standard message format to Gemini-compatible contents.

        Gemini uses a flat string format with role prefixes.
        System messages are embedded as the first user message context.
        """
        parts = []
        system_context = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                system_context.append(content)
            elif role == "assistant":
                parts.append(f"Assistant: {content}")
            else:
                parts.append(f"User: {content}")

        if system_context:
            system_block = "\n".join(system_context)
            parts.insert(0, f"System Instructions:\n{system_block}\n")

        return "\n\n".join(parts)