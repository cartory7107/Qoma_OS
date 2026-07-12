"""Git tools for Qoma OS tool system."""

import logging
import subprocess
from pathlib import Path
from tools.base import Tool, ToolParameter

logger = logging.getLogger(__name__)


class GitTool:
    """Base class for git tools with shared command runner."""

    def _run_git(self, args: list[str], workdir: str = "") -> str:
        """Run a git command and return output.

        Args:
            args: Git subcommand arguments.
            workdir: Repository path.

        Returns:
            Command output or error message.
        """
        cmd = ["git"] + args

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=workdir or None,
                timeout=60,
            )

            if result.returncode != 0:
                error = result.stderr.strip() or f"Exit code {result.returncode}"
                return f"Git error: {error}"

            return result.stdout.strip() or "Command completed."

        except FileNotFoundError:
            return "Git is not installed."

        except subprocess.TimeoutExpired:
            return "Git command timed out."

        except Exception as error:
            return f"Git error: {error}"


class GitStatusTool(GitTool, Tool):
    """Show git repository status."""

    name = "git_status"
    description = "Show the working tree status of a git repository."
    parameters = [
        ToolParameter("path", str, "Repository path (empty for current directory)", required=False, default=""),
    ]

    def execute(self, path: str = "") -> str:
        return self._run_git(["status", "--short"], path) or "Working tree clean."


class GitInitTool(GitTool, Tool):
    """Initialize a git repository."""

    name = "git_init"
    description = "Initialize a new git repository."
    parameters = [
        ToolParameter("path", str, "Directory to initialize", required=False, default=""),
    ]

    def execute(self, path: str = "") -> str:
        if path:
            Path(path).mkdir(parents=True, exist_ok=True)
        return self._run_git(["init"], path)


class GitAddTool(GitTool, Tool):
    """Stage files for commit."""

    name = "git_add"
    description = "Stage files for a git commit."
    parameters = [
        ToolParameter("files", str, "Files to stage ('.' for all, or specific file paths)", required=True),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, files: str = ".", path: str = "") -> str:
        file_list = files.split()
        return self._run_git(["add"] + file_list, path)


class GitCommitTool(GitTool, Tool):
    """Commit staged changes."""

    name = "git_commit"
    description = "Commit staged changes with a message."
    parameters = [
        ToolParameter("message", str, "Commit message", required=True),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, message: str = "", path: str = "") -> str:
        return self._run_git(["commit", "-m", message], path)


class GitLogTool(GitTool, Tool):
    """Show commit history."""

    name = "git_log"
    description = "Show recent git commit history."
    parameters = [
        ToolParameter("count", int, "Number of commits to show", required=False, default=10),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, count: int = 10, path: str = "") -> str:
        return self._run_git(
            ["log", f"-{count}", "--oneline", "--decorate"],
            path
        )


class GitDiffTool(GitTool, Tool):
    """Show file differences."""

    name = "git_diff"
    description = "Show differences in the working tree."
    parameters = [
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, path: str = "") -> str:
        return self._run_git(["diff"], path) or "No differences."


class GitBranchTool(GitTool, Tool):
    """Manage git branches."""

    name = "git_branch"
    description = "List, create, or switch git branches."
    parameters = [
        ToolParameter("action", str, "Action: 'list', 'create', 'checkout', or 'delete'", required=False, default="list"),
        ToolParameter("name", str, "Branch name (for create/checkout/delete)", required=False, default=""),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, action: str = "list", name: str = "", path: str = "") -> str:
        action = action.lower().strip()

        if action == "list":
            return self._run_git(["branch", "-a"], path)

        if action == "create" and name:
            return self._run_git(["branch", name], path)

        if action == "checkout" and name:
            return self._run_git(["checkout", name], path)

        if action == "delete" and name:
            return self._run_git(["branch", "-d", name], path)

        return "Unknown branch action. Use: list, create, checkout, delete."


class GitPushTool(GitTool, Tool):
    """Push commits to remote."""

    name = "git_push"
    description = "Push commits to a remote repository."
    parameters = [
        ToolParameter("remote", str, "Remote name", required=False, default="origin"),
        ToolParameter("branch", str, "Branch name", required=False, default="main"),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, remote: str = "origin", branch: str = "main", path: str = "") -> str:
        return self._run_git(["push", remote, branch], path)


class GitPullTool(GitTool, Tool):
    """Pull changes from remote."""

    name = "git_pull"
    description = "Pull changes from a remote repository."
    parameters = [
        ToolParameter("remote", str, "Remote name", required=False, default="origin"),
        ToolParameter("branch", str, "Branch name", required=False, default="main"),
        ToolParameter("path", str, "Repository path", required=False, default=""),
    ]

    def execute(self, remote: str = "origin", branch: str = "main", path: str = "") -> str:
        return self._run_git(["pull", remote, branch], path)


def register_git_tools(executor) -> None:
    """Register all git tools with a ToolExecutor."""
    git_tools = [
        GitStatusTool(),
        GitInitTool(),
        GitAddTool(),
        GitCommitTool(),
        GitLogTool(),
        GitDiffTool(),
        GitBranchTool(),
        GitPushTool(),
        GitPullTool(),
    ]

    for tool in git_tools:
        executor.register(tool)