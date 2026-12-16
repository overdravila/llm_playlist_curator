"""Shared data models for playlist generation."""

from pydantic import BaseModel


class PlaylistPreferences(BaseModel):
    """User choices collected at program start."""

    keywords: list[str]
    track_count: int
    prefer_obscure: bool
    create_on_deezer: bool


class TrackRequest(BaseModel):
    """An artist/title pair to resolve on Deezer."""

    artist: str
    title: str


class CuratedPlaylist(BaseModel):
    title: str
    description: str
    tracks: list[TrackRequest]


class DiscoveryPlan(BaseModel):
    """The output from the LLM for the discovery phase,
    which specifies the criteria that will be used to query Deezer
    for existing tracks."""

    artists: list[str]
    tracks: list[str]
    genres_and_styles: list[str]
    other_keywords: list[str]
    search_queries: list[str]

class TrackCandidate(BaseModel):
    """Representation of a real Deezer result."""

    track_id: str
    artist: str
    title: str
    album: str
    duration: str
    metadata: str