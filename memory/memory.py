from memory.conversation import Conversation


class Memory:

    def __init__(self):
        self.conversation = Conversation()

    def get_messages(self):
        return self.conversation.get_history()

    def save_user_message(self, message):
        self.conversation.add_user_message(message)

    def save_ai_message(self, message):
        self.conversation.add_ai_message(message)

    def clear(self):
        self.conversation.clear()