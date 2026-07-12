"""Long-running terminal session wrapper for Qoma OS."""

from __future__ import annotations

import logging
import os
import subprocess
import threading
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class TerminalSession:
    """Wraps a subprocess for long-running interactive commands.

    Provides thread-safe reading and writing so consumers can stream
    output while the process is still alive.

    Attributes:
        session_id: Unique identifier for this session.
        command: The command string used to start the session.
    """

    def __init__(self, session_id: str) -> None:
        self.session_id: str = session_id
        self.command: str = ""
        self._process: Optional[subprocess.Popen] = None
        self._workdir: Optional[str] = None
        self._lock: threading.Lock = threading.Lock()
        self._output_buffer: list[str] = []
        self._read_thread: Optional[threading.Thread] = None
        self._stop_reading: threading.Event = threading.Event()

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(
        self,
        command: str,
        workdir: Optional[str] = None,
        env: Optional[dict[str, str]] = None,
    ) -> None:
        """Start the subprocess for the given command.

        Args:
            command: Shell command to execute.
            workdir: Working directory (defaults to current).
            env: Additional environment variables merged with os.environ.

        Raises:
            RuntimeError: If a session is already running.
        """
        if self.is_running():
            raise RuntimeError(
                f"Session {self.session_id} already has a running process."
            )

        self.command = command
        self._workdir = workdir
        self._stop_reading.clear()
        self._output_buffer.clear()

        merged_env = {**os.environ, **(env or {})}

        logger.info("Starting session %s: %s", self.session_id, command)

        self._process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.PIPE,
            cwd=workdir,
            env=merged_env,
            text=True,
            bufsize=1,
        )

        self._read_thread = threading.Thread(
            target=self._reader_loop, daemon=True
        )
        self._read_thread.start()

    def _reader_loop(self) -> None:
        """Background thread that continuously reads process output."""
        assert self._process is not None
        assert self._process.stdout is not None

        for line in self._process.stdout:
            if self._stop_reading.is_set():
                break
            with self._lock:
                self._output_buffer.append(line)

        # Drain remaining output after process ends
        with self._lock:
            remaining = self._process.stdout.read()
            if remaining:
                self._output_buffer.append(remaining)

    # ------------------------------------------------------------------
    # I/O
    # ------------------------------------------------------------------

    def write_input(self, text: str) -> None:
        """Send text to the process's stdin.

        Args:
            text: String to write (a newline is appended if missing).

        Raises:
            RuntimeError: If the process is not running.
        """
        if not self.is_running():
            raise RuntimeError(
                f"Session {self.session_id} is not running."
            )

        assert self._process is not None
        assert self._process.stdin is not None

        if not text.endswith("\n"):
            text += "\n"

        logger.debug("Writing to session %s: %r", self.session_id, text)
        try:
            self._process.stdin.write(text)
            self._process.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            logger.warning("Failed to write to session %s: %s", self.session_id, exc)

    def read_output(self) -> str:
        """Read all accumulated output and clear the buffer.

        Returns:
            Accumulated stdout/stderr text since last read.
        """
        with self._lock:
            output = "".join(self._output_buffer)
            self._output_buffer.clear()
        return output

    def get_output(self) -> str:
        """Return all accumulated output without clearing the buffer.

        Returns:
            All output collected since the session started.
        """
        with self._lock:
            return "".join(self._output_buffer)

    # ------------------------------------------------------------------
    # State
    # ------------------------------------------------------------------

    def is_running(self) -> bool:
        """Check whether the subprocess is still alive.

        Returns:
            True if the underlying process has not terminated.
        """
        if self._process is None:
            return False
        return self._process.poll() is None

    def kill(self) -> None:
        """Terminate the subprocess and stop the reader thread."""
        if self._process is not None and self._process.poll() is None:
            logger.info("Killing session %s", self.session_id)
            self._stop_reading.set()
            try:
                self._process.terminate()
                self._process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._process.kill()
                self._process.wait(timeout=3)
            except OSError:
                pass

        if self._read_thread is not None and self._read_thread.is_alive():
            self._read_thread.join(timeout=2)

        logger.info("Session %s stopped.", self.session_id)