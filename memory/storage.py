import json
from pathlib import Path


class Storage:

    def __init__(self):

        self.history_file = Path("memory/history.json")

        if not self.history_file.exists():

            self.history_file.write_text(
                "[]",
                encoding="utf-8"
            )

    def load(self):

        with open(
            self.history_file,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    def save(self, data):

        with open(
            self.history_file,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )