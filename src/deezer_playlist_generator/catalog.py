"""Default playlist metadata and seed track list."""

from deezer_playlist_generator.models import TrackRequest

TITLE = "Overcast, 1994 — The Other Side of 90s"
DESCRIPTION = (
    "A journey through the melancholic, atmospheric side of 90s "
    "alternative pop-rock. Familiar voices and overlooked gems."
)

# Artist, track title. Counting Crows are explicitly excluded.
TRACKS = [
    TrackRequest(artist="Lisa Loeb", title="Stay"),
    TrackRequest(artist="Duncan Sheik", title="Barely Breathing"),
    TrackRequest(artist="Toad the Wet Sprocket", title="Something's Always Wrong"),
    TrackRequest(artist="Gin Blossoms", title="Found Out About You"),
    TrackRequest(artist="The Sundays", title="Here's Where the Story Ends"),
    TrackRequest(artist="The Connells", title="74-75"),
    TrackRequest(artist="Duncan Sheik", title="She Runs Away"),
    TrackRequest(artist="Lisa Loeb", title="Do You Sleep?"),
    TrackRequest(artist="Toad the Wet Sprocket", title="Walk on the Ocean"),
    TrackRequest(artist="Gin Blossoms", title="Until I Fall Away"),
    TrackRequest(artist="The Ocean Blue", title="Between Something and Nothing"),
    TrackRequest(artist="Del Amitri", title="Driving with the Brakes On"),
    TrackRequest(artist="Better Than Ezra", title="Desperately Wanting"),
    TrackRequest(artist="The Innocence Mission", title="Bright as Yellow"),
    TrackRequest(artist="The Devlins", title="World Outside"),
    TrackRequest(artist="The Wallflowers", title="6th Avenue Heartache"),
    TrackRequest(artist="The Verve Pipe", title="The Freshmen"),
    TrackRequest(artist="K's Choice", title="Not an Addict"),
    TrackRequest(artist="Toad the Wet Sprocket", title="Windmills"),
    TrackRequest(artist="Duncan Sheik", title="Home"),
    TrackRequest(artist="Lisa Loeb", title="Waiting for Wednesday"),
    TrackRequest(artist="Gin Blossoms", title="Allison Road"),
    TrackRequest(artist="The Samples", title="Did You Ever Look so Nice"),
    TrackRequest(artist="Matthew Sweet", title="We're the Same"),
    TrackRequest(artist="The Sundays", title="When I'm Thinking About You"),
    TrackRequest(artist="Toad the Wet Sprocket", title="All I Want"),
    TrackRequest(artist="Cracker", title="Low"),
    TrackRequest(artist="Sixpence None the Richer", title="The Waiting Room"),
    TrackRequest(artist="The Nixons", title="Sister"),
    TrackRequest(artist="Gin Blossoms", title="Hey Jealousy"),
    TrackRequest(artist="The Ocean Blue", title="Sublime"),
]

# Alternative artist credits and titles accepted for known catalog variations.
ALIASES: dict[tuple[str, str], dict[str, list[str]]] = {
    ("Lisa Loeb", "Stay"): {
        "artists": ["Lisa Loeb", "Lisa Loeb & Nine Stories"],
        "titles": ["Stay", "Stay (I Missed You)"],
    },
    ("Lisa Loeb", "Waiting for Wednesday"): {
        "artists": ["Lisa Loeb", "Lisa Loeb & Nine Stories"],
        "titles": ["Waiting for Wednesday"],
    },
    ("The Rembrandts", "Drowning in Your Blue"): {
        "artists": ["The Rembrandts"],
        "titles": ["Drowning in Your Blue"],
    },
}
