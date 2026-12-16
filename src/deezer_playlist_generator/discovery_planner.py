from deezer_playlist_generator.models import DiscoveryPlan, PlaylistPreferences
from deezer_playlist_generator.ollama_client import OllamaClient


class DiscoveryPlanner:
    def __init__(self, preferences: PlaylistPreferences):
        self.preferences = preferences
        
    def plan(self) -> DiscoveryPlan:
        prompt = f"""You are an assistant that plans the discovery phase of a playlist creation process.
        The user will provide a combination of keywords ranging from existing songs, artists, moods,
        days of the week (ie: Thursday, or Weekend), years, genres and styles.
        Your job is to create a discovery plan based on the following keywords specified by the user: {self.preferences.keywords} 
        with no more or less than {self.preferences.track_count} tracks.
        You will include lists of artists, tracks, genres and styles that match the keywords provided by the user, as well as search queries that will be run against Deezer.
        {"The user also wants you to include obscure or not so well-known or famous tracks that match their provided keywords" if self.preferences.prefer_obscure else ""}
        Do not invent tracks that do not exist. Do not stray from the overall mood or similarity between the keywords.
        Do not repeat tracks and try not to repeat the same artist many times.
        Provide only released songs and not unreleased, hypothetical, o incorrectly attributed tracks.
        This playlist will be checked afterwards against the Deezer API to ensure all tracks are valid and exist. You do not need to run any verification against Deezer."""

        ollama_client = OllamaClient()
        response = ollama_client.generate_response(prompt, DiscoveryPlan)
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