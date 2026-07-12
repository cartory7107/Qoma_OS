"""High-level Git manager for Qoma OS projects."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)


class GitManager:
    """Manages Git operations for project repositories.

    Every public method runs a ``git`` subprocess and returns a formatted
    string result.  Errors are caught and returned as human-readable
    messages rather than raised.
    """

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _run(args: list[str], cwd: str) -> str:
        """Execute a git command and return stdout or an error string.

        Args:
            args: Arguments passed to the ``git`` binary.
            cwd: Working directory (repository root).

        Returns:
            Trimmed stdout on success, or an error description.
        """
        cmd = ["git"] + args
        logger.debug("git cwd=%s — %s", cwd, " ".join(cmd))

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=120,
            )
            if proc.returncode != 0:
                err = proc.stderr.strip() or f"exit code {proc.returncode}"
                return f"Git error: {err}"
            return proc.stdout.strip() or "OK"
        except FileNotFoundError:
            return "Git error: git is not installed."
        except subprocess.TimeoutExpired:
            return "Git error: command timed out."
        except Exception as exc:
            return f"Git error: {exc}"

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def init(self, path: str) -> str:
        """Initialise a new Git repository.

        Args:
            path: Directory to initialise (created if absent).

        Returns:
            Output from ``git init``.
        """
        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        result = self._run(["init"], str(p))
        logger.info("git init → %s", path)
        return result

    def is_git_repo(self, path: str) -> bool:
        """Check whether *path* is inside a Git work-tree.

        Args:
            path: Directory or file path to check.

        Returns:
            True if the path is inside a repository.
        """
        result = self._run(["rev-parse", "--is-inside-work-tree"], path)
        return result.strip().lower() == "true"

    def status(self, path: str) -> str:
        """Show working-tree status.

        Args:
            path: Repository path.

        Returns:
            Formatted status output.
        """
        return self._run(["status", "--short"], path)

    def add(self, path: str, files: str | list[str]) -> str:
        """Stage files for the next commit.

        Args:
            path: Repository path.
            files: File spec (``"."`` for all) or list of paths.

        Returns:
            Command output or error.
        """
        if isinstance(files, list):
            file_args = files
        else:
            file_args = files.split()
        return self._run(["add"] + file_args, path)

    def commit(self, path: str, message: str) -> str:
        """Commit staged changes.

        Args:
            path: Repository path.
            message: Commit message.

        Returns:
            Commit output.
        """
        return self._run(["commit", "-m", message], path)

    def push(self, path: str, remote: str = "origin", branch: str = "main") -> str:
        """Push commits to a remote.

        Args:
            path: Repository path.
            remote: Remote name (default ``origin``).
            branch: Branch to push.

        Returns:
            Command output.
        """
        return self._run(["push", remote, branch], path)

    def pull(self, path: str, remote: str = "origin", branch: str = "main") -> str:
        """Pull changes from a remote.

        Args:
            path: Repository path.
            remote: Remote name.
            branch: Branch to pull.

        Returns:
            Command output.
        """
        return self._run(["pull", remote, branch], path)

    def log(self, path: str, count: int = 10) -> str:
        """Show recent commit history.

        Args:
            path: Repository path.
            count: Number of commits to display.

        Returns:
            Formatted log output.
        """
        return self._run(
            ["log", f"-{count}", "--oneline", "--decorate"],
            path,
        )

    def diff(self, path: str) -> str:
        """Show unstaged changes in the working tree.

        Args:
            path: Repository path.

        Returns:
            Diff output, or a "no differences" message.
        """
        result = self._run(["diff"], path)
        return result if result != "OK" else "No differences."

    def branch(
        self,
        path: str,
        action: str = "list",
        name: str = "",
    ) -> str:
        """Manage branches.

        Args:
            path: Repository path.
            action: One of ``list``, ``create``, ``checkout``, ``delete``.
            name: Branch name (required for create/checkout/delete).

        Returns:
            Command output.
        """
        action = action.lower().strip()

        actions: dict[str, list[str]] = {
            "list": ["branch", "-a"],
            "create": ["branch", name],
            "checkout": ["checkout", name],
            "delete": ["branch", "-d", name],
        }

        args = actions.get(action)
        if args is None:
            return (
                f"Unknown branch action: '{action}'. "
                "Use: list, create, checkout, delete."
            )

        if action != "list" and not name:
            return f"Branch name is required for action '{action}'."

        return self._run(args, path)

    def get_current_branch(self, path: str) -> str:
        """Return the name of the currently checked-out branch.

        Args:
            path: Repository path.

        Returns:
            Branch name, or an error message.
        """
        return self._run(["branch", "--show-current"], path)

    def get_remote_url(self, path: str) -> str:
        """Return the fetch URL of the ``origin`` remote.

        Args:
            path: Repository path.

        Returns:
            Remote URL string, or an error message.
        """
        return self._run(["remote", "get-url", "origin"], path)