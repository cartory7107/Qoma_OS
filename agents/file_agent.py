"""File Agent — intelligent high-level filesystem operations."""

import logging
from filesystem.manager import FileSystemManager

logger = logging.getLogger(__name__)


class FileAgent:
    """High-level file agent that understands natural language.

    Provides a natural language interface to the FileSystemManager.

    Usage:
        agent = FileAgent()
        result = agent.execute("create file notes/hello.txt")
    """

    def __init__(self):
        self.fs = FileSystemManager()

    def execute(self, command: str) -> str:
        """Execute a natural language filesystem command.

        Args:
            command: Natural language command.

        Returns:
            Result description string.
        """
        lower = command.lower().strip()

        # List files
        if lower in ("list files", "show files", "show all files", "ls", "dir"):
            return self._list_files()

        # List folders
        if lower in ("list folders", "show folders", "list directories"):
            folders = self.fs.list_folders()
            return "\n".join(folders) if folders else "No folders found."

        # List all
        if lower in ("list all", "show all", "tree"):
            return self._list_all()

        # Create file
        if self._matches_any(lower, [
            "create file", "make file", "new file",
            "create a file called", "create a file named",
        ]):
            path = self._extract_target(lower)
            if path:
                return self._create_file(path)
            return "Please specify a file name."

        # Read / open / show file
        if self._starts_with_any(lower, ["read ", "open ", "show "]) and \
           not lower.startswith(("show files", "show folders", "show all")):
            path = self._extract_after(lower, ["read ", "open ", "show "])
            if path:
                return self._read_file(path)

        # Write to file
        if lower.startswith("write "):
            return self._parse_write_command(command)

        # Delete / remove
        if self._starts_with_any(lower, ["delete ", "remove ", "trash "]):
            path = self._extract_after(lower, ["delete ", "remove ", "trash "])
            if path:
                return self._delete(path)

        # Rename
        if " to " in lower and self._starts_with_any(lower, ["rename ", "move "]):
            return self._parse_rename(lower)

        # Copy
        if lower.startswith("copy "):
            return self._parse_copy(lower)

        # Search
        if lower.startswith("search "):
            keyword = lower.replace("search ", "").strip()
            return self._search(keyword)

        # Metadata / info
        if self._starts_with_any(lower, ["info ", "metadata ", "details "]):
            path = self._extract_after(lower, ["info ", "metadata ", "details "])
            if path:
                return self._metadata(path)

        return f"Unknown file command: {command}"

    def _list_files(self, path: str = "") -> str:
        files = self.fs.list_files(path)
        if not files:
            return "No files found."
        return "\n".join(files)

    def _list_all(self) -> str:
        all_items = self.fs.list_all()
        if not all_items:
            return "Workspace is empty."
        return "\n".join(all_items)

    def _create_file(self, path: str) -> str:
        try:
            self.fs.create_file(path)
            return f"Created file: {path}"
        except Exception as error:
            return f"Failed to create file: {error}"

    def _read_file(self, path: str) -> str:
        try:
            content = self.fs.read_file(path)
            if len(content) > 3000:
                content = content[:3000] + "\n... (truncated)"
            return content
        except FileNotFoundError:
            return f"File not found: {path}"
        except Exception as error:
            return f"Failed to read file: {error}"

    def _delete(self, path: str) -> str:
        result = self.fs.delete(path)
        return result

    def _search(self, keyword: str) -> str:
        results = self.fs.search("", keyword)
        if not results:
            return f"No files found matching: {keyword}"
        return "\n".join(results)

    def _metadata(self, path: str) -> str:
        info = self.fs.metadata_info(path)
        lines = [
            f"Name: {info.get('name', 'N/A')}",
            f"Type: {'File' if info.get('is_file') else 'Folder'}",
            f"Size: {info.get('size', 'N/A')} bytes",
            f"Created: {info.get('created', 'N/A')}",
            f"Modified: {info.get('modified', 'N/A')}",
        ]
        return "\n".join(lines)

    def _parse_write_command(self, command: str) -> str:
        """Parse 'write path content here' commands."""
        parts = command.strip().split(None, 2)
        if len(parts) < 2:
            return "Usage: write <file_path> <content>"
        path = parts[1]
        content = parts[2] if len(parts) > 2 else ""
        try:
            self.fs.write_file(path, content)
            return f"Wrote to: {path}"
        except Exception as error:
            return f"Failed to write: {error}"

    def _parse_rename(self, lower: str) -> str:
        """Parse 'rename source to destination' commands."""
        # Find " to " separator
        for prefix in ["rename ", "move "]:
            if lower.startswith(prefix):
                rest = lower[len(prefix):]
                if " to " in rest:
                    source, dest = rest.split(" to ", 1)
                    try:
                        self.fs.rename_file(source.strip(), dest.strip())
                        return f"Renamed {source.strip()} to {dest.strip()}"
                    except Exception as error:
                        return f"Rename failed: {error}"
        return "Usage: rename <source> to <new_name>"

    def _parse_copy(self, lower: str) -> str:
        """Parse 'copy source destination' commands."""
        parts = lower.split(None, 2)
        if len(parts) < 3:
            return "Usage: copy <source> <destination>"
        try:
            self.fs.copy_file(parts[1], parts[2])
            return f"Copied {parts[1]} to {parts[2]}"
        except Exception as error:
            return f"Copy failed: {error}"

    @staticmethod
    def _matches_any(text: str, prefixes: list[str]) -> bool:
        return any(text.startswith(p) for p in prefixes)

    @staticmethod
    def _starts_with_any(text: str, prefixes: list[str]) -> bool:
        return any(text.startswith(p) for p in prefixes)

    @staticmethod
    def _extract_target(text: str) -> str:
        """Extract the file target from a create command."""
        for prefix in ["create file ", "make file ", "new file ",
                        "create a file called ", "create a file named "]:
            if text.startswith(prefix):
                return text[len(prefix):].strip()
        return ""

    @staticmethod
    def _extract_after(text: str, prefixes: list[str]) -> str:
        for prefix in prefixes:
            if text.startswith(prefix):
                return text[len(prefix):].strip()
        return ""