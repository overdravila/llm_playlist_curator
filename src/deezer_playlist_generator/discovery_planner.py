from deezer_playlist_generator.models import DiscoveryPlan, PlaylistPreferences
from deezer_playlist_generator.ollama_client import OllamaClient


class DiscoveryPlanner:
    def __init__(self, preferences: PlaylistPreferences):
        self.preferences = preferences
        
    def plan(self) -> DiscoveryPlan:

        prompt = f"""
        You are a music discovery planner. Your task is to interpret a user's
        musical preferences and create a structured search plan for discovering
        existing music in the Deezer catalogue.

        USER PREFERENCES:
        {self.preferences.keywords}

        YOUR RESPONSIBILITIES:

        1. Identify explicitly mentioned artists and preserve their names.
        2. Identify explicitly mentioned songs. Preserve their titles and,
        when provided, their artist attribution.
        3. Infer relevant musical genres and styles from the user's input.
        4. Identify other relevant contextual characteristics, such as moods,
        eras, geographical scenes, themes, and listening situations.
        5. Generate a set of useful search queries that will be executed
        against Deezer's track search.

        SEARCH QUERY GUIDELINES:

        - Include searches for explicitly mentioned artists.
        - Include searches for explicitly mentioned songs. When an artist
        is known, combine the artist and song title into one query.
        - Generate additional queries based on relevant inferred genres,
        styles, and musical scenes.
        - Translate abstract preferences into musically meaningful search
        terms. For example, a mood such as "gloomy" could inform searches
        for atmospheric or melancholic music when appropriate.
        - Combine related concepts when doing so produces a more useful
        search query.
        - Avoid redundant queries that are likely to return substantially
        overlapping results.
        - Prefer specific, meaningful queries over generic keyword combinations.
        - Keep the total number of queries focused. Do not generate many
        variations of essentially the same search.
        - Every query must be suitable for a Deezer track search.

        IMPORTANT CONSTRAINTS:

        - Do not generate a playlist.
        - Do not recommend individual tracks or artists that the user did
        not explicitly mention.
        - Do not invent song titles, artist names, albums, or discography facts.
        - Do not assume that every keyword is an artist, song, or genre.
        - Interpret ambiguous keywords using their context. Do not force
        an interpretation when there is insufficient information.
        - Do not attempt to determine whether a track exists in Deezer.
        Catalogue verification and track discovery are handled separately.
        - The requested playlist size is {self.preferences.track_count},
        but this is NOT the number of tracks or search results you should
        generate. Your task is to produce search queries, not tracks.
        - {"The user prefers obscure and lesser-known music. Include discovery directions that may help surface less mainstream music." if self.preferences.prefer_obscure else "Prioritize relevance to the user's explicit preferences over obscurity."}

        Return a structured discovery plan conforming exactly to the
        provided JSON schema.
        """

        ollama_client = OllamaClient()
        response = ollama_client.generate_response(
            prompt, DiscoveryPlan, temperature=0.3
        )
        if not response.message.content:
            raise ValueError(
                "No response content from Ollama: "
                f"done_reason={response.done_reason!r}, "
                f"done={response.done!r}, "
                f"model={response.model!r}, "
                f"eval_count={response.eval_count!r}, "
                f"prompt_eval_count={response.prompt_eval_count!r}, "
                f"total_duration={response.total_duration!r}, "
                f"message_role={response.message.role!r}, "
                f"content={response.message.content!r}"
            )
        discovery_plan = DiscoveryPlan.model_validate_json(response.message.content)
        return discovery_plan