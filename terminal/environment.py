"""Environment variable manager for Qoma OS terminal module."""

from __future__ import annotations

import logging
import os
import shlex
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class EnvironmentManager:
    """Thin wrapper around ``os.environ`` with logging and helpers.

    Provides a safe interface for reading, writing, and inspecting
    environment variables, with special helpers for ``PATH`` manipulation
    and ``.env`` file loading.
    """

    def get(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieve an environment variable.

        Args:
            key: Variable name (case-sensitive on POSIX).
            default: Fallback value when the key is absent.

        Returns:
            The variable value or *default*.
        """
        value = os.environ.get(key, default)
        logger.debug("env get %s -> %s", key, "******" if key.lower().endswith(("key", "token", "secret")) else value)
        return value

    def set(self, key: str, value: str) -> None:
        """Set an environment variable in the current process.

        Args:
            key: Variable name.
            value: Value to assign.
        """
        os.environ[key] = value
        logger.info("env set %s", key)

    def unset(self, key: str) -> None:
        """Remove an environment variable if it exists.

        Args:
            key: Variable name to delete.
        """
        if key in os.environ:
            del os.environ[key]
            logger.info("env unset %s", key)

    def list_all(self) -> dict[str, str]:
        """Return a shallow copy of the entire environment.

        Returns:
            Dictionary mapping variable names to their values.
        """
        return dict(os.environ)

    # ------------------------------------------------------------------
    # .env file loading
    # ------------------------------------------------------------------

    def load_env_file(self, file_path: str) -> int:
        """Load key=value pairs from a dotenv-style file.

        Lines starting with ``#`` and blank lines are skipped.
        Values may optionally be quoted with single or double quotes.

        Args:
            file_path: Path to the ``.env`` file.

        Returns:
            Number of variables successfully loaded.
        """
        path = Path(file_path)
        if not path.is_file():
            logger.warning("Env file not found: %s", path)
            return 0

        count = 0
        with path.open("r", encoding="utf-8") as fh:
            for line_no, raw in enumerate(fh, 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue

                if "=" not in line:
                    logger.warning(
                        "Skipping malformed line %d in %s", line_no, path
                    )
                    continue

                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip()

                # Strip surrounding quotes
                if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                    value = value[1:-1]

                self.set(key, value)
                count += 1

        logger.info("Loaded %d variables from %s", count, path)
        return count

    # ------------------------------------------------------------------
    # PATH helpers
    # ------------------------------------------------------------------

    def get_path(self) -> list[str]:
        """Return the ``PATH`` variable as a list of directories.

        Returns:
            List of path entries.
        """
        return os.environ.get("PATH", "").split(os.pathsep)

    def append_to_path(self, directory: str) -> None:
        """Append a directory to the ``PATH`` if not already present.

        Args:
            directory: Absolute or relative path to add.
        """
        current = self.get_path()
        abs_dir = str(Path(directory).resolve())

        if abs_dir not in current:
            current.append(abs_dir)
            os.environ["PATH"] = os.pathsep.join(current)
            logger.info("Appended to PATH: %s", abs_dir)
        else:
            logger.debug("PATH already contains: %s", abs_dir)