"""Enhanced Website Registry — alias-to-URL resolution with search and extensibility."""

from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Built-in alias → URL mapping
# ---------------------------------------------------------------------------
_BUILTIN_ALIASES: dict[str, str] = {
    # Google
    "google": "https://www.google.com",
    "bing": "https://www.bing.com",
    "duckduckgo": "https://duckduckgo.com",
    "ddg": "https://duckduckgo.com",
    "yahoo": "https://www.yahoo.com",
    # Social
    "facebook": "https://www.facebook.com",
    "fb": "https://www.facebook.com",
    "x": "https://x.com",
    "twitter": "https://x.com",
    "reddit": "https://www.reddit.com",
    "linkedin": "https://www.linkedin.com",
    "instagram": "https://www.instagram.com",
    "ig": "https://www.instagram.com",
    "tiktok": "https://www.tiktok.com",
    "pinterest": "https://www.pinterest.com",
    "tumblr": "https://www.tumblr.com",
    "whatsapp": "https://web.whatsapp.com",
    "telegram": "https://web.telegram.org",
    "discord": "https://discord.com/app",
    "twitch": "https://www.twitch.tv",
    # Video / Music
    "youtube": "https://www.youtube.com",
    "yt": "https://www.youtube.com",
    "netflix": "https://www.netflix.com",
    "spotify": "https://open.spotify.com",
    # Google services
    "gmail": "https://mail.google.com",
    "drive": "https://drive.google.com",
    "docs": "https://docs.google.com",
    "calendar": "https://calendar.google.com",
    "maps": "https://maps.google.com",
    "outlook": "https://outlook.live.com",
    "hotmail": "https://outlook.live.com",
    # AI
    "chatgpt": "https://chatgpt.com",
    "claude": "https://claude.ai",
    "gemini": "https://gemini.google.com",
    # Dev
    "github": "https://github.com",
    "gh": "https://github.com",
    "gitlab": "https://gitlab.com",
    "stackoverflow": "https://stackoverflow.com",
    "hackernews": "https://news.ycombinator.com",
    "hn": "https://news.ycombinator.com",
    "dribbble": "https://dribbble.com",
    "figma": "https://www.figma.com",
    "vercel": "https://vercel.com",
    "heroku": "https://www.heroku.com",
    # Cloud
    "aws": "https://console.aws.amazon.com",
    "azure": "https://portal.azure.com",
    "digitalocean": "https://cloud.digitalocean.com",
    # Productivity
    "notion": "https://www.notion.so",
    "slack": "https://app.slack.com",
    "medium": "https://medium.com",
    "wikipedia": "https://en.wikipedia.org",
    "wiki": "https://en.wikipedia.org",
    # Shopping
    "amazon": "https://www.amazon.com",
    "paypal": "https://www.paypal.com",
    "stripe": "https://dashboard.stripe.com",
}


class WebsiteRegistry:
    """Resolve short aliases to full URLs.

    Implements the singleton pattern via :meth:`get_registry`.
    """

    def __init__(self) -> None:
        # Copy builtins so mutations don't affect the module-level constant.
        self._aliases: dict[str, str] = dict(_BUILTIN_ALIASES)

    # ------------------------------------------------------------------
    # Singleton
    # ------------------------------------------------------------------

    _instance: Optional[WebsiteRegistry] = None

    @classmethod
    def get_registry(cls) -> WebsiteRegistry:
        """Return the global ``WebsiteRegistry`` singleton."""
        if cls._instance is None:
            cls._instance = cls()
            logger.info("WebsiteRegistry singleton created.")
        return cls._instance

    # ------------------------------------------------------------------
    # Core resolution
    # ------------------------------------------------------------------

    def resolve(self, name: str) -> Optional[str]:
        """Resolve an alias to its URL.

        Matching is case-insensitive. Returns ``None`` when the alias is
        unknown.
        """
        key = name.strip().lower()
        url = self._aliases.get(key)
        if url is None:
            logger.debug("Alias '%s' not found.", name)
        return url

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(self, query: str) -> list[str]:
        """Return alias names that partially match *query* (case-insensitive).

        Results are sorted so that aliases whose name **starts** with the
        query appear first, followed by those that merely contain it.
        """
        q = query.strip().lower()
        starts_with: list[str] = []
        contains: list[str] = []
        for alias in self._aliases:
            if alias.startswith(q):
                starts_with.append(alias)
            elif q in alias:
                contains.append(alias)
        return sorted(starts_with) + sorted(contains)

    # ------------------------------------------------------------------
    # Mutation
    # ------------------------------------------------------------------

    def add_alias(self, name: str, url: str) -> None:
        """Register a new alias (or overwrite an existing one)."""
        key = name.strip().lower()
        self._aliases[key] = url
        logger.info("Alias '%s' → %s registered.", key, url)

    def remove_alias(self, name: str) -> bool:
        """Remove an alias. Returns ``True`` if it existed."""
        key = name.strip().lower()
        if key in self._aliases:
            del self._aliases[key]
            logger.info("Alias '%s' removed.", key)
            return True
        logger.debug("Alias '%s' not found for removal.", name)
        return False

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    def list_all(self) -> dict[str, str]:
        """Return a shallow copy of the full alias mapping."""
        return dict(self._aliases)