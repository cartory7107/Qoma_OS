"""Command history persistence for Qoma OS terminal module."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_MAX_ENTRIES = 500
_DEFAULT_EXPORT_NAME = "terminal_history.json"


class CommandHistory:
    """Records and persists command execution history.

    Entries are kept in memory and optionally flushed to a JSON file
    in the ``memory/`` directory relative to the project root.

    Args:
        storage_dir: Directory that holds the history JSON file.
            Defaults to ``memory/`` next to this file's parent tree.
    """

    def __init__(self, storage_dir: Optional[str] = None) -> None:
        if storage_dir:
            self._file_path = Path(storage_dir) / _DEFAULT_EXPORT_NAME
        else:
            self._file_path = (
                Path(__file__).resolve().parent.parent / "memory" / _DEFAULT_EXPORT_NAME
            )
        self._entries: list[dict] = []
        self._load()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add(self, command: str, result_summary: str = "") -> None:
        """Append a new history entry.

        Args:
            command: The command string that was executed.
            result_summary: Short description of the result (e.g. exit code).
        """
        entry = {
            "command": command,
            "summary": result_summary,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self._entries.append(entry)
        self._trim()
        self._persist()
        logger.debug("History entry added: %s", command)

    def get_recent(self, limit: int = 50) -> list[dict]:
        """Return the most recent *limit* entries, newest first.

        Args:
            limit: Maximum number of entries to return.

        Returns:
            List of history entry dicts.
        """
        return list(reversed(self._entries[-limit:]))

    def search(self, query: str) -> list[dict]:
        """Search history entries by substring match.

        Args:
            query: Case-insensitive substring to look for in commands.

        Returns:
            Matching entries ordered newest-first.
        """
        query_lower = query.lower()
        matches = [
            e for e in self._entries if query_lower in e["command"].lower()
        ]
        return list(reversed(matches))

    def clear(self) -> None:
        """Remove all history entries."""
        self._entries.clear()
        self._persist()
        logger.info("Command history cleared.")

    def export(self, file_path: str) -> str:
        """Write the full history to a JSON file.

        Args:
            file_path: Destination path for the export.

        Returns:
            The absolute path of the written file.
        """
        target = Path(file_path).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(self._entries, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        logger.info("History exported to %s", target)
        return str(target)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _trim(self) -> None:
        """Discard oldest entries when the buffer exceeds ``_MAX_ENTRIES``."""
        if len(self._entries) > _MAX_ENTRIES:
            self._entries = self._entries[-_MAX_ENTRIES:]

    def _persist(self) -> None:
        """Flush current entries to the default storage file."""
        try:
            self._file_path.parent.mkdir(parents=True, exist_ok=True)
            self._file_path.write_text(
                json.dumps(self._entries, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            logger.warning("Failed to persist history: %s", exc)

    def _load(self) -> None:
        """Load entries from the default storage file on start-up."""
        if not self._file_path.exists():
            return
        try:
            data = json.loads(self._file_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self._entries = data[-_MAX_ENTRIES:]
                logger.info("Loaded %d history entries.", len(self._entries))
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to load history: %s", exc)
            self._entries = []