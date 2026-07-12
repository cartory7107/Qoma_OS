"""Memory tools for Qoma OS tool system."""

import logging
from tools.base import Tool, ToolParameter

logger = logging.getLogger(__name__)


class RememberTool(Tool):
    """Store a fact in long-term memory."""

    name = "remember"
    description = "Remember a fact for future conversations (long-term memory)."
    parameters = [
        ToolParameter("key", str, "Category or label (e.g., 'preferred_editor')", required=True),
        ToolParameter("value", str, "The fact to remember", required=True),
    ]

    def execute(self, key: str = "", value: str = "") -> str:
        from memory.memory import Memory

        memory = Memory()
        memory.save_long_term(key, value)
        return f"Remembered: {key} = {value}"


class RecallTool(Tool):
    """Recall a fact from long-term memory."""

    name = "recall"
    description = "Recall a previously stored fact from long-term memory."
    parameters = [
        ToolParameter("key", str, "Category or label to recall", required=True),
    ]

    def execute(self, key: str = "") -> str:
        from memory.memory import Memory

        memory = Memory()
        value = memory.get_long_term(key)
        if value is None:
            return f"No memory found for: {key}"
        return f"{key} = {value}"


class SetPreferenceTool(Tool):
    """Set a user preference."""

    name = "set_preference"
    description = "Set a user preference (e.g., coding language, response style)."
    parameters = [
        ToolParameter("key", str, "Preference name", required=True),
        ToolParameter("value", str, "Preference value", required=True),
    ]

    def execute(self, key: str = "", value: str = "") -> str:
        from memory.memory import Memory

        memory = Memory()
        memory.save_preference(key, value)
        return f"Preference set: {key} = {value}"


class ClearMemoryTool(Tool):
    """Clear conversation history."""

    name = "clear_memory"
    description = "Clear the current conversation history."
    parameters = []

    def execute(self) -> str:
        from memory.memory import Memory

        memory = Memory()
        memory.clear()
        return "Conversation history cleared."


def register_memory_tools(executor) -> None:
    """Register all memory tools with a ToolExecutor."""
    memory_tools = [
        RememberTool(),
        RecallTool(),
        SetPreferenceTool(),
        ClearMemoryTool(),
    ]

    for tool in memory_tools:
        executor.register(tool)