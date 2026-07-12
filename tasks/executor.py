"""Enhanced Executor with agent delegation and expanded actions."""

import logging
from browser.registry import WEBSITES
from brain.brain import Brain
from browser.actions import BrowserActions
from filesystem.manager import FileSystemManager
from agents.router import Router
from config.constants import (
    TASK_CHAT, TASK_BROWSER, TASK_FILESYSTEM,
    TASK_TERMINAL, TASK_GIT,
)

logger = logging.getLogger(__name__)


class Executor:
    """Executes tasks by delegating to specialized agents or modules.

    The executor first tries to route through agents for intelligent
    handling, then falls back to direct module calls.

    Usage:
        executor = Executor()
        result = executor.execute(task)
    """

    def __init__(self):
        self.brain = Brain()
        self.browser = BrowserActions()
        self.fs = FileSystemManager()
        self.router = Router()

    def execute(self, task) -> str:
        """Execute a task and return the result.

        Args:
            task: Task instance with task_type, action, and description.

        Returns:
            Execution result string.
        """
        task.mark_running()

        try:
            result = self._dispatch(task)
            task.mark_completed(result)
            return result

        except Exception as error:
            logger.error("Task execution failed: %s", error, exc_info=True)
            task.mark_failed(str(error))
            return f"Error: {error}"

    def _dispatch(self, task) -> str:
        """Dispatch task to the appropriate handler."""
        t = task.task_type

        if t == TASK_CHAT:
            return self.brain.think(task.description)

        if t == TASK_BROWSER:
            return self.router.route(task.description)

        if t == TASK_FILESYSTEM:
            return self._execute_filesystem(task)

        if t == TASK_TERMINAL:
            return self._execute_terminal(task)

        if t == TASK_GIT:
            return self.router.route(task.description)

        # Try router as fallback for unrecognized types
        result = self.router.route(task.description)
        if result is not None:
            return result

        return "Unknown task type."

    def _execute_filesystem(self, task) -> str:
        """Handle filesystem tasks with expanded actions."""
        action = task.action or ""

        if action == "create_file":
            self.fs.create_file(task.target)
            return f"Created file: {task.target}"

        if action == "read_file":
            try:
                content = self.fs.read_file(task.target)
                if len(content) > 3000:
                    content = content[:3000] + "\n... (truncated)"
                return content
            except FileNotFoundError:
                return f"File not found: {task.target}"

        if action == "write_file":
            self.fs.write_file(task.target, task.description)
            return f"Written to: {task.target}"

        if action == "delete_file":
            return self.fs.delete(task.target)

        if action == "list_files":
            files = self.fs.list_files()
            return "\n".join(files) if files else "Workspace is empty."

        if action == "list_folders":
            folders = self.fs.list_folders()
            return "\n".join(folders) if folders else "No folders."

        if action == "rename_file":
            self.fs.rename_file(task.source, task.destination)
            return f"Renamed {task.source} to {task.destination}"

        if action == "copy_file":
            self.fs.copy_file(task.source, task.destination)
            return f"Copied {task.source} to {task.destination}"

        if action == "move_file":
            self.fs.move_file(task.source, task.destination)
            return f"Moved {task.source} to {task.destination}"

        if action == "search":
            results = self.fs.search("", task.keyword)
            return "\n".join(results) if results else f"No results for: {task.keyword}"

        if action == "metadata":
            return str(self.fs.metadata_info(task.target))

        if action == "create_folder":
            self.fs.create_folder(task.target)
            return f"Created folder: {task.target}"

        # Fallback to file agent
        return self.router.route(task.description)

    def _execute_terminal(self, task) -> str:
        """Handle terminal execution tasks."""
        from terminal.manager import TerminalManager

        manager = TerminalManager()
        command = task.target or task.description

        result = manager.run(command)
        output = result.format_output()

        if len(output) > 3000:
            output = output[:3000] + "\n... (truncated)"

        return output