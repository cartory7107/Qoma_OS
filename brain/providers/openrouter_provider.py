"""OpenRouter provider for accessing multiple models via a single API."""

import logging

logger = logging.getLogger(__name__)


class OpenRouterProvider:
    """OpenRouter provider for accessing diverse models.

    Args:
        model: Model identifier (e.g., 'openai/gpt-4o', 'anthropic/claude-3.5-sonnet').
        api_key: OpenRouter API key.
    """

    def __init__(self, model: str, api_key: str):
        from openai import OpenAI

        self.model_name = model
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://openrouter.ai/api/v1"
        )

    def chat(self, messages: list[dict]) -> str:
        """Send messages and return the model's text response."""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
            )
            return response.choices[0].message.content or ""
        except Exception as error:
            logger.error("OpenRouter error: %s", error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []