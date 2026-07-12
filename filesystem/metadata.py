from pathlib import Path
from datetime import datetime


class MetadataEngine:

    def info(self, path):

        target = Path(path)

        if not target.exists():
            return None

        stat = target.stat()

        return {

            "name": target.name,

            "path": str(target.resolve()),

            "is_file": target.is_file(),

            "is_folder": target.is_dir(),

            "extension": target.suffix,

            "size": stat.st_size,

            "created": datetime.fromtimestamp(
                stat.st_ctime
            ).isoformat(),

            "modified": datetime.fromtimestamp(
                stat.st_mtime
            ).isoformat()
        }