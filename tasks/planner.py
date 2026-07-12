"""Enhanced Planner with AI-powered and pattern-based task creation.

Extends the original regex-based planner with the PlannerAgent's
intelligent routing while preserving backward compatibility.
"""

import logging
import re
from tasks.task import Task

logger = logging.getLogger(__name__)


class Planner:
    """Creates execution plans from natural language input.

    Combines pattern matching for known commands with intelligent
    fallback classification.

    Usage:
        planner = Planner()
        tasks = planner.create_plan("open youtube")
    """

    def create_plan(self, user_input: str) -> list[Task]:
        """Parse user input into executable tasks.

        Preserves the original regex patterns while adding
        support for terminal, git, and more filesystem actions.

        Args:
            user_input: Natural language command.

        Returns:
            List of Task objects.
        """
        text = user_input.strip()
        lower = text.lower()

        # =====================================================
        # Git Commands
        # =====================================================

        if lower.startswith("git "):
            return [Task(
                task_type="git",
                action="git_command",
                description=text,
            )]

        # =====================================================
        # Terminal Commands
        # =====================================================

        terminal_prefixes = [
            "run ", "execute ", "terminal ", "cmd ",
            "shell ", "pip install", "npm install", "npm run",
        ]

        if any(lower.startswith(p) for p in terminal_prefixes):
            command = self._extract_terminal_command(lower)
            return [Task(
                task_type="terminal",
                action="run_command",
                target=command,
                description=text,
            )]

        # =====================================================
        # Browser
        # =====================================================

        if lower.startswith("open "):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("search google"):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("search youtube"):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("go to ") or lower.startswith("navigate to "):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("screenshot") or lower.startswith("take screenshot"):
            return [Task(task_type="browser", description=text)]

        # =====================================================
        # Create Folder (check before file — "create folder" must not match "create (.+)")
        # =====================================================

        folder_patterns = [
            r"create folder (.+)",
            r"make folder (.+)",
            r"create directory (.+)",
            r"mkdir (.+)",
            r"new folder (.+)",
        ]

        for pattern in folder_patterns:
            match = re.fullmatch(pattern, lower)
            if match:
                return [Task(
                    task_type="filesystem",
                    action="create_folder",
                    target=match.group(1).strip(),
                    description=text,
                )]

        # =====================================================
        # Create File
        # =====================================================

        create_patterns = [
            r"create file (.+)",
            r"make file (.+)",
            r"make (.+) file",
            r"new file (.+)",
            r"please create (.+)",
            r"create a file called (.+)",
            r"create a file named (.+)",
            r"create (.+)",
        ]

        for pattern in create_patterns:
            match = re.fullmatch(pattern, lower)
            if match:
                return [Task(
                    task_type="filesystem",
                    action="create_file",
                    target=match.group(1).strip(),
                    description=text,
                )]

        # =====================================================
        # Write File
        # =====================================================

        if lower.startswith("write "):
            parts = text.split(None, 2)
            if len(parts) >= 2:
                content = parts[2] if len(parts) > 2 else ""
                return [Task(
                    task_type="filesystem",
                    action="write_file",
                    target=parts[1],
                    description=text,
                )]

        # =====================================================
        # Delete
        # =====================================================

        delete_patterns = [
            r"(delete|remove|trash) (.+)",
        ]

        for pattern in delete_patterns:
            match = re.fullmatch(pattern, lower)
            if match:
                return [Task(
                    task_type="filesystem",
                    action="delete_file",
                    target=match.group(2).strip(),
                    description=text,
                )]

        # =====================================================
        # Copy / Move
        # =====================================================

        if lower.startswith("copy "):
            parts = text.split(None, 2)
            if len(parts) >= 3:
                return [Task(
                    task_type="filesystem",
                    action="copy_file",
                    source=parts[1],
                    destination=parts[2],
                    description=text,
                )]

        if lower.startswith("move "):
            parts = text.split(None, 2)
            if len(parts) >= 3:
                return [Task(
                    task_type="filesystem",
                    action="move_file",
                    source=parts[1],
                    destination=parts[2],
                    description=text,
                )]

        # =====================================================
        # List Files
        # =====================================================

        if lower in [
            "list files", "show files", "show all files",
            "list all files", "ls", "dir",
        ]:
            return [Task(
                task_type="filesystem",
                action="list_files",
                description=text,
            )]

        if lower in ["list folders", "list directories"]:
            return [Task(
                task_type="filesystem",
                action="list_folders",
                description=text,
            )]

        if lower in ["list all", "show all", "tree"]:
            return [Task(
                task_type="filesystem",
                action="list_all",
                description=text,
            )]

        # =====================================================
        # Read File
        # =====================================================

        match = re.fullmatch(r"(read|open|show) (.+)", lower)
        if match:
            # Make sure this isn't a browser "open"
            target = match.group(2).strip()
            if not self._is_website(target):
                return [Task(
                    task_type="filesystem",
                    action="read_file",
                    target=target,
                    description=text,
                )]

        # =====================================================
        # Rename
        # =====================================================

        match = re.fullmatch(r"rename (.+) to (.+)", lower)
        if match:
            return [Task(
                task_type="filesystem",
                action="rename_file",
                source=match.group(1).strip(),
                destination=match.group(2).strip(),
                description=text,
            )]

        # =====================================================
        # Search
        # =====================================================

        match = re.fullmatch(r"search (.+)", lower)
        if match:
            return [Task(
                task_type="filesystem",
                action="search",
                keyword=match.group(1).strip(),
                description=text,
            )]

        # =====================================================
        # File Info
        # =====================================================

        match = re.fullmatch(r"(info|metadata|details) (.+)", lower)
        if match:
            return [Task(
                task_type="filesystem",
                action="metadata",
                target=match.group(2).strip(),
                description=text,
            )]

        # =====================================================
        # Chat (default)
        # =====================================================

        return [Task(
            task_type="chat",
            description=text,
        )]

    def _extract_terminal_command(self, lower: str) -> str:
        """Extract the actual shell command from a prefixed input."""
        for prefix in ["run ", "execute ", "terminal ", "cmd ", "shell ", "command "]:
            if lower.startswith(prefix):
                return lower[len(prefix):].strip()
        return lower

    @staticmethod
    def _is_website(target: str) -> bool:
        """Check if a target looks like a website reference."""
        website_names = {
            "youtube", "google", "github", "facebook", "gmail",
            "chatgpt", "linkedin", "reddit", "x", "twitter",
            "netflix", "spotify", "instagram", "amazon",
            "stackoverflow", "wikipedia", "notion", "discord",
        }
        return target.lower().strip() in website_names