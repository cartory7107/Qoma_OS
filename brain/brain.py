from brain.provider import AIProvider
from brain.prompts import SYSTEM_PROMPT
from memory.memory import Memory


class Brain:

    def __init__(self):
        self.provider = AIProvider()
        self.memory = Memory()

    def think(self, task):

        self.memory.save_user_message(task)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        messages.extend(
            self.memory.get_messages()
        )

        answer = self.provider.chat(messages)

        self.memory.save_ai_message(answer)

        return answer