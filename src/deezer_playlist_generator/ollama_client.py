import os

from dotenv import load_dotenv
from ollama import ChatResponse, Client

from deezer_playlist_generator.curated_playlist import CuratedPlaylist

load_dotenv()

class OllamaClient:
    def __init__(self):
        model = os.getenv("OLLAMA_MODEL")
        if not model:
            raise ValueError("OLLAMA_MODEL environment variable is required")
        self.ollama_model = model
        self.client = Client(host=os.getenv("OLLAMA_CHAT_HOST"))

    def generate_response(
        self,
        prompt: str,
    ) -> ChatResponse:

        response: ChatResponse = self.client.chat(
            model=self.ollama_model,
            messages=[{"role": "user", "content": prompt}],
            format=CuratedPlaylist.model_json_schema(),
            stream=False,
            options={"temperature": 0.6},
            think=False,
        )

        return response
