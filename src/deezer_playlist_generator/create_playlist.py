"""CLI entrypoint for building a Deezer playlist."""

from __future__ import annotations

import asyncio

from deezer_playlist_generator.curated_playlist import CuratedPlaylist
from deezer_playlist_generator.deezer_client import DeezerMcpClient
from deezer_playlist_generator.intake import ProgramIntake
from deezer_playlist_generator.models import PlaylistPreferences
from deezer_playlist_generator.playlist_creator import PlaylistCreator
from deezer_playlist_generator.playlist_curator import PlaylistCurator


async def async_main() -> None:
    preferences: PlaylistPreferences = ProgramIntake().collect()
    curated_playlist: CuratedPlaylist = PlaylistCurator(preferences).curate()

    print("Here is the playlist created by the curator:")
    print(curated_playlist)

    if preferences.create_on_deezer == False:
        print("""Seems like you don't want to create the playlist on Deezer. \n
            If you change your mind, you can run the script again and select 'Yes' when asked if you want to create the playlist on Deezer.
            Or if you use another streaming platform, you can have some more fun and hack around with the code to create the playlist that platform.
            """)
        return

    async with DeezerMcpClient.connect() as client:
        await PlaylistCreator(client, preferences, curated_playlist).run()

    print("Thank you for using the Deezer Playlist Creator, enjoy your playlist!")

def main() -> None:
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
