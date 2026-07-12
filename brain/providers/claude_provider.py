"""Anthropic Claude provider."""

import logging

logger = logging.getLogger(__name__)


class ClaudeProvider:
    """Anthropic Claude provider.

    Args:
        model: Model name (e.g., 'claude-sonnet-4-20250514').
        api_key: Anthropic API key.
    """

    def __init__(self, model: str, api_key: str):
        from anthropic import Anthropic

        self.model_name = model
        self.client = Anthropic(api_key=api_key)

    def chat(self, messages: list[dict]) -> str:
        """Send messages and return the model's text response."""
        # Claude requires system prompt separate from messages
        system_text = ""
        chat_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_text += msg["content"] + "\n"
            else:
                chat_messages.append(msg)

        kwargs = {
            "model": self.model_name,
            "messages": chat_messages,
            "max_tokens": 4096,
        }

        if system_text.strip():
            kwargs["system"] = system_text.strip()

        try:
            response = self.client.messages.create(**kwargs)
            return response.content[0].text
        except Exception as error:
            logger.error("Claude error: %s", error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []