"""Shared data models for playlist generation."""

from pydantic import BaseModel, ConfigDict


class PlaylistPreferences(BaseModel):
    """User choices collected at program start."""

    model_config = ConfigDict(frozen=True)
    keywords: list[str]
    track_count: int
    prefer_obscure: bool
    create_on_deezer: bool


class TrackRequest(BaseModel):
    """An artist/title pair to resolve on Deezer."""

    model_config = ConfigDict(frozen=True)
    artist: str
    title: str


class CuratedPlaylist(BaseModel):
    model_config = ConfigDict(frozen=True)
    title: str
    description: str
    tracks: list[TrackRequest]

class TrackSeed(BaseModel):
    model_config = ConfigDict(frozen=True)
    artist: str | None = None
    title: str

class DiscoveryPlan(BaseModel):
    """The output from the LLM for the discovery phase,
    which specifies the criteria that will be used to query Deezer
    for existing tracks."""

    model_config = ConfigDict(frozen=True)
    artists: list[str]
    tracks: list[TrackSeed]
    genres_and_styles: list[str]
    other_keywords: list[str]
    search_queries: list[str]

class TrackCandidate(BaseModel):
    """Representation of a real Deezer result."""

    model_config = ConfigDict(frozen=True)
    track_id: str
    artist: str
    title: str
    album: str | None = None
    duration: int
    metadata: str | None = None