"""Browser tools for Qoma OS tool system."""

import logging
from tools.base import Tool, ToolParameter

logger = logging.getLogger(__name__)


class OpenWebsiteTool(Tool):
    """Open a website URL in the browser."""

    name = "open_website"
    description = "Open a website by URL or name (e.g., 'youtube', 'github', 'https://example.com')."
    parameters = [
        ToolParameter("url", str, "URL or website name to open", required=True),
    ]

    def execute(self, url: str = "") -> str:
        from browser.actions import BrowserActions
        from browser.registry import WEBSITES

        actions = BrowserActions()

        # Check if it's a known website alias
        name = url.lower().strip()
        if name in WEBSITES:
            url = WEBSITES[name]
            logger.info("Resolved alias '%s' to %s", name, url)

        if not url.startswith("http"):
            url = f"https://{url}"

        try:
            actions.open_website(url)
            return f"Opened: {url}"
        except Exception as error:
            return f"Failed to open '{url}': {error}"


class SearchGoogleTool(Tool):
    """Search Google for a query."""

    name = "search_google"
    description = "Search Google for a query."
    parameters = [
        ToolParameter("query", str, "Search query", required=True),
    ]

    def execute(self, query: str = "") -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            actions.search_google(query)
            return f"Searched Google: {query}"
        except Exception as error:
            return f"Google search failed: {error}"


class SearchYouTubeTool(Tool):
    """Search YouTube for a query."""

    name = "search_youtube"
    description = "Search YouTube for a query."
    parameters = [
        ToolParameter("query", str, "Search query", required=True),
    ]

    def execute(self, query: str = "") -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            actions.search_youtube(query)
            return f"Searched YouTube: {query}"
        except Exception as error:
            return f"YouTube search failed: {error}"


class BrowserClickTool(Tool):
    """Click an element on the current page."""

    name = "browser_click"
    description = "Click an element on the current browser page using a CSS selector."
    parameters = [
        ToolParameter("selector", str, "CSS selector of the element to click", required=True),
    ]

    def execute(self, selector: str = "") -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            actions.click(selector)
            return f"Clicked: {selector}"
        except Exception as error:
            return f"Click failed: {error}"


class BrowserTypeTool(Tool):
    """Type text into an element on the current page."""

    name = "browser_type"
    description = "Type text into an input field on the current browser page."
    parameters = [
        ToolParameter("selector", str, "CSS selector of the input field", required=True),
        ToolParameter("text", str, "Text to type", required=True),
    ]

    def execute(self, selector: str = "", text: str = "") -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            actions.type(selector, text)
            return f"Typed '{text}' into {selector}"
        except Exception as error:
            return f"Type failed: {error}"


class BrowserScreenshotTool(Tool):
    """Take a screenshot of the current page."""

    name = "browser_screenshot"
    description = "Take a screenshot of the current browser page."
    parameters = []

    def execute(self) -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            path = actions.screenshot()
            return f"Screenshot saved: {path}"
        except Exception as error:
            return f"Screenshot failed: {error}"


class BrowserGetTextTool(Tool):
    """Extract visible text from the current page."""

    name = "browser_get_text"
    description = "Get all visible text from the current browser page."
    parameters = [
        ToolParameter("selector", str, "Optional CSS selector. If empty, gets full page text.", required=False, default=""),
    ]

    def execute(self, selector: str = "") -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            if selector:
                return actions.get_element_text(selector)
            return actions.get_page_text()
        except Exception as error:
            return f"Failed to get text: {error}"


class BrowserCloseTool(Tool):
    """Close the browser."""

    name = "browser_close"
    description = "Close the browser session."
    parameters = []

    def execute(self) -> str:
        from browser.actions import BrowserActions

        try:
            actions = BrowserActions()
            actions.close_browser()
            return "Browser closed."
        except Exception as error:
            return f"Failed to close browser: {error}"


def register_browser_tools(executor) -> None:
    """Register all browser tools with a ToolExecutor.

    Args:
        executor: ToolExecutor instance.
    """
    browser_tools = [
        OpenWebsiteTool(),
        SearchGoogleTool(),
        SearchYouTubeTool(),
        BrowserClickTool(),
        BrowserTypeTool(),
        BrowserScreenshotTool(),
        BrowserGetTextTool(),
        BrowserCloseTool(),
    ]

    for tool in browser_tools:
        executor.register(tool)