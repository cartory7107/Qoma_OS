"""Enhanced Task with status tracking and unique IDs."""

import uuid
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class TaskStatus:
    """Task lifecycle states."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Task:

    def __init__(
        self,
        task_type: str,
        action: str = "",
        source: str = "",
        destination: str = "",
        target: str = "",
        keyword: str = "",
        description: str = "",
        task_id: str | None = None,
    ):
        self.id = task_id or str(uuid.uuid4())[:8]
        self.task_type = task_type
        self.action = action
        self.source = source
        self.destination = destination
        self.target = target
        self.keyword = keyword
        self.description = description

        self.status = TaskStatus.PENDING
        self.result: str | None = None
        self.error: str | None = None
        self.created_at = datetime.now().isoformat()
        self.completed_at: str | None = None
        self.retries = 0

    def mark_running(self) -> None:
        """Mark the task as currently running."""
        self.status = TaskStatus.RUNNING
        logger.debug("Task %s running: %s", self.id, self.description[:50])

    def mark_completed(self, result: str = "") -> None:
        """Mark the task as successfully completed."""
        self.status = TaskStatus.COMPLETED
        self.result = result
        self.completed_at = datetime.now().isoformat()
        logger.debug("Task %s completed: %s", self.id, self.description[:50])

    def mark_failed(self, error: str = "") -> None:
        """Mark the task as failed."""
        self.status = TaskStatus.FAILED
        self.error = error
        self.completed_at = datetime.now().isoformat()
        logger.debug("Task %s failed: %s", self.id, error)

    def __repr__(self):
        return (
            f"Task(id={self.id}, "
            f"type={self.task_type}, "
            f"action={self.action}, "
            f"status={self.status})"
        )