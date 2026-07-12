"""Terminal command tool for Qoma OS tool system."""

import logging
import subprocess
import platform
from tools.base import Tool, ToolParameter

logger = logging.getLogger(__name__)


class RunCommandTool(Tool):
    """Execute a shell/terminal command."""

    name = "run_command"
    description = "Execute a shell command and return the output."
    parameters = [
        ToolParameter("command", str, "Shell command to execute", required=True),
        ToolParameter("timeout", int, "Timeout in seconds", required=False, default=60),
        ToolParameter("workdir", str, "Working directory for the command", required=False, default=""),
    ]

    def execute(self, command: str = "", timeout: int = 60, workdir: str = "") -> str:
        """Run a shell command and capture output.

        Args:
            command: The command string to execute.
            timeout: Max execution time in seconds.
            workdir: Working directory (defaults to workspace).

        Returns:
            Combined stdout/stderr output or error message.
        """
        if not workdir:
            workdir = None

        try:
            # Use shell=True for complex commands, but on Windows use cmd
            shell = platform.system() != "Windows"

            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=workdir,
            )

            output_parts = []

            if result.stdout.strip():
                output_parts.append(result.stdout.strip())

            if result.stderr.strip():
                output_parts.append(f"[stderr] {result.stderr.strip()}")

            if result.returncode != 0:
                output_parts.append(f"[exit code: {result.returncode}]")

            if not output_parts:
                return "Command completed with no output."

            return "\n".join(output_parts)

        except subprocess.TimeoutExpired:
            return f"Command timed out after {timeout} seconds."

        except Exception as error:
            return f"Command execution failed: {error}"


def register_terminal_tools(executor) -> None:
    """Register terminal tools with a ToolExecutor."""
    executor.register(RunCommandTool())