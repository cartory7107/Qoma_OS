from pathlib import Path


class PathManager:

    def normalize(self, path):

        return Path(path)

    def absolute(self, path):

        return str(
            self.normalize(path).resolve()
        )

    def exists(self, path):

        return self.normalize(path).exists()

    def is_file(self, path):

        return self.normalize(path).is_file()

    def is_folder(self, path):

        return self.normalize(path).is_dir()

    def join(self, *paths):

        return str(
            Path(*paths)
        )

    def parent(self, path):

        return str(
            self.normalize(path).parent
        )

    def name(self, path):

        return self.normalize(path).name

    def suffix(self, path):

        return self.normalize(path).suffix