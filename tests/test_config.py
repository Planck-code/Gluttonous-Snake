"""
Unit tests for config.py — game constants and configuration.
"""
import unittest


class TestConfig(unittest.TestCase):
    """Verify all game constants are sensible and consistent."""

    def test_cell_size_positive(self):
        from src.config import CELL_SIZE
        self.assertGreater(CELL_SIZE, 0, "CELL_SIZE must be positive")

    def test_grid_dimensions_positive(self):
        from src.config import GRID_WIDTH, GRID_HEIGHT
        self.assertGreater(GRID_WIDTH, 0)
        self.assertGreater(GRID_HEIGHT, 0)

    def test_snake_initial_length_valid(self):
        from src.config import SNAKE_INITIAL_LENGTH, GRID_WIDTH
        self.assertGreaterEqual(SNAKE_INITIAL_LENGTH, 2)
        self.assertLess(SNAKE_INITIAL_LENGTH, GRID_WIDTH,
                        "Initial snake must fit within the grid")

    def test_direction_tuples_valid(self):
        from src.config import DIR_UP, DIR_DOWN, DIR_LEFT, DIR_RIGHT
        # All directions must be unit-length orthogonal vectors
        directions = [DIR_UP, DIR_DOWN, DIR_LEFT, DIR_RIGHT]
        for d in directions:
            self.assertEqual(len(d), 2, f"Direction {d} must be a 2-tuple")
            self.assertTrue(abs(d[0]) + abs(d[1]) == 1,
                            f"Direction {d} must be a unit orthogonal vector")
        # All must be distinct
        self.assertEqual(len(set(directions)), 4, "All directions must be unique")

    def test_difficulty_presets_present(self):
        from src.config import DIFFICULTY, DEFAULT_DIFFICULTY
        self.assertIn(DEFAULT_DIFFICULTY, DIFFICULTY)
        for key in DIFFICULTY:
            d = DIFFICULTY[key]
            self.assertIn("name", d)
            self.assertIn("interval", d)
            self.assertIn("multiplier", d)
            self.assertGreater(d["interval"], 0, f"Interval for {key} must be positive")
            self.assertGreater(d["multiplier"], 0, f"Multiplier for {key} must be positive")

    def test_food_scores_positive(self):
        from src.config import FOOD_NORMAL_SCORE, FOOD_RARE_SCORE
        self.assertGreater(FOOD_NORMAL_SCORE, 0)
        self.assertGreater(FOOD_RARE_SCORE, 0)
        self.assertGreater(FOOD_RARE_SCORE, FOOD_NORMAL_SCORE,
                           "Rare food should be worth more than normal food")

    def test_rare_food_params_valid(self):
        from src.config import FOOD_RARE_TRIGGER_EVERY, FOOD_RARE_SPAWN_CHANCE, FOOD_RARE_LIFETIME_MS
        self.assertGreater(FOOD_RARE_TRIGGER_EVERY, 0)
        self.assertGreater(FOOD_RARE_SPAWN_CHANCE, 0)
        self.assertLessEqual(FOOD_RARE_SPAWN_CHANCE, 1.0)
        self.assertGreater(FOOD_RARE_LIFETIME_MS, 0)

    def test_state_constants_distinct(self):
        from src.config import (
            STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAMEOVER,
            STATE_SETTINGS, STATE_DIFFICULTY, STATE_CONTROLS, STATE_HIGHSCORE
        )
        states = [STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAMEOVER,
                  STATE_SETTINGS, STATE_DIFFICULTY, STATE_CONTROLS, STATE_HIGHSCORE]
        self.assertEqual(len(states), len(set(states)), "All state constants must be unique")

    def test_color_tuples_rgb(self):
        from src.config import (
            BG_COLOR, WALL_COLOR, TEXT_COLOR, ACCENT_COLOR, DIM_TEXT_COLOR,
            SNAKE_BODY_COLOR, SNAKE_HEAD_COLOR, FOOD_NORMAL_COLOR, FOOD_RARE_COLOR,
        )
        colors = {
            "BG_COLOR": BG_COLOR, "WALL_COLOR": WALL_COLOR,
            "TEXT_COLOR": TEXT_COLOR, "ACCENT_COLOR": ACCENT_COLOR,
            "DIM_TEXT_COLOR": DIM_TEXT_COLOR,
            "SNAKE_BODY_COLOR": SNAKE_BODY_COLOR,
            "SNAKE_HEAD_COLOR": SNAKE_HEAD_COLOR,
            "FOOD_NORMAL_COLOR": FOOD_NORMAL_COLOR,
            "FOOD_RARE_COLOR": FOOD_RARE_COLOR,
        }
        for name, color in colors.items():
            self.assertEqual(len(color), 3, f"{name} must be an RGB tuple")
            for c in color:
                self.assertGreaterEqual(c, 0, f"{name} component must be >= 0")
                self.assertLessEqual(c, 255, f"{name} component must be <= 255")

    def test_fps_positive(self):
        from src.config import FPS
        self.assertGreater(FPS, 0)

    def test_overlay_alpha_valid(self):
        from src.config import OVERLAY_ALPHA
        self.assertGreaterEqual(OVERLAY_ALPHA, 0)
        self.assertLessEqual(OVERLAY_ALPHA, 255)


if __name__ == "__main__":
    unittest.main()
