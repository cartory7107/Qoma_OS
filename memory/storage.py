import logging
from pathlib import Path

import json

logger = logging.getLogger(__name__)


class Storage:

    def __init__(self, file_path: str | Path | None = None):
        """Initialize storage with an optional custom path.

        Args:
            file_path: Path to the JSON storage file.
                       Defaults to memory/history.json relative to project root.
        """
        if file_path is None:
            base = Path(__file__).resolve().parent
            file_path = base / "history.json"
        else:
            file_path = Path(file_path)

        file_path.parent.mkdir(parents=True, exist_ok=True)

        self.history_file = file_path

        if not self.history_file.exists():
            self.history_file.write_text(
                "[]",
                encoding="utf-8"
            )

    def load(self) -> list[dict]:
        """Load conversation history from disk.

        Returns:
            List of message dicts with 'role' and 'content' keys.
        """
        try:
            with open(
                self.history_file,
                "r",
                encoding="utf-8"
            ) as file:
                return json.load(file)
        except (json.JSONDecodeError, IOError) as error:
            logger.error("Failed to load history: %s", error)
            return []

    def save(self, data: list[dict]) -> None:
        """Save conversation history to disk.

        Args:
            data: List of message dicts to persist.
        """
        try:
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
        except IOError as error:
            logger.error("Failed to save history: %s", error)