from pathlib import Path


class FolderEngine:

    def create(self, path):

        folder = Path(path)

        folder.mkdir(
            parents=True,
            exist_ok=True
        )

        return str(folder)

    def list_files(self, path):

        folder = Path(path)

        return [
            file.name
            for file in folder.iterdir()
            if file.is_file()
        ]

    def list_folders(self, path):

        folder = Path(path)

        return [
            item.name
            for item in folder.iterdir()
            if item.is_dir()
        ]

    def list_all(self, path):

        folder = Path(path)

        return [
            item.name
            for item in folder.iterdir()
        ]