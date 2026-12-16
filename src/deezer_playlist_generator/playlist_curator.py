from deezer_playlist_generator.models import CuratedPlaylist, PlaylistPreferences
from deezer_playlist_generator.ollama_client import OllamaClient


class PlaylistCurator:
    def __init__(self, preferences: PlaylistPreferences):
        self.preferences = preferences
    
    def curate(self) -> CuratedPlaylist:
        prompt = f"""You are an assistant that curates playlists based on user preferences.
        The user will provide a combination of keywords ranging from existing songs, artists, moods,
        days of the week (ie: Thursday, or Weekend), years, genres and styles.
        Your job is to create a playlist based on the following keywords specified by the user: {self.preferences.keywords} 
        with no more or less than {self.preferences.track_count} tracks.
        {"The user also wants you to include obscure or not so well-known or famous tracks that match their provided keywords" if self.preferences.prefer_obscure else ""}
        Generate a title and description for the playlist based on the keywords and tracks curated.
        Do not invent tracks that do not exist. Do not stray from the overall mood or similarity between the keywords.
        Do not repeat tracks and try not to repeat the same artist many times.
        Provide only released songs and not unreleased, hypothetical, o incorrectly attributed tracks.
        This playlist will be checked afterwards against the Deezer API to ensure all tracks are valid and exist. You do not need to run any verification against Deezer.
        CRITICAL REQUIREMENT:
        Return EXACTLY {self.preferences.track_count} tracks in the tracks array.
        Count the tracks before producing your final response.
        Do not return fewer or more than {self.preferences.track_count} tracks under any circumstances.
        Your output must conform exactly to the provided JSON schema.
        The tracks array must contain exactly {self.preferences.track_count} objects."""

        ollama_client = OllamaClient()

        response = ollama_client.generate_response(
            prompt, CuratedPlaylist, temperature=0.5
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

        curated_playlist = CuratedPlaylist.model_validate_json(response.message.content)
        if len(curated_playlist.tracks) != self.preferences.track_count:
            raise ValueError(
                f"Ollama returned an unexpected number of tracks. Expected {self.preferences.track_count} tracks, but got {len(curated_playlist.tracks)}"
            )

        return curated_playlist
