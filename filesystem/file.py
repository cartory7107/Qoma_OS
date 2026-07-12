from pathlib import Path


class FileEngine:

    def create(self, path):

        file = Path(path)

        file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file.touch(
            exist_ok=True
        )

        return str(file)

    def read(self, path):

        return Path(path).read_text(
            encoding="utf-8"
        )

    def write(self, path, content):

        file = Path(path)

        file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        file.write_text(
            content,
            encoding="utf-8"
        )

        return str(file)

    def append(self, path, content):

        file = Path(path)

        file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            file,
            "a",
            encoding="utf-8"
        ) as f:

            f.write(content)

        return str(file)