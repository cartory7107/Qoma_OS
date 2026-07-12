from memory.storage import Storage


class Conversation:

    def __init__(self):
        self.storage = Storage()

    def get_history(self):
        return self.storage.load()

    def add_user_message(self, message):

        history = self.storage.load()

        history.append(
            {
                "role": "user",
                "content": message
            }
        )

        self.storage.save(history)

    def add_ai_message(self, message):

        history = self.storage.load()

        history.append(
            {
                "role": "assistant",
                "content": message
            }
        )

        self.storage.save(history)

    def clear(self):

        self.storage.save([])