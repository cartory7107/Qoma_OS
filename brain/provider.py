"""AI provider factory — selects and instantiates the correct model provider."""

import logging
from brain.providers.gemini_provider import GeminiProvider
from brain.providers.openai_provider import OpenAIProvider
from brain.providers.claude_provider import ClaudeProvider
from brain.providers.deepseek_provider import DeepSeekProvider
from brain.providers.ollama_provider import OllamaProvider
from brain.providers.openrouter_provider import OpenRouterProvider
from config.settings import (
    AI_PROVIDER,
    MODEL,
    GEMINI_API_KEY,
    OPENAI_API_KEY,
    CLAUDE_API_KEY,
    DEEPSEEK_API_KEY,
    OLLAMA_BASE_URL,
    OPENROUTER_API_KEY,
)

logger = logging.getLogger(__name__)

PROVIDER_MAP = {
    "gemini": ("gemini", GEMINI_API_KEY, "GEMINI_API_KEY"),
    "openai": ("openai", OPENAI_API_KEY, "OPENAI_API_KEY"),
    "claude": ("claude", CLAUDE_API_KEY, "CLAUDE_API_KEY"),
    "deepseek": ("deepseek", DEEPSEEK_API_KEY, "DEEPSEEK_API_KEY"),
    "openrouter": ("openrouter", OPENROUTER_API_KEY, "OPENROUTER_API_KEY"),
}


class AIProvider:
    """Factory that creates the appropriate AI provider based on configuration.

    Usage:
        provider = AIProvider()
        response = provider.chat([{"role": "user", "content": "Hello"}])
    """

    def __init__(self, model: str | None = None):
        """Initialize the AI provider.

        Args:
            model: Override model name. Defaults to config setting.
        """
        self.provider_name = AI_PROVIDER
        self.model = model or MODEL
        self.provider = self._create_provider()

    def _create_provider(self):
        """Instantiate the correct provider based on AI_PROVIDER setting."""
        name = self.provider_name

        if name == "gemini":
            return GeminiProvider(model=self.model, api_key=GEMINI_API_KEY)

        if name == "openai":
            return OpenAIProvider(model=self.model, api_key=OPENAI_API_KEY)

        if name == "claude":
            return ClaudeProvider(model=self.model, api_key=CLAUDE_API_KEY)

        if name == "deepseek":
            return DeepSeekProvider(model=self.model, api_key=DEEPSEEK_API_KEY)

        if name == "ollama":
            return OllamaProvider(model=self.model, base_url=OLLAMA_BASE_URL)

        if name == "openrouter":
            return OpenRouterProvider(model=self.model, api_key=OPENROUTER_API_KEY)

        raise ValueError(
            f"Unsupported AI provider: '{name}'. "
            f"Supported: {', '.join(PROVIDER_MAP.keys())}, ollama"
        )

    def chat(self, messages: list[dict]) -> str:
        """Send messages and get a response.

        Args:
            messages: List of message dicts with 'role' and 'content'.

        Returns:
            The model's text response.
        """
        try:
            return self.provider.chat(messages)
        except Exception as error:
            logger.error("Provider %s error: %s", self.provider_name, error)
            raise

    def get_tool_definitions(self) -> list[dict]:
        """Return tool definitions in the provider's native format.

        Returns:
            List of tool definition dicts, or empty list if not supported.
        """
        if hasattr(self.provider, "get_tool_definitions"):
            return self.provider.get_tool_definitions()
        return []

    def chat_with_tools(self, messages: list[dict], tools: list[dict]) -> tuple[str, list[dict]]:
        """Send messages with tool definitions and parse tool calls.

        Args:
            messages: Conversation messages.
            tools: Tool definition dicts in provider-native format.

        Returns:
            Tuple of (response_text, list_of_tool_call_dicts).
        """
        if hasattr(self.provider, "chat_with_tools"):
            return self.provider.chat_with_tools(messages, tools)
        return self.provider.chat(messages), []