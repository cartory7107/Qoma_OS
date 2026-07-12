from pathlib import Path


class SafetyEngine:

    PROTECTED_NAMES = {
        "windows",
        "program files",
        "program files (x86)",
        "users",
        "system32",
    }

    def is_safe(self, path):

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

        # Prevent deleting protected folders by name
        if resolved.name.lower() in self.PROTECTED_NAMES:
            return False, f"Protected folder: {resolved.name}"

        return True, "Safe"