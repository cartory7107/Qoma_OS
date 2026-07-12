from config.settings import AI_PROVIDER
from brain.providers.gemini_provider import GeminiProvider


class AIProvider:
    def __init__(self):

        if AI_PROVIDER == "gemini":
            self.provider = GeminiProvider()

        else:
            raise Exception(f"Unsupported Provider: {AI_PROVIDER}")

    def chat(self, messages):
        return self.provider.chat(messages)