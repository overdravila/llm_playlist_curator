import os
import tempfile

from dotenv import load_dotenv
from ollama import ChatResponse, chat

from deezer_playlist_generator.curated_playlist import CuratedPlaylist

load_dotenv()

ollama_model = os.getenv("OLLAMA_MODEL")

class OllamaClient:
    def __init__(self):
        model = os.getenv("OLLAMA_MODEL")
        if not model:
            raise ValueError("OLLAMA_MODEL environment variable is required")
        self.ollama_model = model

    def generate_response(
        self, prompt: str, response_schema: CuratedPlaylist
    ) -> ChatResponse:
        response: ChatResponse = chat(
            model=self.ollama_model,
            messages=[{"role": "user", "content": prompt}],
            format=response_schema.model_json_schema(),
            stream=False,
            options={"temperature": 0.6},
        )

        return response
