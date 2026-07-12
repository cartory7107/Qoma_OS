"""Tab Manager — safe wrappers around Playwright browser-context pages."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Optional, Union

if TYPE_CHECKING:
    from playwright.sync_api import BrowserContext, Page

logger = logging.getLogger(__name__)


class TabManager:
    """Manage browser tabs (pages) inside a Playwright ``BrowserContext``.

    Every public method is defensive: errors are caught, logged, and a
    sensible fallback is returned so callers never need to wrap calls in
    try/except for routine operations.
    """

    def __init__(self, context: BrowserContext) -> None:
        self._context = context

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _pages(self) -> list[Page]:
        """Return the current list of open pages."""
        return self._context.pages

    def _resolve_index(self, index_or_page: Union[int, Page]) -> int:
        """Turn an *int* or *Page* into a valid list index.

        Raises ``ValueError`` when the page cannot be found.
        """
        pages = self._pages()
        if isinstance(index_or_page, int):
            if -len(pages) <= index_or_page < len(pages):
                return index_or_page
            raise IndexError(f"Tab index {index_or_page} out of range (0–{len(pages) - 1}).")
        # It's a Page object — find its position
        try:
            return pages.index(index_or_page)
        except ValueError:
            raise ValueError("The given Page object does not belong to this context.") from None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def open_tab(self, url: str) -> Optional[Page]:
        """Open a new tab and navigate to *url*.

        Returns the new ``Page``, or ``None`` on failure.
        """
        try:
            page = self._context.new_page()
            page.goto(url)
            logger.info("Opened new tab → %s", url)
            return page
        except Exception as exc:
            logger.error("Failed to open tab at '%s': %s", url, exc)
            return None

    def close_tab(self, index_or_page: Union[int, Page]) -> bool:
        """Close the tab identified by *index_or_page*.

        Returns ``True`` on success, ``False`` on failure.
        """
        try:
            idx = self._resolve_index(index_or_page)
            page = self._pages()[idx]
            page.close()
            logger.info("Closed tab at index %d.", idx)
            return True
        except Exception as exc:
            logger.error("Failed to close tab: %s", exc)
            return False

    def switch_tab(self, index: int) -> Optional[Page]:
        """Bring the tab at *index* to the foreground.

        Returns the ``Page`` on success, ``None`` otherwise.
        """
        try:
            page = self._pages()[index]
            page.bring_to_front()
            logger.info("Switched to tab at index %d.", index)
            return page
        except Exception as exc:
            logger.error("Failed to switch to tab %d: %s", index, exc)
            return None

    def get_current_tab(self) -> Optional[Page]:
        """Return the currently active (foreground) tab, or ``None``."""
        try:
            # pages are ordered by creation; the last one Playwright
            # considers active is typically the one returned by the
            # context's internal tracking.
            for page in reversed(self._pages()):
                # A page that has been closed raises on property access.
                try:
                    _ = page.url
                    return page
                except Exception:
                    continue
            return None
        except Exception as exc:
            logger.error("Failed to determine current tab: %s", exc)
            return None

    def list_tabs(self) -> list[dict[str, str]]:
        """Return a summary list of all open tabs.

        Each entry contains ``title`` and ``url``. Tabs that cannot be
        queried return placeholder values.
        """
        tabs: list[dict[str, str]] = []
        try:
            for i, page in enumerate(self._pages()):
                try:
                    title = page.title()
                    url = page.url
                except Exception:
                    title = "<unavailable>"
                    url = "<unavailable>"
                tabs.append({"index": str(i), "title": title, "url": url})
        except Exception as exc:
            logger.error("Failed to list tabs: %s", exc)
        return tabs

    def get_tab_title(self, index: int) -> Optional[str]:
        """Return the title of the tab at *index*, or ``None``."""
        try:
            return self._pages()[index].title()
        except Exception as exc:
            logger.error("Failed to get title for tab %d: %s", index, exc)
            return None

    def get_tab_url(self, index: int) -> Optional[str]:
        """Return the URL of the tab at *index*, or ``None``."""
        try:
            return self._pages()[index].url
        except Exception as exc:
            logger.error("Failed to get URL for tab %d: %s", index, exc)
            return None

    def reload_tab(self, index: int) -> bool:
        """Reload the tab at *index*. Returns ``True`` on success."""
        try:
            self._pages()[index].reload()
            logger.info("Reloaded tab at index %d.", index)
            return True
        except Exception as exc:
            logger.error("Failed to reload tab %d: %s", index, exc)
            return False

    def duplicate_tab(self, index: int) -> Optional[Page]:
        """Duplicate the tab at *index* by opening its URL in a new tab.

        Returns the new ``Page``, or ``None`` on failure.
        """
        try:
            url = self._pages()[index].url
            return self.open_tab(url)
        except Exception as exc:
            logger.error("Failed to duplicate tab %d: %s", index, exc)
            return None

    def close_all_tabs(self) -> int:
        """Close every tab in the context.

        Returns the number of tabs that were successfully closed.
        """
        closed = 0
        pages = list(self._pages())  # snapshot so mutation is safe
        for page in pages:
            try:
                page.close()
                closed += 1
            except Exception as exc:
                logger.warning("Could not close a tab during close_all: %s", exc)
        logger.info("Closed %d tab(s).", closed)
        return closed

    def count_tabs(self) -> int:
        """Return the number of currently open tabs."""
        try:
            return len(self._pages())
        except Exception as exc:
            logger.error("Failed to count tabs: %s", exc)
            return 0