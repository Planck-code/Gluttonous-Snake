"""
Score calculation and highscore management.
"""
from datetime import date
from src.config import DIFFICULTY


class ScoreManager:
    def __init__(self, highscore_data):
        """
        highscore_data: dict loaded from highscore.json, e.g.
            {"score": 0, "date": "2026-01-01", "difficulty": "normal"}
        """
        self._highscore = highscore_data

    def calc_score(self, base_score, difficulty_key):
        """Apply difficulty multiplier to a base food score."""
        multiplier = DIFFICULTY[difficulty_key]["multiplier"]
        return int(base_score * multiplier)

    def submit_score(self, score, difficulty_key):
        """
        Check if score is a new record. If so, update and return True.
        """
        if score > self._highscore["score"]:
            self._highscore["score"] = score
            self._highscore["date"] = date.today().isoformat()
            self._highscore["difficulty"] = difficulty_key
            return True
        return False

    def get_highscore(self):
        return dict(self._highscore)
