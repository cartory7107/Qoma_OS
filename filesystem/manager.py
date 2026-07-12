from pathlib import Path

from filesystem.paths import PathManager
from filesystem.file import FileEngine
from filesystem.folder import FolderEngine
from filesystem.operations import OperationsEngine
from filesystem.safety import SafetyEngine
from filesystem.metadata import MetadataEngine


class FileSystemManager:

    def __init__(self):

        self.workspace = Path("workspace")
        self.workspace.mkdir(exist_ok=True)

        self.paths = PathManager()
        self.files = FileEngine()
        self.folders = FolderEngine()
        self.operations = OperationsEngine()
        self.safety = SafetyEngine()
        self.metadata = MetadataEngine()

    # =====================================================
    # Workspace
    # =====================================================

    def workspace_path(self, path):

        return str(self.workspace / path)

    # =====================================================
    # Path
    # =====================================================

    def normalize(self, path):
        return self.paths.normalize(path)

    def absolute(self, path):
        return self.paths.absolute(path)

    def exists(self, path):
        return self.paths.exists(path)

    def is_file(self, path):
        return self.paths.is_file(path)

    def is_folder(self, path):
        return self.paths.is_folder(path)

    def join(self, *paths):
        return self.paths.join(*paths)

    def parent(self, path):
        return self.paths.parent(path)

    def name(self, path):
        return self.paths.name(path)

    def suffix(self, path):
        return self.paths.suffix(path)

    # =====================================================
    # File
    # =====================================================

    def create_file(self, path):

        path = self.workspace_path(path)

        return self.files.create(path)

    def read_file(self, path):

        path = self.workspace_path(path)

        return self.files.read(path)

    def write_file(self, path, content):

        path = self.workspace_path(path)

        return self.files.write(path, content)

    def append_file(self, path, content):

        path = self.workspace_path(path)

        return self.files.append(path, content)

    # =====================================================
    # Folder
    # =====================================================

    def create_folder(self, path):

        path = self.workspace_path(path)

        return self.folders.create(path)

    def list_files(self, path=""):

        return self.folders.list_files(
            self.workspace_path(path)
        )

    def list_folders(self, path=""):

        return self.folders.list_folders(
            self.workspace_path(path)
        )

    def list_all(self, path=""):

        return self.folders.list_all(
            self.workspace_path(path)
        )

    # =====================================================
    # Operations
    # =====================================================

    def copy_file(self, source, destination):

        return self.operations.copy(
            self.workspace_path(source),
            self.workspace_path(destination)
        )

    def move_file(self, source, destination):

        return self.operations.move(
            self.workspace_path(source),
            self.workspace_path(destination)
        )

    def rename_file(self, source, new_name):

        return self.operations.rename(
            self.workspace_path(source),
            new_name
        )

    # =====================================================
    # Search
    # =====================================================

    def search(self, root="", keyword=""):

        return self.operations.search(
            self.workspace_path(root),
            keyword
        )

    def search_extension(self, root="", extension=""):

        return self.operations.search_extension(
            self.workspace_path(root),
            extension
        )

    # =====================================================
    # Safety
    # =====================================================

    def is_safe_to_delete(self, path):

        return self.safety.is_safe(
            self.workspace_path(path)
        )

    def delete(self, path):

        return self.safety.delete(
            self.workspace_path(path)
        )

    # =====================================================
    # Metadata
    # =====================================================

    def metadata_info(self, path):

        return self.metadata.info(
            self.workspace_path(path)
        )