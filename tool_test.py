from tools import Tool
from tools import ToolExecutor


class HelloTool(Tool):

    name = "hello"
    description = "Simple Hello Tool"

    def execute(self, **kwargs):

        return "Hello from Tool!"


executor = ToolExecutor()

executor.register(
    HelloTool()
)

print(executor.list_tools())

print(
    executor.execute("hello")
)