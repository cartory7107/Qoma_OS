from pathlib import Path
import shutil


class OperationsEngine:

    # ---------------- Copy ----------------

    def copy(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.copy2(source, destination)

        return str(destination)

    # ---------------- Move ----------------

    def move(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        destination.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.move(
            str(source),
            str(destination)
        )

        return str(destination)

    # ---------------- Rename ----------------

    def rename(self, source, new_name):

        source = Path(source)

        destination = source.with_name(
            new_name
        )

        source.rename(destination)

        return str(destination)

    # ---------------- Search ----------------

    def search(self, root, keyword):

        root = Path(root)

        results = []

        keyword = keyword.lower()

        for item in root.rglob("*"):

            if keyword in item.name.lower():

                results.append(
                    str(item)
                )

        return results

    # ---------------- Extension ----------------

    def search_extension(self, root, extension):

        root = Path(root)

        results = []

        extension = extension.lower()

        if not extension.startswith("."):

            extension = "." + extension

        for item in root.rglob("*"):

            if item.is_file():

                if item.suffix.lower() == extension:

                    results.append(
                        str(item)
                    )

        return results