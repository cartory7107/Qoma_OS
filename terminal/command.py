"""Command result data class for Qoma OS terminal module."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class CommandResult:
    """Structured result from a terminal command execution.

    Attributes:
        command: The original command string that was executed.
        stdout: Standard output captured from the process.
        stderr: Standard error captured from the process.
        return_code: Exit code returned by the process.
        start_time: When the command started executing (ISO 8601 string).
        end_time: When the command finished executing (ISO 8601 string).
        duration: Execution duration in seconds.
        success: Whether the command exited with code 0.
        working_dir: Working directory the command ran in.
    """

    command: str = ""
    stdout: str = ""
    stderr: str = ""
    return_code: int = -1
    start_time: str = ""
    end_time: str = ""
    duration: float = 0.0
    success: bool = False
    working_dir: str = ""

    @classmethod
    def create(
        cls,
        command: str,
        stdout: str,
        stderr: str,
        return_code: int,
        duration: float,
        working_dir: str = "",
    ) -> CommandResult:
        """Factory that auto-fills timestamp and success fields.

        Args:
            command: The original command string.
            stdout: Captured standard output.
            stderr: Captured standard error.
            return_code: Process exit code.
            duration: Elapsed wall-clock seconds.
            working_dir: Working directory used for execution.

        Returns:
            A fully populated CommandResult instance.
        """
        now = datetime.now(timezone.utc).isoformat()
        return cls(
            command=command,
            stdout=stdout,
            stderr=stderr,
            return_code=return_code,
            start_time=now,
            end_time=now,
            duration=round(duration, 4),
            success=return_code == 0,
            working_dir=working_dir,
        )

    def format_output(self) -> str:
        """Combine stdout and stderr into a single human-readable string.

        Returns:
            Formatted output with clearly separated streams.
        """
        parts: list[str] = []

        if self.stdout.strip():
            parts.append(self.stdout.rstrip())

        if self.stderr.strip():
            label = "[stderr]" if self.stdout.strip() else ""
            parts.append(f"{label} {self.stderr.rstrip()}".strip())

        if not parts:
            return "(no output)"

        return "\n".join(parts)

    def to_dict(self) -> dict:
        """Serialize the result to a plain dictionary.

        Returns:
            Dictionary with all fields for JSON serialization.
        """
        return {
            "command": self.command,
            "stdout": self.stdout,
            "stderr": self.stderr,
            "return_code": self.return_code,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration": self.duration,
            "success": self.success,
            "working_dir": self.working_dir,
        }