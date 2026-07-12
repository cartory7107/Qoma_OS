"""Browser Agent — intelligent high-level browser operations."""

import logging
from browser.actions import BrowserActions
from browser.website_registry import WebsiteRegistry
from browser.history import BrowserHistory

logger = logging.getLogger(__name__)


class BrowserAgent:
    """High-level browser agent that understands natural language.

    Delegates to BrowserActions for low-level operations and
    uses WebsiteRegistry for smart URL resolution.

    Usage:
        agent = BrowserAgent()
        result = agent.execute("open youtube")
    """

    def __init__(self):
        self.actions = BrowserActions()
        self.registry = WebsiteRegistry.get_registry()
        self.history = BrowserHistory()

    def execute(self, command: str) -> str:
        """Execute a natural language browser command.

        Args:
            command: Natural language command.

        Returns:
            Result description string.
        """
        lower = command.lower().strip()

        # Open website
        if lower.startswith("open "):
            target = lower.replace("open ", "").strip()
            return self._open_target(target)

        # Search Google
        if lower.startswith("search google") or lower.startswith("google "):
            query = self._extract_query(lower, ["search google", "google"])
            return self._search_google(query)

        # Search YouTube
        if lower.startswith("search youtube") or lower.startswith("youtube "):
            query = self._extract_query(lower, ["search youtube", "youtube"])
            return self._search_youtube(query)

        # Generic search
        if lower.startswith("search "):
            query = lower.replace("search ", "").strip()
            return self._search_google(query)

        # Navigate
        if lower.startswith("go to ") or lower.startswith("navigate to "):
            target = self._extract_query(lower, ["go to", "navigate to"])
            return self._open_target(target)

        # Back / forward
        if lower in ("back", "go back"):
            return self._go_back()

        if lower in ("forward", "go forward"):
            return self._go_forward()

        # Screenshot
        if lower in ("screenshot", "take screenshot", "capture"):
            return self._take_screenshot()

        # Get page info
        if lower in ("page title", "get title", "what page"):
            return self._get_title()

        if lower in ("page url", "get url", "current url", "where am i"):
            return self._get_url()

        # Get page text
        if lower in ("page text", "read page", "get text", "extract text"):
            return self._get_text()

        # Close
        if lower in ("close browser", "close", "exit browser"):
            return self._close()

        # Fallback: try as website name
        url = self.registry.resolve(lower)
        if url:
            return self._open_url(url, name=lower)

        return f"Unknown browser command: {command}"

    def _open_target(self, target: str) -> str:
        """Open a website by name or URL."""
        # Check registry first
        url = self.registry.resolve(target)
        if url:
            return self._open_url(url, name=target)

        # Try as raw URL
        if target.startswith("http"):
            return self._open_url(target)

        # Try with https prefix
        return self._open_url(f"https://{target}")

    def _open_url(self, url: str, name: str = "") -> str:
        """Open URL and record in history."""
        try:
            self.actions.open_website(url)
            title = self.actions.get_title()
            self.history.record_visit(url, title)
            display = name or url
            logger.info("Opened: %s", display)
            return f"Opened: {display}"
        except Exception as error:
            return f"Failed to open '{url}': {error}"

    def _search_google(self, query: str) -> str:
        """Search Google."""
        if not query:
            return "Please provide a search query."
        try:
            self.actions.search_google(query)
            self.history.record_visit(
                f"https://www.google.com/search?q={query}",
                f"Google: {query}"
            )
            return f"Searched Google: {query}"
        except Exception as error:
            return f"Google search failed: {error}"

    def _search_youtube(self, query: str) -> str:
        """Search YouTube."""
        if not query:
            return "Please provide a search query."
        try:
            self.actions.search_youtube(query)
            self.history.record_visit(
                f"https://www.youtube.com/results?search_query={query}",
                f"YouTube: {query}"
            )
            return f"Searched YouTube: {query}"
        except Exception as error:
            return f"YouTube search failed: {error}"

    def _go_back(self) -> str:
        try:
            self.actions.manager.press("Alt+Left")
            return "Navigated back."
        except Exception as error:
            return f"Navigation failed: {error}"

    def _go_forward(self) -> str:
        try:
            self.actions.manager.press("Alt+Right")
            return "Navigated forward."
        except Exception as error:
            return f"Navigation failed: {error}"

    def _take_screenshot(self) -> str:
        try:
            path = self.actions.screenshot()
            return f"Screenshot saved: {path}"
        except Exception as error:
            return f"Screenshot failed: {error}"

    def _get_title(self) -> str:
        try:
            return f"Page title: {self.actions.get_title()}"
        except Exception as error:
            return f"Failed to get title: {error}"

    def _get_url(self) -> str:
        try:
            return f"Current URL: {self.actions.get_url()}"
        except Exception as error:
            return f"Failed to get URL: {error}"

    def _get_text(self) -> str:
        try:
            text = self.actions.get_page_text()
            # Truncate long pages
            if len(text) > 2000:
                text = text[:2000] + "\n... (truncated)"
            return text
        except Exception as error:
            return f"Failed to get page text: {error}"

    def _close(self) -> str:
        try:
            self.actions.close_browser()
            return "Browser closed."
        except Exception as error:
            return f"Failed to close browser: {error}"

    @staticmethod
    def _extract_query(text: str, prefixes: list[str]) -> str:
        """Remove command prefix from text to extract the query."""
        for prefix in prefixes:
            if text.startswith(prefix):
                return text[len(prefix):].strip()
        return text.strip()