"""Unit tests for ProgramIntake prompting and validation."""

import unittest
from io import StringIO
from unittest.mock import patch

from deezer_playlist_generator.intake import ProgramIntake


class ProgramIntakeHappyPathTests(unittest.TestCase):
    def test_collect_returns_preferences(self) -> None:
        answers = iter(
            [
                "90s, alt rock, rainy",
                "15",
                "y",
                "n",
            ]
        )

        with (
            patch("builtins.input", side_effect=lambda *_args: next(answers)),
            patch("sys.stdout", new_callable=StringIO),
        ):
            preferences = ProgramIntake().collect()

        self.assertEqual(preferences.keywords, ["90s", "alt rock", "rainy"])
        self.assertEqual(preferences.track_count, 15)
        self.assertTrue(preferences.prefer_obscure)
        self.assertFalse(preferences.create_on_deezer)

    def test_yes_no_accepts_yes_variants(self) -> None:
        with patch("builtins.input", return_value="y"):
            self.assertTrue(ProgramIntake._prompt_yes_no("?", default=False))
        with patch("builtins.input", return_value="YES"):
            self.assertTrue(ProgramIntake._prompt_yes_no("?"))


class ProgramIntakeInvalidInputTests(unittest.TestCase):
    def test_empty_keywords_become_empty_list(self) -> None:
        with patch("builtins.input", return_value=" ,  , "):
            self.assertEqual(ProgramIntake._prompt_keywords(), [])

    def test_non_numeric_track_count_is_rejected_then_accepted(self) -> None:
        answers = iter(["abc", "5", "20"])
        with (
            patch("builtins.input", side_effect=lambda *_args: next(answers)),
            patch("sys.stdout", new_callable=StringIO) as stdout,
        ):
            track_count = ProgramIntake._prompt_track_count(minimum=10, maximum=40)

        self.assertEqual(track_count, 20)
        self.assertIn("Invalid number of tracks", stdout.getvalue())

    def test_out_of_range_track_count_is_rejected(self) -> None:
        answers = iter(["100", "12"])
        with (
            patch("builtins.input", side_effect=lambda *_args: next(answers)),
            patch("sys.stdout", new_callable=StringIO) as stdout,
        ):
            track_count = ProgramIntake._prompt_track_count()

        self.assertEqual(track_count, 12)
        self.assertIn("Invalid number of tracks", stdout.getvalue())

    def test_blank_yes_no_uses_default(self) -> None:
        with patch("builtins.input", return_value=""):
            self.assertFalse(ProgramIntake._prompt_yes_no("?", default=False))
            self.assertTrue(ProgramIntake._prompt_yes_no("?", default=True))


# Satisfy "at least 2 happy path" with an additional direct keyword parse case.
class ProgramIntakeKeywordHappyPathTests(unittest.TestCase):
    def test_keywords_are_trimmed(self) -> None:
        with patch("builtins.input", return_value="  jazz ,  lo-fi , chill "):
            self.assertEqual(
                ProgramIntake._prompt_keywords(),
                ["jazz", "lo-fi", "chill"],
            )


if __name__ == "__main__":
    unittest.main()
