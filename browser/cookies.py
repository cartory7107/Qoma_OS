"""Cookie Manager — read, write, import, and export cookies via Playwright."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext

logger = logging.getLogger(__name__)


class CookieManager:
    """Manage cookies through a Playwright ``BrowserContext``.

    Security note: cookie **values** are never logged or included in
    human-readable output.  Only names, domains, and metadata are logged.
    """

    def __init__(self, context: BrowserContext) -> None:
        self._context = context

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def get_cookies(self, url: Optional[str] = None) -> list[dict]:
        """Return cookies, optionally filtered by *url*.

        Returns a list of cookie dicts (``name``, ``value``, ``domain``,
        ``path``, …).  **Sensitive values are included in the return
        value** so callers can use them programmatically — they are simply
        never logged.
        """
        try:
            if url:
                cookies = self._context.cookies(url)
            else:
                cookies = self._context.cookies()
            # Log only metadata, never values
            for c in cookies:
                logger.debug("Cookie: name=%s domain=%s", c.get("name"), c.get("domain"))
            return cookies
        except Exception as exc:
            logger.error("Failed to retrieve cookies: %s", exc)
            return []

    def get_cookie(self, name: str) -> Optional[dict]:
        """Return the first cookie whose name matches *name*, or ``None``."""
        for cookie in self.get_cookies():
            if cookie.get("name") == name:
                return cookie
        logger.debug("Cookie '%s' not found.", name)
        return None

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def set_cookie(
        self,
        name: str,
        value: str,
        domain: str,
        path: str = "/",
        **kwargs: object,
    ) -> bool:
        """Add or update a cookie.

        Extra keyword arguments (e.g. ``expires``, ``httpOnly``,
        ``secure``, ``sameSite``) are forwarded to Playwright.

        Returns ``True`` on success.
        """
        cookie: dict[str, object] = {
            "name": name,
            "value": value,
            "domain": domain,
            "path": path,
        }
        cookie.update(kwargs)
        try:
            self._context.add_cookies([cookie])
            logger.info("Set cookie: name=%s domain=%s", name, domain)
            return True
        except Exception as exc:
            logger.error("Failed to set cookie '%s': %s", name, exc)
            return False

    # ------------------------------------------------------------------
    # Delete
    # ------------------------------------------------------------------

    def delete_cookie(self, name: str) -> bool:
        """Delete all cookies whose name matches *name*.

        Returns ``True`` if at least one cookie was removed.
        """
        try:
            cookies = self._context.cookies()
            to_remove = [c for c in cookies if c.get("name") == name]
            if not to_remove:
                logger.debug("No cookie named '%s' to delete.", name)
                return False
            # Playwright's remove_cookies expects name+domain+path to match.
            self._context.clear_cookies()
            remaining = [c for c in cookies if c.get("name") != name]
            if remaining:
                self._context.add_cookies(remaining)
            logger.info("Deleted %d cookie(s) named '%s'.", len(to_remove), name)
            return True
        except Exception as exc:
            logger.error("Failed to delete cookie '%s': %s", name, exc)
            return False

    def clear_cookies(self) -> bool:
        """Remove all cookies from the context.

        Returns ``True`` on success.
        """
        try:
            self._context.clear_cookies()
            logger.info("All cookies cleared.")
            return True
        except Exception as exc:
            logger.error("Failed to clear cookies: %s", exc)
            return False

    # ------------------------------------------------------------------
    # Import / Export
    # ------------------------------------------------------------------

    def export_cookies(self, file_path: str | Path) -> bool:
        """Write all cookies to a JSON file.

        Cookie values are written to disk so they can be re-imported.
        Returns ``True`` on success.
        """
        path = Path(file_path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            cookies = self.get_cookies()
            path.write_text(json.dumps(cookies, indent=2), encoding="utf-8")
            logger.info("Exported %d cookie(s) to %s.", len(cookies), path)
            return True
        except Exception as exc:
            logger.error("Failed to export cookies to '%s': %s", path, exc)
            return False

    def import_cookies(self, file_path: str | Path) -> int:
        """Load cookies from a JSON file into the context.

        Returns the number of cookies successfully imported (0 on failure).
        """
        path = Path(file_path)
        try:
            if not path.exists():
                logger.error("Cookie file not found: %s", path)
                return 0
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data, list):
                logger.error("Cookie file '%s' does not contain a JSON list.", path)
                return 0
            self._context.add_cookies(data)
            logger.info("Imported %d cookie(s) from %s.", len(data), path)
            return len(data)
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to import cookies from '%s': %s", path, exc)
            return 0