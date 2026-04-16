import openai
import os
from dotenv import load_dotenv

load_dotenv()

class AIClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("HACKCLUB_AI_KEY") or "sk-hc-v1-b5661ed4d2254871a260b7def40cb0078be2d499e87f406fab99efd41f857f21"
        self.base_url = "https://ai.hackclub.com/proxy/v1"
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
        self.model = "qwen/qwen3-32b"

    def complete(self, prompt, system_prompt="You are a helpful assistant."):
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error calling AI: {e}")
            return None

if __name__ == "__main__":
    ai = AIClient()
    print(ai.complete("What is STEM?"))
