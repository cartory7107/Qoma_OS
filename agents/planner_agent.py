"""Planner Agent — AI-powered task planning with fallback to regex."""

import logging
from tasks.task import Task
from config.constants import (
    TASK_CHAT, TASK_BROWSER, TASK_FILESYSTEM,
    TASK_TERMINAL, TASK_GIT, TASK_TOOL,
)

logger = logging.getLogger(__name__)


class PlannerAgent:
    """Intelligent planner that routes user input to task types.

    Uses pattern matching for common commands and falls back
    to chat for unrecognized input.

    Usage:
        planner = PlannerAgent()
        tasks = planner.plan("open youtube")
    """

    # Commands that should be routed to specific task types
    BROWSER_PATTERNS = [
        "open ", "go to ", "navigate to ", "visit ",
        "search google", "search youtube", "google ",
        "youtube ", "browse ", "click ", "screenshot",
        "page title", "get url", "close browser",
    ]

    FILESYSTEM_PATTERNS = [
        "create file", "create folder", "make file", "new file",
        "read file", "write file", "delete file", "delete folder",
        "rename ", "copy ", "move ", "list files", "list folders",
        "search files", "file info", "show files",
    ]

    TERMINAL_PATTERNS = [
        "run ", "execute ", "terminal ", "cmd ", "shell ",
        "command ", "pip install", "npm install", "npm run",
    ]

    GIT_PATTERNS = [
        "git init", "git status", "git add", "git commit",
        "git push", "git pull", "git log", "git diff",
        "git branch", "git checkout", "git clone",
    ]

    def plan(self, user_input: str) -> list[Task]:
        """Parse user input into a list of tasks.

        Args:
            user_input: Natural language command.

        Returns:
            List of Task objects.
        """
        text = user_input.strip()
        lower = text.lower()

        # Git commands
        if any(lower.startswith(p) for p in self.GIT_PATTERNS):
            return [Task(
                task_type=TASK_GIT,
                action="git_command",
                description=text,
            )]

        # Terminal commands
        if any(lower.startswith(p) for p in self.TERMINAL_PATTERNS):
            command = self._extract_command(lower)
            return [Task(
                task_type=TASK_TERMINAL,
                action="run_command",
                target=command,
                description=text,
            )]

        # Browser commands
        if any(lower.startswith(p) for p in self.BROWSER_PATTERNS):
            return [Task(
                task_type=TASK_BROWSER,
                description=text,
            )]

        # Filesystem commands
        if any(lower.startswith(p) for p in self.FILESYSTEM_PATTERNS):
            action = self._detect_filesystem_action(lower)
            return [Task(
                task_type=TASK_FILESYSTEM,
                action=action,
                description=text,
            )]

        # Multi-task detection (basic)
        multi_tasks = self._detect_multi_task(text)
        if multi_tasks:
            return multi_tasks

        # Default to chat
        return [Task(
            task_type=TASK_CHAT,
            description=text,
        )]

    def _extract_command(self, lower: str) -> str:
        """Extract the actual command from a terminal command string."""
        for prefix in ["run ", "execute ", "terminal ", "cmd ", "shell ", "command "]:
            if lower.startswith(prefix):
                return lower[len(prefix):].strip()
        return lower

    def _detect_filesystem_action(self, lower: str) -> str:
        """Map a filesystem command to an action type."""
        action_map = {
            "create file": "create_file",
            "create folder": "create_folder",
            "make file": "create_file",
            "new file": "create_file",
            "read file": "read_file",
            "write file": "write_file",
            "delete file": "delete_file",
            "delete folder": "delete_file",
            "remove file": "delete_file",
            "rename ": "rename_file",
            "copy ": "copy_file",
            "move ": "move_file",
            "list files": "list_files",
            "list folders": "list_folders",
            "show files": "list_files",
            "show all": "list_files",
            "search files": "search",
            "search ": "search",
            "file info": "metadata",
            "info ": "metadata",
        }

        for pattern, action in action_map.items():
            if lower.startswith(pattern):
                return action

        return "unknown"

    def _detect_multi_task(self, text: str) -> list[Task] | None:
        """Detect simple multi-task commands (e.g., 'and' separator)."""
        lower = text.lower()

        # Simple "and" detection: "create file x and open youtube"
        if " and " in lower:
            parts = text.split(" and ", 1)
            first_tasks = self.plan(parts[0].strip())
            second_tasks = self.plan(parts[1].strip())
            return first_tasks + second_tasks

        return None