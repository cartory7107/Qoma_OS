"""DeepSeek provider (OpenAI-compatible API)."""

import logging

logger = logging.getLogger(__name__)


class DeepSeekProvider:
    """DeepSeek provider using OpenAI-compatible API.

    Args:
        model: Model name (e.g., 'deepseek-chat').
        api_key: DeepSeek API key.
    """

    def __init__(self, model: str, api_key: str):
        from openai import OpenAI

        self.model_name = model
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"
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
            logger.error("DeepSeek error: %s", error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return empty list — tool calling handled via prompt parsing."""
        return []