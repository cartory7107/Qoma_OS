class Router:

    def route(self, command):

        command = command.lower()

        if "youtube" in command:
            return "browser"

        if "google" in command:
            return "browser"

        if "facebook" in command:
            return "browser"

        return "chat"