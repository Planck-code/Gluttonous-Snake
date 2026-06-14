"""
Unit tests for ScoreManager — score calculation, highscore tracking.
"""
import unittest
from datetime import date
from src.config import DIFFICULTY
from src.score import ScoreManager


class TestScoreCalculation(unittest.TestCase):
    """Tests for score computation with difficulty multipliers."""

    @classmethod
    def setUpClass(cls):
        cls.base_highscore = {"score": 0, "date": "2026-01-01", "difficulty": "normal"}

    def setUp(self):
        self.sm = ScoreManager(dict(self.base_highscore))

    def test_easy_multiplier_is_one(self):
        """Easy difficulty should have a 1.0x multiplier (base score unchanged)."""
        base = 10
        result = self.sm.calc_score(base, "easy")
        self.assertEqual(result, 10)

    def test_normal_multiplier_greater_than_one(self):
        base = 10
        result = self.sm.calc_score(base, "normal")
        self.assertEqual(result, 15)  # 10 × 1.5 = 15

    def test_hard_multiplier_highest(self):
        base = 10
        result = self.sm.calc_score(base, "hard")
        self.assertEqual(result, 20)  # 10 × 2.0 = 20

    def test_score_is_integer(self):
        result = self.sm.calc_score(10, "normal")
        self.assertIsInstance(result, int)

    def test_score_rounding_truncates(self):
        """int(3 * 1.5) = 4, not 4.5 — score truncates toward zero."""
        result = self.sm.calc_score(3, "normal")
        self.assertEqual(result, 4)


class TestHighscoreTracking(unittest.TestCase):
    """Tests for highscore record management."""

    @classmethod
    def setUpClass(cls):
        cls.base_highscore = {"score": 0, "date": "2026-01-01", "difficulty": "normal"}

    def setUp(self):
        self.sm = ScoreManager(dict(self.base_highscore))

    def test_initial_highscore_zero(self):
        hs = self.sm.get_highscore()
        self.assertEqual(hs["score"], 0)

    def test_submit_score_returns_true_for_new_record(self):
        result = self.sm.submit_score(100, "normal")
        self.assertTrue(result)

    def test_submit_score_returns_false_if_lower(self):
        self.sm.submit_score(200, "normal")
        result = self.sm.submit_score(150, "hard")
        self.assertFalse(result)

    def test_submit_score_updates_highscore(self):
        self.sm.submit_score(500, "hard")
        hs = self.sm.get_highscore()
        self.assertEqual(hs["score"], 500)

    def test_submit_score_updates_date(self):
        self.sm.submit_score(300, "easy")
        hs = self.sm.get_highscore()
        self.assertEqual(hs["date"], date.today().isoformat())

    def test_submit_score_updates_difficulty(self):
        self.sm.submit_score(750, "hard")
        hs = self.sm.get_highscore()
        self.assertEqual(hs["difficulty"], "hard")

    def test_equal_score_does_not_replace(self):
        """Tie scores don't overwrite the existing record."""
        self.sm.submit_score(100, "normal")
        first_date = self.sm.get_highscore()["date"]
        # Submit again with same score
        result = self.sm.submit_score(100, "hard")
        self.assertFalse(result, "Equal score should not be a new record")
        hs = self.sm.get_highscore()
        self.assertEqual(hs["date"], first_date, "Date should not change on tie")

    def test_get_highscore_returns_copy(self):
        """get_highscore returns a new dict, not a reference to internal state."""
        hs1 = self.sm.get_highscore()
        hs2 = self.sm.get_highscore()
        self.assertIsNot(hs1, hs2, "Each call should return a new dict")
        hs1["score"] = 9999
        hs2 = self.sm.get_highscore()
        self.assertEqual(hs2["score"], 0, "Modifying returned dict should not affect internal state")

    def test_highscore_persists_multiple_updates(self):
        self.sm.submit_score(50, "easy")
        self.assertEqual(self.sm.get_highscore()["score"], 50)
        self.sm.submit_score(200, "normal")
        self.assertEqual(self.sm.get_highscore()["score"], 200)
        self.sm.submit_score(1000, "hard")
        self.assertEqual(self.sm.get_highscore()["score"], 1000)
        self.assertEqual(self.sm.get_highscore()["difficulty"], "hard")

    def test_score_zero_is_not_higher(self):
        """A score of 0 should not set a new record when the current is 0."""
        self.sm = ScoreManager({"score": 0, "date": "", "difficulty": "normal"})
        result = self.sm.submit_score(0, "easy")
        self.assertFalse(result)

    def test_negative_score_handled(self):
        """Negative scores should not be new records."""
        self.sm = ScoreManager({"score": 0, "date": "", "difficulty": "normal"})
        result = self.sm.submit_score(-10, "easy")
        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
