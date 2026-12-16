import os
from typing import Any

from dotenv import load_dotenv
from ollama import ChatResponse, Client
from pydantic import TypeAdapter

load_dotenv()

class OllamaClient:
    def __init__(self):
        model = os.getenv("OLLAMA_MODEL")
        if not model:
            raise ValueError("OLLAMA_MODEL environment variable is required")
        self.ollama_model = model
        self.client = Client(host=os.getenv("OLLAMA_CHAT_HOST"))

    def generate_response(
        self, prompt: str, format_schema: Any, temperature: float = 0.3
    ) -> ChatResponse:
        target_schema = (
            format_schema if isinstance(format_schema, type) else type(format_schema)
        )
        json_schema = TypeAdapter(target_schema).json_schema()

        response: ChatResponse = self.client.chat(
            model=self.ollama_model,
            messages=[{"role": "user", "content": prompt}],
            format=json_schema,
            stream=False,
            options={"temperature": temperature},
            think=False,
        )

        return response
