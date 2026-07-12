import logging
import shutil
from pathlib import Path

logger = logging.getLogger(__name__)


class SafetyEngine:

    PROTECTED_NAMES = {
        "windows",
        "program files",
        "program files (x86)",
        "users",
        "system32",
        "etc",
        "usr",
        "bin",
        "sbin",
        "var",
        "boot",
        "dev",
        "proc",
        "sys",
        "lib",
        "root",
    }

    PROTECTED_PATHS = {
        Path("/"),
        Path("/etc"),
        Path("/usr"),
        Path("/bin"),
        Path("/sbin"),
        Path("/var"),
        Path("/boot"),
        Path("/dev"),
        Path("/proc"),
        Path("/sys"),
    }

    def is_safe(self, path: str) -> tuple[bool, str]:
        """Check if a path is safe to operate on.

        Returns:
            Tuple of (is_safe, reason_message).
        """
        target = Path(path)

        if str(target).strip() == "":
            return False, "Empty path."

        if not target.exists():
            return False, "Path does not exist."

        try:
            resolved = target.resolve()
        except Exception:
            return False, "Invalid path."

        # Prevent deleting drive root (C:\, D:\, etc.)
        if resolved.parent == resolved:
            return False, "Cannot delete a drive root."

        # Prevent deleting current project root
        project_root = Path.cwd().resolve()
        if resolved == project_root:
            return False, "Cannot delete the Qoma OS project folder."

        # Prevent deleting the exact root filesystem
        # (do NOT use is_relative_to — that would block everything under /)
        for protected in self.PROTECTED_PATHS:
            try:
                if resolved == protected:
                    return False, f"Protected system path: {resolved}"
            except ValueError:
                continue

        # Prevent deleting protected folders by name
        if resolved.name.lower() in self.PROTECTED_NAMES:
            return False, f"Protected folder: {resolved.name}"

        # Prevent symlink escapes
        if target.is_symlink() and resolved.resolve() != target.resolve():
            return False, "Symlink escapes workspace boundary."

        return True, "Safe"

    def delete(self, path: str) -> str:
        """Delete a file or folder after safety check.

        Returns:
            Success message or error description.
        """
        safe, reason = self.is_safe(path)

        if not safe:
            return f"Blocked: {reason}"

        target = Path(path).resolve()

        try:
            if target.is_file():
                target.unlink()
                logger.info("Deleted file: %s", target)
                return f"Deleted file: {target.name}"

            if target.is_dir():
                shutil.rmtree(target)
                logger.info("Deleted folder: %s", target)
                return f"Deleted folder: {target.name}"

            return "Path is neither a file nor a folder."

        except PermissionError:
            return f"Permission denied: {target.name}"

        except OSError as error:
            logger.error("Delete failed: %s — %s", target, error)
            return f"Delete failed: {error}"