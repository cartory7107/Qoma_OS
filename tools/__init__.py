"""Qoma OS Tool package — exports and registration helpers."""

from tools.base import Tool, ToolParameter
from tools.registry import ToolRegistry
from tools.executor import ToolExecutor


def create_tool_executor() -> ToolExecutor:
    """Create a ToolExecutor with all built-in tools registered.

    Returns:
        ToolExecutor with browser, filesystem, terminal, git, and memory tools.
    """
    executor = ToolExecutor()

    from tools.browser_tools import register_browser_tools
    from tools.filesystem_tools import register_filesystem_tools
    from tools.terminal_tools import register_terminal_tools
    from tools.git_tools import register_git_tools
    from tools.memory_tools import register_memory_tools

    register_browser_tools(executor)
    register_filesystem_tools(executor)
    register_terminal_tools(executor)
    register_git_tools(executor)
    register_memory_tools(executor)

    return executor