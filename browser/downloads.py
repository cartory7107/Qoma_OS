"""Download Manager — track and manage file downloads using Python stdlib."""

from __future__ import annotations

import logging
import subprocess
import sys
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

logger = logging.getLogger(__name__)

# Status constants
STATUS_PENDING = "pending"
STATUS_COMPLETED = "completed"
STATUS_FAILED = "failed"
STATUS_CANCELLED = "cancelled"


class DownloadManager:
    """Track downloads with status, retry, and cancellation support.

    Downloads are performed in background threads using ``urllib`` (not
    Playwright) so the browser remains responsive.
    """

    def __init__(self, default_save_dir: str | Path | None = None) -> None:
        self._save_dir = Path(default_save_dir) if default_save_dir else Path.cwd() / "downloads"
        self._save_dir.mkdir(parents=True, exist_ok=True)
        self._download_history: list[dict] = []
        self._active_threads: dict[str, threading.Thread] = {}

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    @staticmethod
    def _new_id() -> str:
        return uuid.uuid4().hex[:12]

    def _record(
        self,
        download_id: str,
        url: str,
        save_path: Path,
        status: str,
        size: int = 0,
        error: Optional[str] = None,
    ) -> dict:
        """Create or update an entry in the download history."""
        now = datetime.now(timezone.utc).isoformat()
        entry = {
            "id": download_id,
            "url": url,
            "save_path": str(save_path),
            "status": status,
            "size": size,
            "error": error,
            "started_at": now,
            "completed_at": now if status in (STATUS_COMPLETED, STATUS_FAILED, STATUS_CANCELLED) else None,
        }
        # Update existing entry if present
        for i, existing in enumerate(self._download_history):
            if existing["id"] == download_id:
                entry["started_at"] = existing.get("started_at", now)
                self._download_history[i] = entry
                return entry
        self._download_history.append(entry)
        return entry

    def _download_worker(self, download_id: str, url: str, save_path: Path) -> None:
        """Background thread that performs the actual download."""
        try:
            req = Request(url, headers={"User-Agent": "QomaOS-Browser/1.0"})
            with urlopen(req, timeout=60) as resp:
                total = int(resp.headers.get("Content-Length", 0))
                save_path.parent.mkdir(parents=True, exist_ok=True)
                downloaded = 0
                with open(save_path, "wb") as fh:
                    while True:
                        chunk = resp.read(8192)
                        if not chunk:
                            break
                        fh.write(chunk)
                        downloaded += len(chunk)
                self._record(download_id, url, save_path, STATUS_COMPLETED, size=downloaded)
                logger.info("Download '%s' completed (%d bytes).", download_id, downloaded)
        except HTTPError as exc:
            self._record(download_id, url, save_path, STATUS_FAILED, error=f"HTTP {exc.code}")
            logger.error("Download '%s' failed (HTTP %s).", download_id, exc.code)
        except URLError as exc:
            self._record(download_id, url, save_path, STATUS_FAILED, error=str(exc.reason))
            logger.error("Download '%s' failed (URL error): %s", download_id, exc.reason)
        except Exception as exc:
            self._record(download_id, url, save_path, STATUS_FAILED, error=str(exc))
            logger.error("Download '%s' failed: %s", download_id, exc)
        finally:
            self._active_threads.pop(download_id, None)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start_download(self, url: str, save_path: str | Path | None = None) -> str:
        """Begin downloading *url* in a background thread.

        Returns the *download_id* assigned to this download.
        """
        download_id = self._new_id()
        dest = Path(save_path) if save_path else self._save_dir / url.rsplit("/", 1)[-1]
        self._record(download_id, url, dest, STATUS_PENDING)
        thread = threading.Thread(
            target=self._download_worker,
            args=(download_id, url, dest),
            daemon=True,
        )
        self._active_threads[download_id] = thread
        thread.start()
        logger.info("Download '%s' started → %s", download_id, url)
        return download_id

    def get_downloads(self) -> list[dict]:
        """Return the full download history (newest first)."""
        return list(reversed(self._download_history))

    def get_download_status(self, download_id: str) -> Optional[dict]:
        """Return the status dict for a specific download, or ``None``."""
        for entry in self._download_history:
            if entry["id"] == download_id:
                return entry
        logger.debug("Download '%s' not found.", download_id)
        return None

    def cancel_download(self, download_id: str) -> bool:
        """Cancel a pending download.

        Returns ``True`` if a thread was found and the download was marked
        as cancelled.  Note: already-running urllib reads cannot be
        interrupted mid-stream, but the file will be removed.
        """
        thread = self._active_threads.get(download_id)
        if thread is None or not thread.is_alive():
            logger.info("Download '%s' is not active — nothing to cancel.", download_id)
            return False

        # Mark as cancelled
        entry = self.get_download_status(download_id)
        if entry:
            entry["status"] = STATUS_CANCELLED
            entry["completed_at"] = datetime.now(timezone.utc).isoformat()
            # Try to remove partial file
            try:
                Path(entry["save_path"]).unlink(missing_ok=True)
            except OSError:
                pass

        logger.info("Download '%s' cancelled.", download_id)
        return True

    def retry_download(self, download_id: str) -> Optional[str]:
        """Retry a failed download.

        Returns a **new** download_id, or ``None`` if the original download
        was not in a failed state.
        """
        entry = self.get_download_status(download_id)
        if not entry or entry["status"] != STATUS_FAILED:
            logger.info("Download '%s' cannot be retried (status=%s).", download_id, entry["status"] if entry else "missing")
            return None

        new_id = self.start_download(entry["url"], entry["save_path"])
        logger.info("Retry of '%s' started as '%s'.", download_id, new_id)
        return new_id

    def open_download_folder(self) -> bool:
        """Open the default download directory with the system file manager.

        Returns ``True`` on success.
        """
        try:
            path = str(self._save_dir.resolve())
            if sys.platform == "win32":
                subprocess.run(["explorer", path], check=False)
            elif sys.platform == "darwin":
                subprocess.run(["open", path], check=False)
            else:
                subprocess.run(["xdg-open", path], check=False)
            logger.info("Opened download folder: %s", path)
            return True
        except Exception as exc:
            logger.error("Failed to open download folder: %s", exc)
            return False