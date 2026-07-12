"""Filesystem tools for Qoma OS tool system."""

import logging
from tools.base import Tool, ToolParameter

logger = logging.getLogger(__name__)


class CreateFileTool(Tool):
    """Create a new file in the workspace."""

    name = "create_file"
    description = "Create a new empty file in the workspace."
    parameters = [
        ToolParameter("path", str, "File path within workspace (e.g., 'notes/hello.txt')", required=True),
        ToolParameter("content", str, "Initial content to write", required=False, default=""),
    ]

    def execute(self, path: str = "", content: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()

        if content:
            fs.write_file(path, content)
            return f"Created and wrote to: {path}"
        else:
            fs.create_file(path)
            return f"Created empty file: {path}"


class ReadFileTool(Tool):
    """Read a file from the workspace."""

    name = "read_file"
    description = "Read the contents of a file from the workspace."
    parameters = [
        ToolParameter("path", str, "File path within workspace", required=True),
    ]

    def execute(self, path: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        return fs.read_file(path)


class WriteFileTool(Tool):
    """Write content to a file in the workspace."""

    name = "write_file"
    description = "Write content to a file (overwrites existing content)."
    parameters = [
        ToolParameter("path", str, "File path within workspace", required=True),
        ToolParameter("content", str, "Content to write", required=True),
    ]

    def execute(self, path: str = "", content: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.write_file(path, content)
        return f"Wrote to: {path}"


class AppendFileTool(Tool):
    """Append content to a file."""

    name = "append_file"
    description = "Append content to an existing file."
    parameters = [
        ToolParameter("path", str, "File path within workspace", required=True),
        ToolParameter("content", str, "Content to append", required=True),
    ]

    def execute(self, path: str = "", content: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.append_file(path, content)
        return f"Appended to: {path}"


class DeleteFileTool(Tool):
    """Delete a file from the workspace."""

    name = "delete_file"
    description = "Delete a file or folder from the workspace."
    parameters = [
        ToolParameter("path", str, "File or folder path within workspace", required=True),
    ]

    def execute(self, path: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        return fs.delete(path)


class ListFilesTool(Tool):
    """List files in the workspace."""

    name = "list_files"
    description = "List files in a workspace folder."
    parameters = [
        ToolParameter("path", str, "Folder path within workspace (empty for root)", required=False, default=""),
    ]

    def execute(self, path: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        files = fs.list_files(path)

        if not files:
            return "No files found."

        return "\n".join(files)


class SearchFilesTool(Tool):
    """Search for files by keyword."""

    name = "search_files"
    description = "Search for files by keyword in filename or content."
    parameters = [
        ToolParameter("keyword", str, "Search keyword", required=True),
    ]

    def execute(self, keyword: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        results = fs.search("", keyword)

        if not results:
            return f"No files found matching: {keyword}"

        return "\n".join(results)


class CreateFolderTool(Tool):
    """Create a folder in the workspace."""

    name = "create_folder"
    description = "Create a new folder in the workspace."
    parameters = [
        ToolParameter("path", str, "Folder path within workspace", required=True),
    ]

    def execute(self, path: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.create_folder(path)
        return f"Created folder: {path}"


class RenameFileTool(Tool):
    """Rename a file or folder."""

    name = "rename_file"
    description = "Rename a file or folder in the workspace."
    parameters = [
        ToolParameter("source", str, "Current path", required=True),
        ToolParameter("new_name", str, "New name", required=True),
    ]

    def execute(self, source: str = "", new_name: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.rename_file(source, new_name)
        return f"Renamed {source} to {new_name}"


class CopyFileTool(Tool):
    """Copy a file."""

    name = "copy_file"
    description = "Copy a file to a new location."
    parameters = [
        ToolParameter("source", str, "Source file path", required=True),
        ToolParameter("destination", str, "Destination file path", required=True),
    ]

    def execute(self, source: str = "", destination: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.copy_file(source, destination)
        return f"Copied {source} to {destination}"


class MoveFileTool(Tool):
    """Move a file to a new location."""

    name = "move_file"
    description = "Move a file to a new location."
    parameters = [
        ToolParameter("source", str, "Source file path", required=True),
        ToolParameter("destination", str, "Destination file path", required=True),
    ]

    def execute(self, source: str = "", destination: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        fs.move_file(source, destination)
        return f"Moved {source} to {destination}"


class FileMetadataTool(Tool):
    """Get metadata about a file."""

    name = "file_metadata"
    description = "Get metadata (size, dates, type) for a file."
    parameters = [
        ToolParameter("path", str, "File path within workspace", required=True),
    ]

    def execute(self, path: str = "") -> str:
        from filesystem.manager import FileSystemManager

        fs = FileSystemManager()
        info = fs.metadata_info(path)

        lines = [
            f"Name: {info.get('name', 'N/A')}",
            f"Type: {'File' if info.get('is_file') else 'Folder'}",
            f"Extension: {info.get('extension', 'N/A')}",
            f"Size: {info.get('size', 'N/A')} bytes",
            f"Created: {info.get('created', 'N/A')}",
            f"Modified: {info.get('modified', 'N/A')}",
        ]
        return "\n".join(lines)


def register_filesystem_tools(executor) -> None:
    """Register all filesystem tools with a ToolExecutor.

    Args:
        executor: ToolExecutor instance.
    """
    fs_tools = [
        CreateFileTool(),
        ReadFileTool(),
        WriteFileTool(),
        AppendFileTool(),
        DeleteFileTool(),
        ListFilesTool(),
        SearchFilesTool(),
        CreateFolderTool(),
        RenameFileTool(),
        CopyFileTool(),
        MoveFileTool(),
        FileMetadataTool(),
    ]

    for tool in fs_tools:
        executor.register(tool)