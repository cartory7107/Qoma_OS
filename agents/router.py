"""Agent Router — routes commands to appropriate agents."""

import logging
from agents.browser_agent import BrowserAgent
from agents.file_agent import FileAgent
from agents.planner_agent import PlannerAgent
from config.constants import (
    TASK_CHAT, TASK_BROWSER, TASK_FILESYSTEM,
    TASK_TERMINAL, TASK_GIT,
)

logger = logging.getLogger(__name__)


class Router:
    """Routes user commands to the appropriate agent.

    The router first uses the PlannerAgent to determine the task type,
    then delegates to the correct specialized agent.

    Usage:
        router = Router()
        result = router.route("open youtube")
    """

    def __init__(self):
        self.planner = PlannerAgent()
        self.browser_agent = BrowserAgent()
        self.file_agent = FileAgent()

    def route(self, command: str) -> str:
        """Route a command to the appropriate agent.

        Args:
            command: Natural language command.

        Returns:
            Agent response string.
        """
        tasks = self.planner.plan(command)

        if not tasks:
            return "Could not understand the command."

        task = tasks[0]
        logger.info(
            "Routed '%s' -> %s (%s)",
            command[:30], task.task_type, task.action
        )

        # Dispatch to the correct agent
        if task.task_type == TASK_BROWSER:
            return self.browser_agent.execute(task.description)

        if task.task_type == TASK_FILESYSTEM:
            return self.file_agent.execute(task.description)

        if task.task_type == TASK_TERMINAL:
            return self._execute_terminal(task)

        if task.task_type == TASK_GIT:
            return self._execute_git(task)

        if task.task_type == TASK_CHAT:
            return None  # Let Brain handle it

        return f"Unknown task type: {task.task_type}"

    def _execute_terminal(self, task) -> str:
        """Execute a terminal task."""
        from terminal.manager import TerminalManager

        manager = TerminalManager()
        command = task.target or task.description

        result = manager.run(command)
        output = result.format_output()

        if len(output) > 3000:
            output = output[:3000] + "\n... (truncated)"

        return output

    def _execute_git(self, task) -> str:
        """Execute a git task."""
        from git.manager import GitManager

        manager = GitManager()
        desc = task.description.lower()

        if "init" in desc:
            return manager.init("")

        if "status" in desc:
            return manager.status("")

        if "add" in desc:
            parts = desc.split()
            files = parts[-1] if len(parts) > 1 else "."
            return manager.add("", files)

        if "commit" in desc:
            # Extract message from "git commit -m message" or "commit with message"
            if '-m' in desc:
                idx = desc.index('-m')
                msg = ' '.join(desc[idx + 1:]).strip('"\'')
            else:
                msg = "Update"
            return manager.commit("", msg)

        if "push" in desc:
            return manager.push("")

        if "pull" in desc:
            return manager.pull("")

        if "log" in desc:
            return manager.log("", 10)

        if "diff" in desc:
            return manager.diff("")

        if "branch" in desc:
            parts = desc.split()
            if len(parts) >= 3 and parts[1] in ("create", "new"):
                return manager.branch("", "create", parts[2])
            if len(parts) >= 3 and parts[1] in ("switch", "checkout"):
                return manager.branch("", "checkout", parts[2])
            return manager.branch("", "list")

        return manager.status("")