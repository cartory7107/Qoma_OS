"""Terminal command execution manager for Qoma OS."""

from __future__ import annotations

import logging
import os
import subprocess
import time
import uuid
from typing import Optional

from terminal.command import CommandResult
from terminal.session import TerminalSession

logger = logging.getLogger(__name__)


class TerminalManager:
    """Manages terminal command execution and interactive sessions.

    Provides both fire-and-forget command execution via ``run`` and
    long-running interactive sessions via ``run_interactive``.
    """

    def __init__(self) -> None:
        self._sessions: dict[str, TerminalSession] = {}

    # ------------------------------------------------------------------
    # One-shot command execution
    # ------------------------------------------------------------------

    def run(
        self,
        command: str,
        timeout: int = 60,
        workdir: Optional[str] = None,
        env: Optional[dict[str, str]] = None,
    ) -> CommandResult:
        """Execute a command and wait for it to finish.

        Args:
            command: Shell command string to execute.
            timeout: Maximum wall-clock seconds before killing the process.
            workdir: Working directory (defaults to current).
            env: Additional environment variables merged with os.environ.

        Returns:
            A ``CommandResult`` with captured output and metadata.
        """
        merged_env = {**os.environ, **(env or {})} if env else None
        effective_workdir = workdir or os.getcwd()

        logger.info("Running command: %s (timeout=%d, cwd=%s)", command, timeout, effective_workdir)

        start = time.monotonic()
        try:
            proc = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=workdir or None,
                env=merged_env,
            )
        except subprocess.TimeoutExpired:
            logger.warning("Command timed out after %d s: %s", timeout, command)
            return CommandResult.create(
                command=command,
                stdout="",
                stderr=f"Command timed out after {timeout} seconds.",
                return_code=-1,
                duration=time.monotonic() - start,
                working_dir=effective_workdir,
            )
        except Exception as exc:
            logger.error("Command failed: %s — %s", command, exc)
            return CommandResult.create(
                command=command,
                stdout="",
                stderr=str(exc),
                return_code=-1,
                duration=time.monotonic() - start,
                working_dir=effective_workdir,
            )

        duration = time.monotonic() - start
        logger.info(
            "Command finished (rc=%d, %.3fs): %s",
            proc.returncode, duration, command,
        )

        return CommandResult.create(
            command=command,
            stdout=proc.stdout,
            stderr=proc.stderr,
            return_code=proc.returncode,
            duration=duration,
            working_dir=effective_workdir,
        )

    # ------------------------------------------------------------------
    # Interactive sessions
    # ------------------------------------------------------------------

    def run_interactive(self, command: str, workdir: Optional[str] = None) -> str:
        """Start a long-running command in a new interactive session.

        Args:
            command: Shell command to execute.
            workdir: Working directory.

        Returns:
            The session ID assigned to the new session.
        """
        session_id = uuid.uuid4().hex[:12]
        session = TerminalSession(session_id)
        session.start(command, workdir=workdir)
        self._sessions[session_id] = session
        logger.info("Interactive session %s started: %s", session_id, command)
        return session_id

    def list_sessions(self) -> list[dict[str, str | bool]]:
        """List all tracked sessions and their status.

        Returns:
            List of dicts with keys: session_id, command, running.
        """
        return [
            {
                "session_id": sid,
                "command": sess.command,
                "running": sess.is_running(),
            }
            for sid, sess in self._sessions.items()
        ]

    def kill_session(self, session_id: str) -> bool:
        """Terminate a running session.

        Args:
            session_id: The session to kill.

        Returns:
            True if the session existed and was killed, False otherwise.
        """
        session = self._sessions.get(session_id)
        if session is None:
            logger.warning("kill_session: unknown session %s", session_id)
            return False

        session.kill()
        del self._sessions[session_id]
        logger.info("Session %s killed and removed.", session_id)
        return True

    def get_session_output(self, session_id: str) -> str:
        """Read accumulated output from a session (non-destructive).

        Args:
            session_id: The session to read from.

        Returns:
            All output collected so far, or an error message.
        """
        session = self._sessions.get(session_id)
        if session is None:
            return f"Session {session_id} not found."
        return session.get_output()