"""Browser Error Recovery — detect and recover from common browser failures."""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from playwright.sync_api import Page

logger = logging.getLogger(__name__)


class BrowserRecovery:
    """Attempt to recover a Playwright ``Page`` from common failure modes.

    Every recovery method returns ``True`` on success and ``False`` when
    the error is beyond repair.  All attempts are logged.
    """

    def __init__(self, max_retries: int = 3, backoff_factor: float = 1.0) -> None:
        self._max_retries = max_retries
        self._backoff = backoff_factor

    # ------------------------------------------------------------------
    # Public recovery methods
    # ------------------------------------------------------------------

    def recover_page_crash(self, page: Page) -> bool:
        """Recover a page that has crashed (e.g. renderer process died).

        Strategy: reload the page.  If the page object itself is broken,
        attempt ``page.reload()`` with a fallback to ``page.goto()``.
        """
        logger.info("Attempting crash recovery (max %d retries).", self._max_retries)
        for attempt in range(1, self._max_retries + 1):
            try:
                page.reload(wait_until="domcontentloaded", timeout=10_000)
                logger.info("Crash recovery succeeded on attempt %d.", attempt)
                return True
            except Exception as exc:
                logger.warning(
                    "Crash recovery attempt %d/%d failed: %s",
                    attempt, self._max_retries, exc,
                )
                self._backoff_sleep(attempt)
                # Fallback: try navigating to the current URL directly
                try:
                    url = page.url
                    if url and url != "about:blank":
                        page.goto(url, wait_until="domcontentloaded", timeout=10_000)
                        logger.info("Crash recovery (goto fallback) succeeded on attempt %d.", attempt)
                        return True
                except Exception as inner_exc:
                    logger.debug("Goto fallback failed: %s", inner_exc)
        logger.error("Crash recovery exhausted all retries.")
        return False

    def recover_timeout(self, page: Page) -> bool:
        """Recover from a navigation or operation timeout.

        Strategy: check if the page is still responsive by evaluating a
        trivial expression, then optionally reload.
        """
        logger.info("Attempting timeout recovery (max %d retries).", self._max_retries)
        for attempt in range(1, self._max_retries + 1):
            try:
                # A lightweight heartbeat — if this works, the page is alive.
                page.evaluate("1 + 1", timeout=5_000)
                logger.info("Timeout recovery: page is responsive (attempt %d).", attempt)
                return True
            except Exception:
                logger.warning(
                    "Timeout recovery: page unresponsive on attempt %d/%d.",
                    attempt, self._max_retries,
                )
                self._backoff_sleep(attempt)
                try:
                    page.reload(wait_until="domcontentloaded", timeout=15_000)
                    logger.info("Timeout recovery: reload succeeded on attempt %d.", attempt)
                    return True
                except Exception as exc:
                    logger.debug("Timeout recovery reload failed: %s", exc)
        logger.error("Timeout recovery exhausted all retries.")
        return False

    def recover_navigation(self, page: Page) -> bool:
        """Recover from a navigation failure (e.g. DNS error, connection refused).

        Strategy: wait briefly for the network, then retry navigation.
        """
        logger.info("Attempting navigation recovery (max %d retries).", self._max_retries)
        url: Optional[str] = None
        try:
            url = page.url
        except Exception:
            pass

        if not url or url == "about:blank":
            logger.error("Navigation recovery: no valid URL to retry.")
            return False

        for attempt in range(1, self._max_retries + 1):
            try:
                page.goto(url, wait_until="domcontentloaded", timeout=15_000)
                logger.info("Navigation recovery succeeded on attempt %d.", attempt)
                return True
            except Exception as exc:
                logger.warning(
                    "Navigation recovery attempt %d/%d failed: %s",
                    attempt, self._max_retries, exc,
                )
                self._backoff_sleep(attempt)
        logger.error("Navigation recovery exhausted all retries.")
        return False

    # ------------------------------------------------------------------
    # Classification helpers
    # ------------------------------------------------------------------

    def is_recoverable(self, error: Exception) -> bool:
        """Return ``True`` if *error* looks like something we can recover from.

        Non-recoverable examples include intentional browser closures,
        cancelled operations, and context disposal.
        """
        msg = str(error).lower()
        # Definitely non-recoverable
        if "browser has been closed" in msg:
            logger.debug("Error is non-recoverable: browser closed.")
            return False
        if "context has been closed" in msg:
            logger.debug("Error is non-recoverable: context closed.")
            return False
        if "target closed" in msg:
            logger.debug("Error is non-recoverable: target closed.")
            return False
        # Likely recoverable
        if any(keyword in msg for keyword in (
            "timeout", "navigation", "net::err_", "crash",
            "connection", "refused", "reset", "dns",
        )):
            logger.debug("Error appears recoverable: %s", msg[:120])
            return True
        logger.debug("Error classification unknown — assuming non-recoverable.")
        return False

    def get_recovery_action(self, error_type: str) -> str:
        """Map a human-readable *error_type* to a recommended recovery method.

        Recognised types (case-insensitive): ``crash``, ``timeout``,
        ``navigation``, ``connection``.
        """
        mapping: dict[str, str] = {
            "crash": "recover_page_crash",
            "timeout": "recover_timeout",
            "navigation": "recover_navigation",
            "connection": "recover_navigation",
        }
        action = mapping.get(error_type.lower())
        if action:
            logger.info("Recovery action for '%s': %s().", error_type, action)
        else:
            logger.warning("No known recovery action for error type '%s'.", error_type)
        return action or ""

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _backoff_sleep(self, attempt: int) -> None:
        """Sleep with exponential backoff after *attempt* number."""
        seconds = self._backoff * (2 ** (attempt - 1))
        logger.debug("Backing off for %.1fs before retry.", seconds)
        time.sleep(seconds)