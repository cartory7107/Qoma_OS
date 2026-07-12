from browser.registry import WEBSITES
from brain.brain import Brain
from browser.actions import BrowserActions
from filesystem.manager import FileSystemManager


class Executor:

    def __init__(self):

        self.brain = Brain()
        self.browser = BrowserActions()
        self.fs = FileSystemManager()

    def execute(self, task):

        command = task.description.lower()

        # ================= CHAT =================

        if task.task_type == "chat":

            return self.brain.think(task.description)

        # ================= BROWSER =================

        elif task.task_type == "browser":

            if command.startswith("search google"):

                query = command.replace("search google", "").strip()

                self.browser.search_google(query)

                return f"Searching Google: {query}"

            if command.startswith("search youtube"):

                query = command.replace("search youtube", "").strip()

                self.browser.search_youtube(query)

                return f"Searching YouTube: {query}"

            for name, url in WEBSITES.items():

                if name in command:

                    self.browser.open_website(url)

                    return f"Opened {name.title()}"

            return "Website not found."

        # ================= FILESYSTEM =================

        elif task.task_type == "filesystem":

            if task.action == "create_file":

                self.fs.create_file(task.target)

                return f"Created file: {task.target}"

            elif task.action == "read_file":

                return self.fs.read_file(task.target)

            elif task.action == "list_files":

                files = self.fs.list_files()

                if not files:
                    return "Workspace is empty."

                return "\n".join(files)

            elif task.action == "rename_file":

                self.fs.rename_file(
                    task.source,
                    task.destination
                )

                return f"Renamed {task.source} to {task.destination}"

            elif task.action == "search":

                return self.fs.search(
                    "",
                    task.keyword
                )

            return "Unknown filesystem action."

        return "Unknown task."