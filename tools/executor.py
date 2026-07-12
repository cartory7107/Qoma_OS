from tools.registry import ToolRegistry


class ToolExecutor:

    def __init__(self):

        self.registry = ToolRegistry()

    def register(self, tool):

        self.registry.register(tool)

    def execute(self, tool_name, **kwargs):

        tool = self.registry.get(tool_name)

        if tool is None:

            return f"Tool '{tool_name}' not found."

        return tool.execute(**kwargs)

    def list_tools(self):

        return self.registry.list_tools()