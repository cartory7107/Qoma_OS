"""AI model definitions and routing configuration."""

from enum import Enum
from config.settings import AI_PROVIDER


class AIModel(Enum):
    """Supported AI models organized by provider."""

    # Gemini
    GEMINI_2_FLASH = "gemini-2.0-flash"
    GEMINI_2_PRO = "gemini-2.0-pro"
    GEMINI_1_5_FLASH = "gemini-1.5-flash"
    GEMINI_1_5_PRO = "gemini-1.5-pro"

    # OpenAI
    GPT_4O = "gpt-4o"
    GPT_4O_MINI = "gpt-4o-mini"
    GPT_4_TURBO = "gpt-4-turbo"

    # Claude
    CLAUDE_4_SONNET = "claude-sonnet-4-20250514"
    CLAUDE_4_OPUS = "claude-opus-4-20250514"
    CLAUDE_3_5_SONNET = "claude-3-5-sonnet-20241022"

    # DeepSeek
    DEEPSEEK_CHAT = "deepseek-chat"
    DEEPSEEK_REASONER = "deepseek-reasoner"

    # Ollama (local models)
    LLAMA_3 = "llama3"
    MISTRAL = "mistral"
    CODELLAMA = "codellama"

    @classmethod
    def default(cls) -> str:
        """Return the default model name based on current provider config."""
        defaults = {
            "gemini": AIModel.GEMINI_2_FLASH.value,
            "openai": AIModel.GPT_4O.value,
            "claude": AIModel.CLAUDE_4_SONNET.value,
            "deepseek": AIModel.DEEPSEEK_CHAT.value,
            "ollama": AIModel.LLAMA_3.value,
            "openrouter": AIModel.GPT_4O.value,
        }
        return defaults.get(AI_PROVIDER, AIModel.GEMINI_2_FLASH.value)

    @classmethod
    def for_task(cls, task_type: str) -> str:
        """Suggest the best model for a given task type.

        Args:
            task_type: One of 'coding', 'reasoning', 'fast', 'long_context'.

        Returns:
            Model name string.
        """
        suggestions = {
            "coding": cls.CLAUDE_4_SONNET.value,
            "reasoning": cls.GEMINI_2_PRO.value,
            "fast": cls.GEMINI_2_FLASH.value,
            "long_context": cls.GEMINI_1_5_PRO.value,
        }
        return suggestions.get(task_type, cls.default())