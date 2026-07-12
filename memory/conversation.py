from memory.storage import Storage
from config.settings import MAX_CONVERSATION_MESSAGES
import logging

logger = logging.getLogger(__name__)


class Conversation:

    def __init__(self, storage: Storage | None = None):
        """Initialize conversation memory.

        Args:
            storage: Optional custom Storage instance.
        """
        self.storage = storage or Storage()
        self._max_messages = MAX_CONVERSATION_MESSAGES

    def get_history(self, limit: int | None = None) -> list[dict]:
        """Get conversation history, optionally limited to last N messages.

        Args:
            limit: Maximum number of messages to return. None for all.

        Returns:
            List of message dicts with 'role' and 'content' keys.
        """
        history = self.storage.load()

        if limit is not None:
            history = history[-limit:]

        return history

    def add_user_message(self, message: str) -> None:
        """Append a user message to conversation history.

        Args:
            message: The user's message content.
        """
        history = self.storage.load()

        history.append({
            "role": "user",
            "content": message
        })

        self._trim_and_save(history)

    def add_ai_message(self, message: str) -> None:
        """Append an AI response to conversation history.

        Args:
            message: The AI's response content.
        """
        history = self.storage.load()

        history.append({
            "role": "assistant",
            "content": message
        })

        self._trim_and_save(history)

    def add_system_message(self, message: str) -> None:
        """Append a system message to conversation history.

        Args:
            message: The system message content.
        """
        history = self.storage.load()

        history.append({
            "role": "system",
            "content": message
        })

        self._trim_and_save(history)

    def clear(self) -> None:
        """Clear all conversation history."""
        self.storage.save([])

    def message_count(self) -> int:
        """Return the number of messages in history."""
        return len(self.storage.load())

    def _trim_and_save(self, history: list[dict]) -> None:
        """Trim history to max messages and save.

        Keeps system messages at the front, trims oldest
        user/assistant messages when exceeding the limit.
        """
        if len(history) <= self._max_messages:
            self.storage.save(history)
            return

        # Preserve system messages at the start
        system_messages = []
        conversation_messages = []

        for msg in history:
            if msg["role"] == "system":
                system_messages.append(msg)
            else:
                conversation_messages.append(msg)

        # Trim conversation messages to fit limit
        max_conversation = self._max_messages - len(system_messages)
        if max_conversation < 2:
            max_conversation = 2

        trimmed = conversation_messages[-max_conversation:]

        self.storage.save(system_messages + trimmed)

        logger.info(
            "Trimmed conversation to %d messages.",
            len(system_messages) + len(trimmed)
        )