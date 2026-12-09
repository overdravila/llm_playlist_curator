import os

from dotenv import load_dotenv
from ollama import ChatResponse, chat

load_dotenv()

ollama_model = os.getenv("OLLAMA_MODEL")

class OllamaClient:
    def __init__(self, prompt: str):
        self.prompt = prompt
        model = os.getenv("OLLAMA_MODEL")
        if not model:
            raise ValueError("OLLAMA_MODEL environment variable is required")
        self.ollama_model = model
        self.response = self.generate_response()

    def generate_response(self) -> ChatResponse:
        response: ChatResponse = chat(
            model=self.ollama_model,
            messages=[{"role": "user", "content": self.prompt}],
            stream=False,
        )
        return response
