from pydantic import BaseModel

from deezer_playlist_generator.models import TrackRequest


class CuratedPlaylist(BaseModel):
    title: str
    description: str
    tracks: list[TrackRequest]
    