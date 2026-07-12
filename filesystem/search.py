"""Advanced filesystem search engine for Qoma OS."""

from __future__ import annotations

import logging
import re
import stat
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class SearchEngine:
    """High-level file search with multiple strategies.

    All search methods return a list of dicts, each containing:
    ``path``, ``name``, ``size`` (bytes), ``modified`` (ISO 8601).

    Args:
        skip_hidden: Whether to skip files/dirs starting with ``.`` (default True).
    """

    def __init__(self, skip_hidden: bool = True) -> None:
        self.skip_hidden = skip_hidden

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _should_skip(self, path: Path) -> bool:
        """Return True if the path should be excluded from results."""
        if not self.skip_hidden:
            return False
        return any(part.startswith(".") for part in path.parts)

    def _make_result(self, p: Path) -> dict:
        """Build a standard result dict from a Path."""
        try:
            st = p.stat()
            size = st.st_size
            modified = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat()
        except OSError:
            size = 0
            modified = ""
        return {
            "path": str(p),
            "name": p.name,
            "size": size,
            "modified": modified,
        }

    # ------------------------------------------------------------------
    # Public search methods
    # ------------------------------------------------------------------

    def search_by_name(
        self,
        root: str,
        pattern: str,
        case_sensitive: bool = False,
    ) -> list[dict]:
        """Find files/dirs whose name matches *pattern*.

        Args:
            root: Directory to search recursively.
            pattern: Glob-style pattern (e.g. ``"*.py"``) or plain substring.
            case_sensitive: Whether the match is case-sensitive.

        Returns:
            List of result dicts.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            logger.warning("search_by_name: root is not a directory — %s", root)
            return []

        results: list[dict] = []
        flags = 0 if case_sensitive else re.IGNORECASE
        # If pattern doesn't contain glob chars, treat as substring
        is_glob = any(ch in pattern for ch in "*?[]")
        if is_glob:
            regex = re.compile(re.escape(pattern).replace(r"\*", ".*").replace(r"\?", "."), flags)
        else:
            regex = re.compile(re.escape(pattern), flags)

        for item in root_path.rglob("*"):
            if self._should_skip(item):
                continue
            if regex.search(item.name):
                results.append(self._make_result(item))

        logger.info("search_by_name '%s' in %s → %d results", pattern, root, len(results))
        return results

    def search_by_content(
        self,
        root: str,
        keyword: str,
        case_sensitive: bool = False,
        max_results: int = 100,
    ) -> list[dict]:
        """Search file contents for a keyword substring.

        Args:
            root: Directory to search recursively.
            keyword: Text to look for inside files.
            case_sensitive: Whether the match is case-sensitive.
            max_results: Stop after this many matches.

        Returns:
            List of result dicts for files containing the keyword.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            return []

        results: list[dict] = []
        flags = 0 if case_sensitive else re.IGNORECASE
        pattern = re.compile(re.escape(keyword), flags)

        for item in root_path.rglob("*"):
            if not item.is_file():
                continue
            if self._should_skip(item):
                continue
            if len(results) >= max_results:
                break

            try:
                text = item.read_text(encoding="utf-8", errors="ignore")
                if pattern.search(text):
                    results.append(self._make_result(item))
            except (OSError, PermissionError):
                continue

        logger.info(
            "search_by_content '%s' in %s → %d results", keyword, root, len(results)
        )
        return results

    def search_by_regex(
        self,
        root: str,
        pattern: str,
    ) -> list[dict]:
        """Search file names using a full regular expression.

        Args:
            root: Directory to search recursively.
            pattern: Python-compatible regex pattern for file names.

        Returns:
            List of result dicts.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            return []

        compiled = re.compile(pattern)
        results: list[dict] = []

        for item in root_path.rglob("*"):
            if self._should_skip(item):
                continue
            if compiled.search(item.name):
                results.append(self._make_result(item))

        logger.info("search_by_regex '%s' in %s → %d results", pattern, root, len(results))
        return results

    def search_by_extension(
        self,
        root: str,
        extension: str,
    ) -> list[dict]:
        """Find all files with a given extension.

        Args:
            root: Directory to search recursively.
            extension: File extension, with or without leading dot (e.g. ``".py"`` or ``"py"``).

        Returns:
            List of result dicts.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            return []

        if not extension.startswith("."):
            extension = f".{extension}"

        results: list[dict] = []
        for item in root_path.rglob(f"*{extension}"):
            if self._should_skip(item):
                continue
            if item.is_file():
                results.append(self._make_result(item))

        logger.info(
            "search_by_extension '%s' in %s → %d results", extension, root, len(results)
        )
        return results

    def search_by_size(
        self,
        root: str,
        min_bytes: int = 0,
        max_bytes: Optional[int] = None,
    ) -> list[dict]:
        """Find files within a size range.

        Args:
            root: Directory to search recursively.
            min_bytes: Minimum file size (inclusive). Default 0.
            max_bytes: Maximum file size (inclusive). None means unlimited.

        Returns:
            List of result dicts sorted by size ascending.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            return []

        results: list[dict] = []
        for item in root_path.rglob("*"):
            if not item.is_file():
                continue
            if self._should_skip(item):
                continue
            try:
                size = item.stat().st_size
            except OSError:
                continue
            if size < min_bytes:
                continue
            if max_bytes is not None and size > max_bytes:
                continue
            results.append(self._make_result(item))

        results.sort(key=lambda r: r["size"])
        logger.info(
            "search_by_size (%d–%s) in %s → %d results",
            min_bytes, max_bytes, root, len(results),
        )
        return results

    def search_recent(
        self,
        root: str,
        hours: float = 24,
    ) -> list[dict]:
        """Find files modified within the last *hours* hours.

        Args:
            root: Directory to search recursively.
            hours: How far back to look (default 24).

        Returns:
            List of result dicts sorted most-recently-modified first.
        """
        root_path = Path(root)
        if not root_path.is_dir():
            return []

        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        cutoff_ts = cutoff.timestamp()

        results: list[dict] = []
        for item in root_path.rglob("*"):
            if not item.is_file():
                continue
            if self._should_skip(item):
                continue
            try:
                mtime = item.stat().st_mtime
            except OSError:
                continue
            if mtime >= cutoff_ts:
                results.append(self._make_result(item))

        results.sort(key=lambda r: r["modified"], reverse=True)
        logger.info(
            "search_recent (%.1fh) in %s → %d results", hours, root, len(results)
        )
        return results