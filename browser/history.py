"""Browser History Tracker — record, query, and persist browsing history."""

from __future__ import annotations

import json
import logging
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

_DEFAULT_STORAGE = Path.home() / ".qoma_os" / "browser_history.json"


class BrowserHistory:
    """Track visited URLs with title, timestamp, and visit duration.

    History is persisted to a JSON file after every visit so data is
    never lost even on a crash.
    """

    def __init__(self, storage_path: str | Path | None = None) -> None:
        self._storage = Path(storage_path) if storage_path else _DEFAULT_STORAGE
        self._history: list[dict] = self._load()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _load(self) -> list[dict]:
        """Read history from disk, returning an empty list on any error."""
        try:
            if self._storage.exists():
                data = json.loads(self._storage.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return data
                logger.warning("History file does not contain a list — starting fresh.")
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Could not load history from '%s': %s", self._storage, exc)
        return []

    def _save(self) -> None:
        """Write the current in-memory history to disk."""
        try:
            self._storage.parent.mkdir(parents=True, exist_ok=True)
            self._storage.write_text(
                json.dumps(self._history, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        except OSError as exc:
            logger.error("Failed to save history to '%s': %s", self._storage, exc)

    # ------------------------------------------------------------------
    # Recording
    # ------------------------------------------------------------------

    def record_visit(self, url: str, title: str = "", duration: float = 0.0) -> None:
        """Record a page visit and immediately persist to disk."""
        entry = {
            "url": url,
            "title": title or self._extract_domain(url),
            "visited_at": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": round(duration, 2),
        }
        self._history.append(entry)
        self._save()
        logger.debug("Recorded visit: %s", url)

    @staticmethod
    def _extract_domain(url: str) -> str:
        """Best-effort domain extraction for a title fallback."""
        try:
            return urlparse(url).netloc
        except Exception:
            return url

    # ------------------------------------------------------------------
    # Querying
    # ------------------------------------------------------------------

    def get_history(self, limit: int = 50) -> list[dict]:
        """Return the most recent *limit* entries (newest first)."""
        return list(reversed(self._history[-limit:]))

    def search_history(self, query: str, limit: int = 50) -> list[dict]:
        """Return history entries whose URL or title contains *query*.

        Matching is case-insensitive.
        """
        q = query.lower()
        matched = [
            e for e in self._history
            if q in e.get("url", "").lower() or q in e.get("title", "").lower()
        ]
        return list(reversed(matched[-limit:]))

    def get_most_visited(self, limit: int = 10) -> list[dict]:
        """Return the top *limit* URLs by visit count (newest first for ties)."""
        counter: Counter = Counter()
        latest: dict[str, dict] = {}

        for entry in self._history:
            url = entry.get("url", "")
            counter[url] += 1
            latest[url] = entry  # keeps the most recent entry seen

        top_urls = [url for url, _ in counter.most_common(limit)]
        result: list[dict] = []
        for url in top_urls:
            entry = latest[url].copy()
            entry["visit_count"] = counter[url]
            result.append(entry)
        return result

    # ------------------------------------------------------------------
    # Management
    # ------------------------------------------------------------------

    def clear_history(self) -> int:
        """Erase all history.

        Returns the number of entries that were removed.
        """
        count = len(self._history)
        self._history.clear()
        self._save()
        logger.info("Cleared %d history entry(ies).", count)
        return count

    def export_history(self, file_path: str | Path) -> bool:
        """Write the full history to a JSON file at *file_path*.

        Returns ``True`` on success.
        """
        path = Path(file_path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps(self._history, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            logger.info("Exported %d history entries to %s.", len(self._history), path)
            return True
        except OSError as exc:
            logger.error("Failed to export history to '%s': %s", path, exc)
            return False

    @property
    def count(self) -> int:
        """Total number of recorded visits."""
        return len(self._history)