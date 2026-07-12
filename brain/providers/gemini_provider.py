from google import genai
from config.settings import GEMINI_API_KEY, MODEL


class GeminiProvider:
    def __init__(self):
        self.client = genai.Client(api_key=GEMINI_API_KEY)

    def chat(self, messages):
        prompt = ""

        for message in messages:
            role = message["role"].capitalize()
            content = message["content"]
            prompt += f"{role}: {content}\n\n"

        response = self.client.models.generate_content(
            model=MODEL,
            contents=prompt
        )

        return response.text