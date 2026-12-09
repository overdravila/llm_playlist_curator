"""Unit tests for string normalization helpers."""

import unittest

from deezer_playlist_generator.normalization import normalize, similarity


class NormalizeHappyPathTests(unittest.TestCase):
    def test_accented_characters_are_stripped(self) -> None:
        self.assertEqual(normalize("Björk"), "bjork")
        self.assertEqual(normalize("Beyoncé"), "beyonce")

    def test_punctuation_and_whitespace_are_removed(self) -> None:
        self.assertEqual(normalize("AC/DC"), "acdc")
        self.assertEqual(normalize("  Guns N' Roses!  "), "gunsnroses")


class NormalizeInvalidInputTests(unittest.TestCase):
    def test_empty_string_returns_empty(self) -> None:
        self.assertEqual(normalize(""), "")

    def test_punctuation_only_returns_empty(self) -> None:
        self.assertEqual(normalize("!!! ??? ---"), "")

    def test_whitespace_only_returns_empty(self) -> None:
        self.assertEqual(normalize("   \t\n  "), "")


class SimilarityHappyPathTests(unittest.TestCase):
    def test_identical_after_diacritic_removal(self) -> None:
        self.assertEqual(similarity("Björk", "Bjork"), 1.0)
        self.assertEqual(similarity("Beyoncé", "beyonce"), 1.0)

    def test_close_spellings_score_high(self) -> None:
        score = similarity("Motorhead", "Motörhead")
        self.assertEqual(score, 1.0)


class SimilarityInvalidInputTests(unittest.TestCase):
    def test_empty_against_nonempty_is_zero(self) -> None:
        self.assertEqual(similarity("Björk", ""), 0.0)

    def test_both_empty_is_one(self) -> None:
        self.assertEqual(similarity("", ""), 1.0)

    def test_unrelated_strings_score_low(self) -> None:
        self.assertLess(similarity("Metallica", "Beethoven"), 0.35)


if __name__ == "__main__":
    unittest.main()
