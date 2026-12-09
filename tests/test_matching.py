"""Unit tests for candidate ranking and fallback query helpers."""

import unittest

from deezer_playlist_generator.matching import get_fallback_queries, rank_candidates


def _track(track_id: str, artist: str, title: str) -> dict:
    return {"id": track_id, "artist": artist, "title": title}


class GetFallbackQueriesHappyPathTests(unittest.TestCase):
    def test_lisa_loeb_stay_aliases(self) -> None:
        queries = get_fallback_queries("Lisa Loeb", "Stay")
        self.assertEqual(
            queries,
            ["Stay (I Missed You)", "Lisa Loeb & Nine Stories Stay"],
        )

    def test_generic_artist_title_fallback(self) -> None:
        queries = get_fallback_queries("Radiohead", "Creep")
        self.assertEqual(queries, ["Radiohead Creep"])


class GetFallbackQueriesInvalidInputTests(unittest.TestCase):
    def test_empty_artist_and_title(self) -> None:
        self.assertEqual(get_fallback_queries("", ""), [" "])

    def test_unknown_pair_does_not_use_special_aliases(self) -> None:
        queries = get_fallback_queries("Lisa Loeb", "Stay Forever")
        self.assertEqual(queries, ["Lisa Loeb Stay Forever"])
        self.assertNotIn("Stay (I Missed You)", queries)

    def test_partial_special_case_match_is_ignored(self) -> None:
        queries = get_fallback_queries("The Rembrandts", "Just Friends")
        self.assertEqual(queries, ["The Rembrandts Just Friends"])


class RankCandidatesHappyPathTests(unittest.TestCase):
    def test_exact_match_is_ranked_first(self) -> None:
        candidates = [
            _track("1", "Radiohead", "Creep"),
            _track("2", "Stone Temple Pilots", "Creep"),
        ]
        ranked = rank_candidates("Radiohead", "Creep", candidates)
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0][1]["id"], "1")
        self.assertGreaterEqual(ranked[0][0], 0.9)

    def test_alias_artists_and_titles_are_accepted(self) -> None:
        candidates = [
            _track("99", "Lisa Loeb & Nine Stories", "Stay (I Missed You)"),
        ]
        ranked = rank_candidates("Lisa Loeb", "Stay", candidates)
        self.assertEqual(len(ranked), 1)
        self.assertEqual(ranked[0][1]["id"], "99")


class RankCandidatesInvalidInputTests(unittest.TestCase):
    def test_empty_candidate_list_returns_empty(self) -> None:
        self.assertEqual(rank_candidates("A", "B", []), [])

    def test_candidates_without_ids_are_skipped(self) -> None:
        candidates = [
            {"artist": "Radiohead", "title": "Creep"},
            _track("", "Radiohead", "Creep"),
        ]
        self.assertEqual(rank_candidates("Radiohead", "Creep", candidates), [])

    def test_low_similarity_candidates_are_rejected(self) -> None:
        candidates = [
            _track("7", "Totally Different Band", "Completely Unrelated Song"),
        ]
        self.assertEqual(
            rank_candidates("Radiohead", "Creep", candidates),
            [],
        )


if __name__ == "__main__":
    unittest.main()
