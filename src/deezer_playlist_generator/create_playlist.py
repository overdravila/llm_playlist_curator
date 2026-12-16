"""CLI entrypoint for building a Deezer playlist."""

from __future__ import annotations

import asyncio

from deezer_playlist_generator.deezer_client import DeezerMcpClient
from deezer_playlist_generator.discovery_planner import DiscoveryPlanner
from deezer_playlist_generator.intake import ProgramIntake
from deezer_playlist_generator.models import (
    CuratedPlaylist,
    DiscoveryPlan,
    PlaylistPreferences,
)
from deezer_playlist_generator.playlist_creator import PlaylistCreator
from deezer_playlist_generator.playlist_curator import PlaylistCurator


async def async_main() -> None:
    preferences: PlaylistPreferences = ProgramIntake().collect()
    discovery_plan: DiscoveryPlan = DiscoveryPlanner(preferences).plan()
    print(f"Discovery plan: {discovery_plan}")

    # Execute DiscoveryPlan queries against Deezer's API

    # Curate the results returned from querying Deezer's API
    curated_playlist: CuratedPlaylist = PlaylistCurator(preferences).curate()

    print("Here is our curated playlist:")
    print(curated_playlist)

    # Create the playlist in Deezer
    async with DeezerMcpClient.connect() as client:
        await PlaylistCreator(client, preferences, curated_playlist).run()

    print("Thank you for using the Deezer Playlist Creator, enjoy your playlist!")

def main() -> None:
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
