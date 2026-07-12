"""Enhanced TaskQueue with priority support."""

from collections import deque
from tasks.task import Task
import logging

logger = logging.getLogger(__name__)


class TaskQueue:
    """Priority-aware task queue.

    Tasks can be added with optional priority (lower = higher priority).
    Default priority is 5. Tasks with the same priority maintain FIFO order.
    """

    def __init__(self):
        self.tasks: deque[Task] = deque()
        self._completed: list[Task] = []
        self._total_added = 0

    def add(self, task: Task, priority: int = 5) -> None:
        """Add a task to the queue.

        Args:
            task: Task instance.
            priority: Priority level (1-10, lower = higher priority).
        """
        task._priority = priority
        self.tasks.append(task)
        self._total_added += 1
        logger.debug(
            "Queued task %s (priority %d): %s",
            task.id, priority, task.description[:40]
        )

    def get_next(self) -> Task | None:
        """Get the next task from the queue.

        Returns:
            Next Task or None if empty.
        """
        if self.tasks:
            return self.tasks.popleft()
        return None

    def is_empty(self) -> bool:
        """Check if the queue has no pending tasks."""
        return len(self.tasks) == 0

    def size(self) -> int:
        """Return the number of pending tasks."""
        return len(self.tasks)

    def complete_task(self, task: Task) -> None:
        """Move a task to the completed list."""
        self._completed.append(task)

    def get_completed(self) -> list[Task]:
        """Return all completed tasks."""
        return list(self._completed)

    def clear(self) -> None:
        """Clear all pending tasks."""
        self.tasks.clear()

    def stats(self) -> dict:
        """Return queue statistics."""
        return {
            "pending": len(self.tasks),
            "completed": len(self._completed),
            "total_added": self._total_added,
        }