"""Safe-trash manager for Qoma OS — move files to .qoma_trash instead of deleting."""

from __future__ import annotations

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

_TRASH_DIR_NAME = ".qoma_trash"
_METADATA_FILE = "metadata.json"


class TrashManager:
    """Move files to a trash directory instead of permanently deleting them.

    The trash directory is created at the location of the first trashed file's
    parent, or can be configured via ``trash_base``.

    Args:
        trash_base: Root directory that holds the ``.qoma_trash`` folder.
            Defaults to the current working directory.
    """

    def __init__(self, trash_base: Optional[str] = None) -> None:
        self._base = Path(trash_base) if trash_base else Path.cwd()
        self._trash_dir = self._base / _TRASH_DIR_NAME
        self._metadata_path = self._trash_dir / _METADATA_FILE
        self._ensure_trash_dir()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def trash(self, path: str) -> str:
        """Move a file or directory into the trash.

        Args:
            path: Path to the file/directory to trash.

        Returns:
            The trash destination path as a string.

        Raises:
            FileNotFoundError: If *path* does not exist.
        """
        src = Path(path).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Cannot trash — not found: {src}")

        self._ensure_trash_dir()

        # Build a unique trash name to avoid collisions
        trash_name = src.name
        dest = self._trash_dir / trash_name
        counter = 1
        while dest.exists():
            stem = src.stem if src.is_file() else src.name
            suffix = src.suffix if src.is_file() else ""
            trash_name = f"{stem}_{counter}{suffix}"
            dest = self._trash_dir / trash_name
            counter += 1

        shutil.move(str(src), str(dest))

        # Record metadata
        self._add_metadata(str(src), str(dest))

        logger.info("Trashed %s → %s", src, dest)
        return str(dest)

    def restore(self, original_path: str, trash_path: Optional[str] = None) -> str:
        """Restore a trashed file to its original location.

        Args:
            original_path: The original path the file was at before trashing.
            trash_path: Explicit trash path. If None, looked up from metadata.

        Returns:
            The restored file's path.

        Raises:
            FileNotFoundError: If the trashed file cannot be located.
        """
        metadata = self._load_metadata()

        resolved_trash_path: Optional[str] = trash_path
        if trash_path is None:
            for entry in metadata:
                if entry["original_path"] == str(Path(original_path).resolve()):
                    resolved_trash_path = entry["trash_path"]
                    break

        if resolved_trash_path is None:
            raise FileNotFoundError(
                f"Cannot find trashed entry for: {original_path}"
            )

        src = Path(resolved_trash_path)
        if not src.exists():
            raise FileNotFoundError(f"Trashed file missing: {src}")

        dest = Path(original_path).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))

        # Remove metadata entry
        self._remove_metadata(resolved_trash_path)

        logger.info("Restored %s → %s", src, dest)
        return str(dest)

    def list_trash(self) -> list[dict[str, str]]:
        """List all entries currently in the trash.

        Returns:
            List of dicts with keys: original_path, trash_path, trashed_at, size.
        """
        metadata = self._load_metadata()
        results: list[dict[str, str]] = []
        for entry in metadata:
            trash_p = Path(entry["trash_path"])
            info: dict[str, str] = {
                "original_path": entry["original_path"],
                "trash_path": entry["trash_path"],
                "trashed_at": entry.get("trashed_at", ""),
                "size": "",
            }
            try:
                if trash_p.exists():
                    info["size"] = str(trash_p.stat().st_size)
            except OSError:
                pass
            results.append(info)
        return results

    def empty_trash(self) -> str:
        """Permanently delete all files in the trash directory.

        Returns:
            A summary message.
        """
        count = 0
        if self._trash_dir.exists():
            for item in self._trash_dir.iterdir():
                if item.name == _METADATA_FILE:
                    continue
                try:
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()
                    count += 1
                except OSError as exc:
                    logger.warning("Failed to delete %s: %s", item, exc)

        # Reset metadata
        self._save_metadata([])
        msg = f"Trash emptied — {count} item(s) permanently deleted."
        logger.info(msg)
        return msg

    def permanent_delete(self, path: str) -> str:
        """Permanently delete a file or directory (bypass trash).

        Args:
            path: Path to delete.

        Returns:
            Confirmation message.
        """
        p = Path(path).resolve()
        if not p.exists():
            raise FileNotFoundError(f"Not found: {p}")

        if p.is_dir():
            shutil.rmtree(p)
        else:
            p.unlink()

        logger.info("Permanently deleted: %s", p)
        return f"Permanently deleted: {p}"

    # ------------------------------------------------------------------
    # Metadata helpers
    # ------------------------------------------------------------------

    def _ensure_trash_dir(self) -> None:
        self._trash_dir.mkdir(parents=True, exist_ok=True)

    def _load_metadata(self) -> list[dict[str, str]]:
        if not self._metadata_path.exists():
            return []
        try:
            return json.loads(self._metadata_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def _save_metadata(self, data: list[dict[str, str]]) -> None:
        self._metadata_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def _add_metadata(self, original: str, trash: str) -> None:
        meta = self._load_metadata()
        meta.append({
            "original_path": original,
            "trash_path": trash,
            "trashed_at": datetime.now(timezone.utc).isoformat(),
        })
        self._save_metadata(meta)

    def _remove_metadata(self, trash_path: str) -> None:
        meta = self._load_metadata()
        meta = [e for e in meta if e["trash_path"] != trash_path]
        self._save_metadata(meta)