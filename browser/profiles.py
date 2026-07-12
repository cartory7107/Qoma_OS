"""Browser Profile Manager — detect, validate, and manage Chrome profiles."""

from __future__ import annotations

import json
import logging
import platform
import shutil
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# Cross-platform Chrome user-data directories
_CHROME_DATA_PATHS: dict[str, Path] = {
    "Windows": Path("$LOCALAPPDATA/Google/Chrome/User Data"),
    "Darwin": Path.home() / "Library/Application Support/Google/Chrome",
    "Linux": Path.home() / ".config/google-chrome",
}

# Files that indicate a profile is currently in-use
_LOCK_FILES = ("SingletonLock", "SingletonCookie", "SingletonSocket")

_QOMA_CONFIG_FILE = Path.home() / ".qoma_os" / "browser_config.json"


class BrowserProfileManager:
    """Detect, create, and manage browser profiles.

    Works with existing Chrome installations on Windows, macOS, and Linux.
    Can also create a dedicated Qoma OS profile that is isolated from the
    user's regular Chrome data.
    """

    def __init__(self, custom_data_dir: Optional[str | Path] = None) -> None:
        self._custom_data_dir = Path(custom_data_dir) if custom_data_dir else None
        self._system = platform.system()
        self._base_path = self._resolve_base_path()
        self._last_used: Optional[str] = self._load_last_used()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _resolve_base_path(self) -> Optional[Path]:
        """Return the Chrome user-data directory for the current OS."""
        if self._custom_data_dir:
            return self._custom_data_dir
        template = _CHROME_DATA_PATHS.get(self._system)
        if template is None:
            logger.warning("Unsupported OS for profile detection: %s", self._system)
            return None
        # Expand Windows env-var style paths
        if "$" in str(template):
            expanded = Path(template).expanduser()
            # Manual expansion for %LOCALAPPDATA%
            raw = str(template).replace("$LOCALAPPDATA", "").strip("/\\")
            localappdata = platform.environ.get("LOCALAPPDATA", "")
            if localappdata and raw:
                expanded = Path(localappdata) / raw.lstrip("/\\")
            if not expanded.exists():
                expanded = Path(template).expanduser()
            return expanded if expanded.exists() else None
        return template if template.exists() else None

    def _load_last_used(self) -> Optional[str]:
        """Load the last-used profile name from persistent config."""
        try:
            if _QOMA_CONFIG_FILE.exists():
                data = json.loads(_QOMA_CONFIG_FILE.read_text(encoding="utf-8"))
                return data.get("last_profile")
        except (json.JSONDecodeError, OSError) as exc:
            logger.debug("Could not load browser config: %s", exc)
        return None

    def _save_last_used(self, profile_name: str) -> None:
        """Persist the last-used profile name to disk."""
        try:
            _QOMA_CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            data: dict = {}
            if _QOMA_CONFIG_FILE.exists():
                data = json.loads(_QOMA_CONFIG_FILE.read_text(encoding="utf-8"))
            data["last_profile"] = profile_name
            _QOMA_CONFIG_FILE.write_text(
                json.dumps(data, indent=2), encoding="utf-8"
            )
        except OSError as exc:
            logger.warning("Failed to save browser config: %s", exc)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def detect_profiles(self) -> dict[str, Path]:
        """Scan the Chrome user-data directory for all profiles.

        Returns a mapping of ``profile_name -> profile_path``.
        """
        if self._base_path is None:
            logger.info("No Chrome data directory found on this system.")
            return {}

        profiles: dict[str, Path] = {}
        # Profile directories live directly inside the user-data folder
        for child in sorted(self._base_path.iterdir()):
            if not child.is_dir():
                continue
            name = child.name
            # Recognised profile directories
            if name in ("Default", "Guest Profile") or name.startswith("Profile "):
                profiles[name] = child

        logger.info("Detected %d Chrome profile(s).", len(profiles))
        return profiles

    def list_profiles(self) -> list[str]:
        """Return a list of available profile names (sorted)."""
        return sorted(self.detect_profiles().keys())

    def get_profile_path(self, profile_name: str) -> Optional[Path]:
        """Return the filesystem path for *profile_name*, or ``None``."""
        profiles = self.detect_profiles()
        return profiles.get(profile_name)

    def create_persistent_profile(self, name: str = "Qoma OS") -> Path:
        """Create a dedicated, isolated Qoma OS browser profile.

        The profile is stored under ``~/.qoma_os/browser_profile/<name>`` so it
        never conflicts with a real Chrome installation.

        Returns the path to the newly created profile directory.
        """
        profile_dir = Path.home() / ".qoma_os" / "browser_profile" / name
        if profile_dir.exists():
            logger.info("Persistent profile already exists at %s", profile_dir)
            return profile_dir

        profile_dir.mkdir(parents=True, exist_ok=True)
        # Write a minimal prefs.json so Playwright recognises the directory
        prefs = {
            "profile": {"name": name, "content_settings": {}},
            "browser": {"last_known_google_url": "https://www.google.com/"},
        }
        (profile_dir / "Preferences").write_text(
            json.dumps(prefs, indent=2), encoding="utf-8"
        )
        logger.info("Created persistent profile at %s", profile_dir)
        return profile_dir

    def is_profile_locked(self, profile_name: str) -> bool:
        """Check whether *profile_name* is currently locked by another process.

        A profile is considered locked when any of the Singleton lock files
        exist inside the profile directory.
        """
        profile_path = self.get_profile_path(profile_name)
        if profile_path is None:
            logger.debug("Profile '%s' not found — cannot check lock.", profile_name)
            return False

        locked_files = [
            f for f in _LOCK_FILES if (profile_path / f).exists()
        ]
        if locked_files:
            logger.info(
                "Profile '%s' is locked by files: %s", profile_name, locked_files
            )
            return True
        return False

    def validate_profile(self, profile_name: str) -> dict[str, bool | str]:
        """Validate a profile and return a status report.

        Returns a dict with keys:
        - ``exists`` (bool): profile directory found
        - ``locked`` (bool): profile is in use by another process
        - ``has_preferences`` (bool): Preferences file present
        - ``path`` (str | None): absolute path or None
        """
        profile_path = self.get_profile_path(profile_name)
        result: dict[str, bool | str] = {
            "exists": False,
            "locked": False,
            "has_preferences": False,
            "path": None,
        }

        if profile_path is None:
            return result

        result["exists"] = True
        result["path"] = str(profile_path.resolve())
        result["locked"] = self.is_profile_locked(profile_name)
        result["has_preferences"] = (profile_path / "Preferences").exists()
        return result

    @property
    def last_used_profile(self) -> Optional[str]:
        """Name of the last-used profile (may be ``None``)."""
        return self._last_used

    def set_last_used_profile(self, profile_name: str) -> None:
        """Remember *profile_name* as the last-used profile."""
        self._last_used = profile_name
        self._save_last_used(profile_name)
        logger.info("Last-used profile set to '%s'.", profile_name)

    @property
    def base_path(self) -> Optional[Path]:
        """The resolved Chrome user-data base path."""
        return self._base_path