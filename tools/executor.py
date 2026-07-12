"""Enhanced ToolExecutor with error handling and logging."""

import logging
from tools.registry import ToolRegistry

logger = logging.getLogger(__name__)


class ToolExecutor:
    """Executes registered tools by name with parameter validation.

    Usage:
        executor = ToolExecutor()
        executor.register(some_tool)
        result = executor.execute("some_tool", param1="value1")
    """

    def __init__(self):
        self.registry = ToolRegistry()

    def register(self, tool) -> None:
        """Register a tool with the executor.

        Args:
            tool: A Tool instance.
        """
        self.registry.register(tool)

    def execute(self, tool_name: str, **kwargs) -> str:
        """Execute a tool by name with the given parameters.

        Args:
            tool_name: Name of the registered tool.
            **kwargs: Parameters to pass to the tool.

        Returns:
            Tool execution result string, or error message.
        """
        tool = self.registry.get(tool_name)

        if tool is None:
            available = ", ".join(self.registry.list_tools())
            return f"Tool '{tool_name}' not found. Available: {available}"

        logger.info("Executing tool: %s", tool_name)

        if hasattr(tool, "safe_execute"):
            return tool.safe_execute(**kwargs)

        return tool.execute(**kwargs)

    def list_tools(self) -> list[str]:
        """Return list of registered tool names."""
        return self.registry.list_tools()

    def count(self) -> int:
        """Return the number of registered tools."""
        return self.registry.count()

    def get_tool_descriptions(self) -> str:
        """Return formatted descriptions for all tools."""
        return self.registry.get_tool_descriptions()