"""Shared data models for playlist generation."""

from dataclasses import dataclass

from pydantic import BaseModel


@dataclass(frozen=True)
class PlaylistPreferences:
    """User choices collected at program start."""

    keywords: list[str]
    track_count: int
    prefer_obscure: bool
    create_on_deezer: bool


@dataclass(frozen=True)
class TrackRequest:
    """An artist/title pair to resolve on Deezer."""

    artist: str
    title: str

@dataclass(frozen=True)
class CuratedPlaylist(BaseModel):
    title: str
    description: str
    tracks: list[TrackRequest]


@dataclass(frozen=True)
class DiscoveryPlan(BaseModel):
    """The output from the LLM for the discovery phase,
    which specifies the criteria that will be used to query Deezer
    for existing tracks."""

    artists: list[str]
    tracks: list[str]
    genres_and_styles: list[str]
    other_keywords: list[str]
    search_queries: list[str]


@dataclass(frozen=True)
class TrackCandidate:
    """Representation of a real Deezer result."""

    track_id: str
    artist: str
    title: str
    album: str
    duration: str
    metadata: str