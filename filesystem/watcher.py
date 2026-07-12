"""File system change watcher for Qoma OS using watchdog."""

from __future__ import annotations

import logging
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from watchdog.observers import Observer
from watchdog.events import FileSystemEvent, FileSystemEventHandler

logger = logging.getLogger(__name__)

# Type alias for user-supplied callbacks.
ChangeCallback = Callable[[dict[str, Any]], None]


class _Handler(FileSystemEventHandler):
    """Internal watchdog event handler that records changes."""

    def __init__(
        self,
        callback: Optional[ChangeCallback],
        change_log: list[dict[str, Any]],
    ) -> None:
        super().__init__()
        self._callback = callback
        self._log = change_log

    def _record(self, event: FileSystemEvent, event_type: str) -> None:
        record: dict[str, Any] = {
            "event_type": event_type,
            "path": getattr(event, "dest_path", event.src_path) or event.src_path,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "size": None,
        }
        try:
            p = Path(record["path"])
            if p.exists() and p.is_file():
                record["size"] = p.stat().st_size
        except OSError:
            pass

        self._log.append(record)
        if self._callback is not None:
            try:
                self._callback(record)
            except Exception:
                logger.exception("Watcher callback error")

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._record(event, "created")

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._record(event, "modified")

    def on_deleted(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._record(event, "deleted")

    def on_moved(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            record: dict[str, Any] = {
                "event_type": "moved",
                "path": event.src_path,
                "dest_path": event.dest_path,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "size": None,
            }
            try:
                p = Path(record["dest_path"])
                if p.exists() and p.is_file():
                    record["size"] = p.stat().st_size
            except OSError:
                pass
            self._log.append(record)
            if self._callback is not None:
                try:
                    self._callback(record)
                except Exception:
                    logger.exception("Watcher callback error")


class FileSystemWatcher:
    """Monitors a directory for file-system changes via watchdog.

    The observer runs in a daemon thread so it does not block shutdown.

    Usage::

        watcher = FileSystemWatcher()
        watcher.start_watching("/tmp/project", lambda change: print(change))
        # ... later ...
        changes = watcher.get_changes()
        watcher.stop_watching()
    """

    def __init__(self) -> None:
        self._observer: Optional[Observer] = None
        self._changes: list[dict[str, Any]] = []
        self._lock: threading.Lock = threading.Lock()
        self._watching: bool = False
        self._watch_path: Optional[str] = None

    def start_watching(
        self,
        path: str,
        callback: Optional[ChangeCallback] = None,
    ) -> None:
        """Begin watching a directory for changes.

        If already watching, stops the previous watch first.

        Args:
            path: Directory path to monitor.
            callback: Optional function called on each change event.
        """
        self.stop_watching()

        watch_dir = Path(path).resolve()
        if not watch_dir.is_dir():
            raise ValueError(f"Not a directory: {path}")

        with self._lock:
            self._changes.clear()

        handler = _Handler(callback, self._changes)
        self._observer = Observer()
        self._observer.schedule(handler, str(watch_dir), recursive=True)
        self._observer.daemon = True

        observer_thread = threading.Thread(
            target=self._observer.start, daemon=True
        )
        observer_thread.start()

        self._watching = True
        self._watch_path = str(watch_dir)
        logger.info("FileSystemWatcher started on %s", watch_dir)

    def stop_watching(self) -> None:
        """Stop the observer and release resources."""
        if self._observer is not None:
            self._observer.stop()
            self._observer.join(timeout=5)
            self._observer = None
            logger.info("FileSystemWatcher stopped.")
        self._watching = False
        self._watch_path = None

    def get_changes(self) -> list[dict[str, Any]]:
        """Return a snapshot of recorded changes and clear the log.

        Returns:
            List of change record dicts.
        """
        with self._lock:
            snapshot = list(self._changes)
            self._changes.clear()
        return snapshot

    def is_watching(self) -> bool:
        """Check whether the watcher is currently active.

        Returns:
            True if an observer is running.
        """
        return self._watching and self._observer is not None and self._observer.is_alive()