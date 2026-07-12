from memory.conversation import Conversation
from memory.storage import Storage
from config.settings import MEMORY_DIR
from pathlib import Path
import logging
import json

logger = logging.getLogger(__name__)


class Memory:

    def __init__(self):
        self.conversation = Conversation()
        self._working_memory: dict = {}
        self._long_term_memory_path = MEMORY_DIR / "long_term.json"
        self._preference_memory_path = MEMORY_DIR / "preferences.json"
        self._ensure_memory_files()

    def get_messages(self, limit: int | None = None) -> list[dict]:
        """Get conversation messages, optionally limited.

        Args:
            limit: Max messages to return. None for all.

        Returns:
            List of message dicts.
        """
        return self.conversation.get_history(limit=limit)

    def save_user_message(self, message: str) -> None:
        self.conversation.add_user_message(message)

    def save_ai_message(self, message: str) -> None:
        self.conversation.add_ai_message(message)

    def save_system_message(self, message: str) -> None:
        self.conversation.add_system_message(message)

    def clear(self) -> None:
        """Clear conversation history only."""
        self.conversation.clear()

    # =====================================================
    # Working Memory (current session state)
    # =====================================================

    def set_working(self, key: str, value: str | dict | list) -> None:
        """Store a value in working memory for the current session.

        Args:
            key: Memory key (e.g., 'current_project', 'open_tabs').
            value: Value to store.
        """
        self._working_memory[key] = value
        logger.debug("Working memory set: %s", key)

    def get_working(self, key: str, default=None):
        """Retrieve a value from working memory.

        Args:
            key: Memory key.
            default: Default value if key not found.
        """
        return self._working_memory.get(key, default)

    def clear_working(self) -> None:
        """Clear all working memory."""
        self._working_memory.clear()
        logger.debug("Working memory cleared.")

    def get_all_working(self) -> dict:
        """Return a copy of all working memory."""
        return dict(self._working_memory)

    # =====================================================
    # Long-Term Memory (persistent across sessions)
    # =====================================================

    def save_long_term(self, key: str, value: str) -> None:
        """Save a fact to long-term memory.

        Args:
            key: Category or topic (e.g., 'preferred_editor').
            value: The fact to remember.
        """
        data = self._load_json(self._long_term_memory_path)
        data[key] = value
        self._save_json(self._long_term_memory_path, data)
        logger.info("Long-term memory saved: %s", key)

    def get_long_term(self, key: str, default: str | None = None) -> str | None:
        """Retrieve a fact from long-term memory.

        Args:
            key: Category or topic.
            default: Default if key not found.

        Returns:
            The stored value or default.
        """
        data = self._load_json(self._long_term_memory_path)
        return data.get(key, default)

    def get_all_long_term(self) -> dict:
        """Return all long-term memory as a dict."""
        return self._load_json(self._long_term_memory_path)

    # =====================================================
    # Preference Memory
    # =====================================================

    def save_preference(self, key: str, value: str) -> None:
        """Save a user preference.

        Args:
            key: Preference name (e.g., 'coding_language', 'response_style').
            value: Preference value.
        """
        data = self._load_json(self._preference_memory_path)
        data[key] = value
        self._save_json(self._preference_memory_path, data)
        logger.info("Preference saved: %s = %s", key, value)

    def get_preference(self, key: str, default: str | None = None) -> str | None:
        """Retrieve a user preference.

        Args:
            key: Preference name.
            default: Default if not set.

        Returns:
            The preference value or default.
        """
        data = self._load_json(self._preference_memory_path)
        return data.get(key, default)

    def get_all_preferences(self) -> dict:
        """Return all preferences as a dict."""
        return self._load_json(self._preference_memory_path)

    # =====================================================
    # Internal
    # =====================================================

    def _ensure_memory_files(self) -> None:
        """Ensure memory JSON files exist."""
        MEMORY_DIR.mkdir(parents=True, exist_ok=True)

        for path in [self._long_term_memory_path, self._preference_memory_path]:
            if not path.exists():
                path.write_text("{}", encoding="utf-8")

    def _load_json(self, path: Path) -> dict:
        """Load a JSON file safely."""
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, IOError):
            return {}

    def _save_json(self, path: Path, data: dict) -> None:
        """Save data to a JSON file."""
        try:
            path.write_text(
                json.dumps(data, indent=4, ensure_ascii=False),
                encoding="utf-8"
            )
        except IOError as error:
            logger.error("Failed to save %s: %s", path, error)