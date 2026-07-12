"""Enhanced ToolRegistry with schema support."""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class ToolRegistry:
    """Registry for managing available tools.

    Tools are stored by name and can be looked up, listed,
    and serialized for prompt injection.
    """

    def __init__(self):
        self.tools: dict[str, Any] = {}

    def register(self, tool) -> None:
        """Register a tool instance.

        Args:
            tool: A Tool subclass instance.
        """
        if not hasattr(tool, "name"):
            raise ValueError("Tool must have a 'name' attribute.")

        self.tools[tool.name] = tool
        logger.debug("Registered tool: %s", tool.name)

    def unregister(self, name: str) -> bool:
        """Remove a tool from the registry.

        Args:
            name: Tool name to remove.

        Returns:
            True if removed, False if not found.
        """
        if name in self.tools:
            del self.tools[name]
            logger.debug("Unregistered tool: %s", name)
            return True
        return False

    def get(self, name: str):
        """Get a tool by name.

        Args:
            name: Tool name.

        Returns:
            Tool instance or None.
        """
        return self.tools.get(name)

    def list_tools(self) -> list[str]:
        """Return list of registered tool names."""
        return list(self.tools.keys())

    def get_tool_descriptions(self) -> str:
        """Return formatted descriptions of all tools for prompt injection.

        Returns:
            Multi-line string with all tool descriptions.
        """
        descriptions = []

        for name, tool in self.tools.items():
            if hasattr(tool, "get_description"):
                descriptions.append(tool.get_description())
            else:
                descriptions.append(f"{name}: {getattr(tool, 'description', 'No description')}")

        return "\n\n".join(descriptions)

    def get_all_tools(self) -> list:
        """Return all registered tool instances."""
        return list(self.tools.values())

    def count(self) -> int:
        """Return the number of registered tools."""
        return len(self.tools)