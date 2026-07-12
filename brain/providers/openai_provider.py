"""OpenAI GPT provider."""

import logging

logger = logging.getLogger(__name__)


class OpenAIProvider:
    """OpenAI GPT provider.

    Args:
        model: Model name (e.g., 'gpt-4o').
        api_key: OpenAI API key.
    """

    def __init__(self, model: str, api_key: str):
        from openai import OpenAI

        self.model_name = model
        self.client = OpenAI(api_key=api_key)

    def chat(self, messages: list[dict]) -> str:
        """Send messages and return the model's text response."""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
            )
            return response.choices[0].message.content or ""
        except Exception as error:
            logger.error("OpenAI error: %s", error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []