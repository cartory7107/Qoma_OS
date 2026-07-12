import re
from tasks.task import Task


class Planner:

    def create_plan(self, user_input: str):

        text = user_input.strip()
        lower = text.lower()

        # =====================================================
        # Browser
        # =====================================================

        if lower.startswith("open "):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("search google"):
            return [Task(task_type="browser", description=text)]

        if lower.startswith("search youtube"):
            return [Task(task_type="browser", description=text)]

        # =====================================================
        # Create File
        # =====================================================

        create_patterns = [
            r"create file (.+)",
            r"create (.+)",
            r"make file (.+)",
            r"make (.+) file",
            r"new file (.+)",
            r"please create (.+)",
            r"create a file called (.+)",
            r"create a file named (.+)"
        ]

        for pattern in create_patterns:

            match = re.fullmatch(pattern, lower)

            if match:

                return [
                    Task(
                        task_type="filesystem",
                        action="create_file",
                        target=match.group(1).strip(),
                        description=text
                    )
                ]

        # =====================================================
        # List Files
        # =====================================================

        if lower in [
            "list files",
            "show files",
            "show all files",
            "list all files"
        ]:

            return [
                Task(
                    task_type="filesystem",
                    action="list_files",
                    description=text
                )
            ]

        # =====================================================
        # Read File
        # =====================================================

        match = re.fullmatch(
            r"(read|open|show) (.+)",
            lower
        )

        if match:

            return [
                Task(
                    task_type="filesystem",
                    action="read_file",
                    target=match.group(2).strip(),
                    description=text
                )
            ]

        # =====================================================
        # Rename
        # =====================================================

        match = re.fullmatch(
            r"rename (.+) to (.+)",
            lower
        )

        if match:

            return [
                Task(
                    task_type="filesystem",
                    action="rename_file",
                    source=match.group(1).strip(),
                    destination=match.group(2).strip(),
                    description=text
                )
            ]

        # =====================================================
        # Search
        # =====================================================

        match = re.fullmatch(
            r"search (.+)",
            lower
        )

        if match:

            return [
                Task(
                    task_type="filesystem",
                    action="search",
                    keyword=match.group(1).strip(),
                    description=text
                )
            ]

        # =====================================================
        # Chat
        # =====================================================

        return [
            Task(
                task_type="chat",
                description=text
            )
        ]